"""Test 9: preserve Test 8, except for Latin Bold and Bold Italic at 550."""
import json
import shutil
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from fontTools.ttLib import TTFont
from personal.measure import HAN, measure
from personal.test7 import is_han
from personal.test8 import set_letters, PIVOT, SCALE, SHIFT
from scripts.pipeline.command import run_command
from scripts.pipeline.paths import variable_paths

SRC = Path("test8")
OUT = Path("trial")
FAMILY = "Maple Mono Compact V8 Test 9"
BOLD = 550


def face(style, core):
    inp, = SRC.glob(f"*-{style}.ttf")
    ps = FAMILY.replace(" ", "") + "-" + style
    out = OUT / (ps + ".ttf")
    bold = style.startswith("Bold")
    with TTFont(inp) as f:
        cm = f.getBestCmap()
        letters = set_letters(f, core, style, BOLD) if bold else set()
        targets = {n for c,n in cm.items() if is_han(c) and f["hmtx"][n][0] == 1100}
        assert all(cm[c] in targets for c in HAN)
        assert not targets.intersection(letters)
        display = style.replace("BoldItalic", "Bold Italic")
        for key,value in {1:FAMILY,3:f"8.005;Trial9;{ps}",4:f"{FAMILY} {display}",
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
            assert p == q, n
        assert int(new["meta"].data["lwgt"]) == (BOLD if bold else 300)
        assert len(letters) == (392 if bold else 0)
        stats = dict(han_count=len(targets),latin_letters=len(letters),
                     han=measure(new,HAN),latin_weight=BOLD if bold else 300,
                     cjk_weight=496 if bold else 266)
        print("Verified", style, stats, flush=True)
        return stats


def build(cfg):
    OUT.mkdir(exist_ok=True)
    cores = variable_paths(Path("fonts/Variable"), cfg.family_name_compact)
    assert json.loads((SRC/"metrics.json").read_text())["trial"] == 8
    with ProcessPoolExecutor(max_workers=2) as pool:
        jobs = {s:pool.submit(face,s,cores[int(s.endswith("Italic"))])
                for s in ("Bold","BoldItalic","Regular","Italic")}
        faces = {k:v.result() for k,v in jobs.items()}
    for n in ("OFL.txt","AUTHORS.txt"):
        shutil.copy(SRC/n, OUT)
    (OUT/"metrics.json").write_text(json.dumps(dict(trial=9, source_trial=8,
        scale_y=SCALE,pivot=PIVOT,shift_y=SHIFT,faces=faces),indent=2)+"\n")


if __name__ == "__main__":
    run_command(build, ["--normal","--no-liga","--no-nf","--no-hinted","--format","variable"])
