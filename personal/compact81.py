"""Build Maple Mono Compact V8.1 using the approved R1 Han and kana outlines."""

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from personal.build import instance, register
from personal.compat import restore_missing
from personal.measure import HAN
from personal.profile import audit_font, excluded_codepoint
from personal.reference import WORK
from personal.release_r1 import check_shaping
from personal.test7 import is_han
from personal.test8 import set_letters
from scripts.font_ops.fonttools import load_font, save_font_atomic
from scripts.pipeline.command import run_command
from scripts.pipeline.format.cjk.base import CJKBaseResolver
from scripts.pipeline.format.cjk.static import CJKStaticMergeJob, merge_job
from scripts.pipeline.paths import variable_paths

OUT = Path("release")
FAMILY = "Maple Mono Compact V8.1"


def outline(font, cp):
    glyph = font["glyf"][font.getBestCmap()[cp]]
    return glyph.getCoordinates(font["glyf"])


def face(cfg, entry, core, base, style):
    bold = style.startswith("Bold")
    latin = WORK / f"Latin-{style}.ttf"
    cn = WORK / f"Chinese-{style}.ttf"
    # Preserve the R1 symbol weights. Resample the bold alphabet separately.
    instance(core, 580 if bold else 300, latin)
    instance(base, 610 if bold else 300, cn)
    job = CJKStaticMergeJob(
        entry, style, str(latin), str(cn), str(WORK), cfg, "CN",
        is_nf=False, is_nf_propo=False,
    )
    merged = merge_job(job)
    source = Path("r1") / f"MapleMonoCompactV8-{style}.ttf"
    ps = f"MapleMonoCompactV81-{style}"
    target = OUT / f"{ps}.ttf"
    display = style.replace("BoldItalic", "Bold Italic")
    with load_font(source) as old, load_font(merged) as font:
        register(font, style, 580 if bold else 300, 496 if bold else 266)
        with load_font(WORK / f"v7-{style}.ttf") as v7:
            restore_missing(v7, font)
        if bold:
            assert len(set_letters(font, core, style, 550)) == 392
        cm, prev = font.getBestCmap(), old.getBestCmap()
        assert prev.keys() <= cm.keys()
        keep = {
            c for c in prev
            if (is_han(c) or 0x3040 <= c <= 0x30FF)
            and old["hmtx"][prev[c]][0] == 1100
        }
        for cp in sorted(keep):
            name = prev[cp]
            glyph = old["glyf"][name]
            assert not glyph.isComposite()
            font["glyf"][cm[cp]] = glyph
            font["hmtx"][cm[cp]] = old["hmtx"][name]
        names = {
            1: FAMILY, 3: f"8.010;Compact;{ps}", 4: f"{FAMILY} {display}",
            5: "Version 8.010", 6: ps, 16: FAMILY,
        }
        for key, value in names.items():
            font["name"].removeNames(nameID=key)
            font["name"].setName(value, key, 3, 1, 0x409)
        save_font_atomic(font, target)
    with load_font(source) as old, load_font(target) as font:
        cm, prev = font.getBestCmap(), old.getBestCmap()
        assert prev.keys() <= cm.keys()
        assert all(font["hmtx"][cm[c]][0] == old["hmtx"][prev[c]][0] for c in prev)
        assert all(outline(font, cp) == outline(old, cp) for cp in keep)
        assert set(HAN) <= keep
        assert font["head"].unitsPerEm == 1000
        assert font["OS/2"].usWeightClass == (700 if bold else 400)
        assert font["name"].getBestFamilyName() == FAMILY
        assert font["name"].getDebugName(6) == ps
        h = font["hhea"]
        assert (h.ascent, h.descent, h.lineGap) == (918, -270, 0)
        assert int(font["meta"].data["lwgt"]) == (550 if bold else 300)
        assert int(font["meta"].data["cwgt"]) == (496 if bold else 266)
        stats = audit_font(font)
        assert not any(map(excluded_codepoint, cm))
        assert not stats["nonmark_ligatures"] and not stats["coding_features"]
        assert outline(font, 101) != outline(old, 101)
        if style.endswith("Italic"):
            for cp in (0x2260, 0x2249):
                assert outline(font, cp) != outline(old, cp)
        check_shaping(target)
        return {
            "coverage": len(cm),
            "unchanged_han": sum(map(is_han, keep)),
            "changed": [c for c in "efk≠≉◒" if ord(c) in prev and outline(font, ord(c)) != outline(old, ord(c))],
        }


def build(cfg):
    OUT.mkdir(exist_ok=True)
    entry, = cfg.get_selected_cjk_entries()
    bases = CJKBaseResolver(cfg).resolve_variable_base(entry)
    cores = variable_paths(Path("fonts/Variable"), cfg.family_name_compact)
    jobs = {}
    with ProcessPoolExecutor(max_workers=2) as pool:
        for style in ("Regular", "Italic", "Bold", "BoldItalic"):
            i = int(style.endswith("Italic"))
            jobs[style] = pool.submit(face, cfg, entry, cores[i], bases[i], style)
        results = {key: job.result() for key, job in jobs.items()}
    Path("checks.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    run_command(build, ["--normal", "--no-liga", "--no-nf", "--no-hinted", "--cjk", "cn", "--format", "ttf"])
