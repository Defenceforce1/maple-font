"""Promote the approved, hash-pinned Test 9 faces without rebuilding outlines."""

import hashlib
import json
from pathlib import Path

import uharfbuzz as hb

from personal.measure import HAN
from personal.profile import audit_font, excluded_codepoint
from personal.reference import WORK
from scripts.font_ops.fonttools import load_font, save_font_atomic

CONFIG = json.loads(Path("personal/compact-v8-r1.json").read_text())
FAMILY = CONFIG["family"]
VERSION = CONFIG["font_version"]
OUT = Path("release")


def check_shaping(path):
    font = hb.Font(hb.Face(path.read_bytes()))
    for string in (
        "-> ==> == !== <= >= >>= ffi fi fl",
        "A\u0301",
        "e\u0301",
        "a\u0308",
    ):
        buf = hb.Buffer()
        buf.add_str(string)
        buf.guess_segment_properties()
        hb.shape(font, buf, dict.fromkeys(("liga", "calt", "dlig"), True))
        if string.isascii():
            assert [g.cluster for g in buf.glyph_infos] == list(range(len(string)))
            assert all(p.x_advance == 550 for p in buf.glyph_positions)
        else:
            assert sum(p.x_advance for p in buf.glyph_positions) == 550


def verify(source, target, style):
    with load_font(source) as old, load_font(target) as font:
        assert set(old.reader.keys()) == set(font.reader.keys())
        for tag in sorted(old.reader.keys()):
            if tag != "name":
                a, b = old.reader[tag], font.reader[tag]
                if tag == "head":
                    # The whole-file checksum changes with the name records.
                    a, b = a[:8] + a[12:], b[:8] + b[12:]
                assert a == b, (style, tag)
        assert font["name"].getBestFamilyName() == FAMILY
        assert font["name"].getDebugName(6) == target.stem
        assert all("Test 9" not in n.toUnicode() for n in font["name"].names)
        assert font["OS/2"].usWeightClass == CONFIG["registered_weights"][style]
        bold, italic = style.startswith("Bold"), style.endswith("Italic")
        assert (
            bool(font["OS/2"].fsSelection & 32)
            == bool(font["head"].macStyle & 1)
            == bold
        )
        assert (
            bool(font["OS/2"].fsSelection & 1)
            == bool(font["head"].macStyle & 2)
            == italic
        )
        for key, group in (("cwgt", "han"), ("lwgt", "latin_letters")):
            expected = CONFIG["outline_weights"][group]["bold" if bold else "regular"]
            assert int(font["meta"].data[key]) == expected
        metrics = font["hhea"]
        assert (metrics.ascent, metrics.descent, metrics.lineGap) == (918, -270, 0)
        assert font["head"].unitsPerEm == 1000 and font["post"].isFixedPitch
        cm = font.getBestCmap()
        with load_font(WORK / f"v7-{style}.ttf") as ref:
            assert ref.getBestCmap().keys() <= cm.keys()
        assert all(font["hmtx"][cm[c]][0] == 550 for c in range(32, 127))
        assert all(font["hmtx"][cm[c]][0] == 1100 for c in HAN)
        assert not any(map(excluded_codepoint, cm))
        stats = audit_font(font)
        assert (
            stats["kana"]
            and not stats["nonmark_ligatures"]
            and not stats["coding_features"]
        )
        assert "Jpan" in str(font["meta"].data)
        assert set(range(0x239B, 0x23B4)) <= cm.keys()
        assert font["hmtx"][cm[0x216B]][0] == 1100
        check_shaping(target)
        return {
            "glyphs": font["maxp"].numGlyphs,
            "codepoints": len(cm),
            "audit": stats,
        }


def promote(style):
    source = Path("candidate") / f"MapleMonoCompactV8Test9-{style}.ttf"
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    assert digest == CONFIG["candidate"]["sha256"][source.name]
    ps = FAMILY.replace(" ", "") + "-" + style
    target = OUT / f"{ps}.ttf"
    display = style.replace("BoldItalic", "Bold Italic")
    names = {
        1: FAMILY,
        3: f"{VERSION};CompactV8R1;{ps}",
        4: f"{FAMILY} {display}",
        5: f"Version {VERSION}; Compact V8 R1",
        6: ps,
        16: FAMILY,
    }
    with load_font(source) as font:
        for key, value in names.items():
            font["name"].removeNames(nameID=key)
            font["name"].setName(value, key, 3, 1, 0x409)
        save_font_atomic(font, target)
    return verify(source, target, style)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    results = {style: promote(style) for style in CONFIG["registered_weights"]}
    Path("checks.json").write_text(json.dumps(results, indent=2) + "\n")
