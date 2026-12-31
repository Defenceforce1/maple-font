"""Test 8: one affine correction for all Han, Latin bold letters at wght 535."""
import json
import shutil
import string
import unicodedata
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from fontTools.misc.roundTools import otRound
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program
from personal.build import instance
from personal.measure import HAN, measure
from personal.test7 import is_han
from scripts.pipeline.command import run_command
from scripts.pipeline.paths import variable_paths

SRC = Path("test7")
OUT = Path("trial")
FAMILY = "Maple Mono Compact V8 Test 8"
PIVOT, SCALE, SHIFT, BOLD = 380, 1.01, -3, 535


def y8(y):
    return otRound(PIVOT + SCALE * (y - PIVOT) + SHIFT)


def set_letters(font, core, style, weight=BOLD):
    # Reuse the narrow, feature-frozen V8 source. Keep all other codepoints
    # (including math, numbers and punctuation) in the original Test 7 font.
    source = Path(f"Latin{weight}-{style}.ttf")
    instance(core, weight, source)
    changed = set()
    with TTFont(source) as latin:
        assert latin["head"].unitsPerEm == font["head"].unitsPerEm == 1000
        cm = latin.getBestCmap()
        dest = font.getBestCmap()
        for cp, name in dest.items():
            if cp not in cm or name in changed:
                continue
            if not unicodedata.name(chr(cp), "").startswith(("LATIN CAPITAL LETTER ", "LATIN SMALL LETTER ")):
                continue
            adv = font["hmtx"][name][0]
            if adv != 550:
                continue
            src = cm[cp]
            assert latin["hmtx"][src][0] == adv, (cp, src, adv, latin["hmtx"][src])
            points, ends, flags = latin["glyf"][src].getCoordinates(latin["glyf"])
            if not points:
                continue
            # Same 1.08 bounded widening as personal.ink_width.widen_ink.
            lo, hi = min(x for x,y in points), max(x for x,y in points)
            factor = 1.08 if lo >= 0 and hi <= adv else 1.0
            if lo < adv / 2:
                factor = min(factor, adv / (adv - 2*lo))
            if hi > adv / 2:
                factor = min(factor, adv / (2*hi - adv))
            factor = max(1.0, factor)
            dx = (1 - factor) * adv / 2
            g = Glyph()
            g.numberOfContours = len(ends)
            g.endPtsOfContours = list(ends)
            g.flags = flags[:]
            g.program = Program()
            g.program.fromBytecode([])
            g.coordinates = GlyphCoordinates([(otRound(factor*x + dx), y) for x,y in points])
            g.recalcBounds(font["glyf"])
            font["glyf"][name] = g
            font["hmtx"][name] = (adv, g.xMin)
            changed.add(name)
    assert all(dest[ord(c)] in changed for c in string.ascii_letters)
    for tag in ("lwgt", "owgt"):
        font["meta"].data[tag] = str(weight).encode()
    return changed


def face(style, core):
    inp, = SRC.glob(f"*-{style}.ttf")
    ps = FAMILY.replace(" ", "") + "-" + style
    out = OUT / (ps + ".ttf")
    bold = style.startswith("Bold")
    with TTFont(inp) as f:
        cm = f.getBestCmap()
        letters = set_letters(f, core, style) if bold else set()
        targets = {n for c,n in cm.items() if is_han(c) and f["hmtx"][n][0] == 1100}
        assert all(cm[c] in targets for c in HAN)
        for n in targets:
            g = f["glyf"][n]
            assert not g.isComposite()
            if g.numberOfContours:
                for k,(x,y) in enumerate(g.coordinates):
                    g.coordinates[k] = (x, y8(y))
                g.recalcBounds(f["glyf"])
        display = style.replace("BoldItalic", "Bold Italic")
        for key,value in {1:FAMILY,3:f"8.005;Trial8;{ps}",4:f"{FAMILY} {display}",
                          6:ps,16:FAMILY}.items():
            f["name"].removeNames(nameID=key)
            f["name"].setName(value,key,3,1,0x409)
        f.save(out)
    with TTFont(inp) as old, TTFont(out) as new:
        assert old.getGlyphOrder() == new.getGlyphOrder()
        assert old.getBestCmap() == new.getBestCmap()
        assert new["name"].getDebugName(6) == ps
        for tag in ("GSUB","GPOS","OS/2"):
            if tag in old:
                assert old.getTableData(tag) == new.getTableData(tag), tag
        for field in ("ascent", "descent", "lineGap"):
            assert getattr(old["hhea"],field) == getattr(new["hhea"],field)
        assert int(new["meta"].data["cwgt"]) == (496 if bold else 266)
        for n in old.getGlyphOrder():
            assert old["hmtx"][n][0] == new["hmtx"][n][0]
            if n in letters:
                continue
            assert old["hmtx"][n] == new["hmtx"][n]
            p = old["glyf"][n].getCoordinates(old["glyf"])[0]
            q = new["glyf"][n].getCoordinates(new["glyf"])[0]
            if n in targets:
                assert len(p)==len(q) and all((x,y8(y))==v for (x,y),v in zip(p,q)), n
            else:
                assert p == q, n
        stats = dict(han_count=len(targets),latin_letters=len(letters),
                     han=measure(new,HAN),latin_weight=BOLD if bold else 300,
                     cjk_weight=496 if bold else 266)
        print("Verified", style, stats, flush=True)
        return stats


def build(cfg):
    OUT.mkdir(exist_ok=True)
    cores = variable_paths(Path("fonts/Variable"), cfg.family_name_compact)
    assert json.loads((SRC/"metrics.json").read_text())["trial"] == 7
    with ProcessPoolExecutor(max_workers=2) as pool:
        jobs = {s:pool.submit(face,s,cores[int(s.endswith("Italic"))])
                for s in ("Bold","BoldItalic","Regular","Italic")}
        faces = {k:v.result() for k,v in jobs.items()}
    for n in ("OFL.txt","AUTHORS.txt"):
        shutil.copy(SRC/n, OUT)
    (OUT/"metrics.json").write_text(json.dumps(dict(trial=8, source_trial=7,
        scale_y=SCALE,pivot=PIVOT,shift_y=SHIFT,faces=faces),indent=2)+"\n")


if __name__ == "__main__":
    run_command(build, ["--normal","--no-liga","--no-nf","--no-hinted","--format","variable"])
