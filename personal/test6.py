"""Make the sixth trial from the verified third trial, retaining its spacing."""
import json
import shutil
from pathlib import Path
from fontTools.misc.roundTools import otRound
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph
from personal.measure import HAN, measure

SOURCE = Path("test3")
DEST = Path("trial")
FAMILY = "Maple Mono Compact V8 Test 6"
SCALE = 0.99


def is_han(cp):
    return (0x3400 <= cp <= 0x4DBF or 0x4E00 <= cp <= 0x9FFF
            or 0xF900 <= cp <= 0xFAFF or 0x20000 <= cp <= 0x323AF)


def scale_face(style, before):
    path, = SOURCE.glob(f"*-{style}.ttf")
    ps = FAMILY.replace(" ", "") + "-" + style
    out = DEST / (ps + ".ttf")
    with TTFont(path) as font:
        cmap, glyf = font.getBestCmap(), font["glyf"]
        advances = {k: v[0] for k, v in font["hmtx"].metrics.items()}
        names = {name for cp, name in cmap.items() if is_han(cp) and advances[name] == 1100}
        assert all(cmap[cp] in names for cp in HAN)
        pivot = before["center"]
        # Expand composites before touching any component, so nothing scales twice.
        for name in names:
            g = glyf[name]
            if g.isComposite():
                coords, ends, flags = g.getCoordinates(glyf)
                flat = Glyph()
                flat.coordinates, flat.endPtsOfContours, flat.flags = coords, ends, flags
                flat.numberOfContours = len(ends)
                from fontTools.ttLib.tables.ttProgram import Program
                flat.program = Program()
                flat.program.fromBytecode([])
                glyf[name] = flat
        for name in names:
            g = glyf[name]
            if g.numberOfContours <= 0:
                continue
            for i, (x, y) in enumerate(g.coordinates):
                g.coordinates[i] = (x,
                                    otRound(pivot + (y-pivot)*SCALE))
            g.recalcBounds(glyf)
            font["hmtx"][name] = (advances[name], g.xMin)
        display = style.replace("BoldItalic", "Bold Italic")
        for number, value in {1:FAMILY, 3:f"8.005;Trial6;{ps}", 4:f"{FAMILY} {display}",
                              6:ps, 16:FAMILY}.items():
            font["name"].removeNames(nameID=number)
            font["name"].setName(value, number, 3, 1, 0x409)
        font.save(out)
    with TTFont(path) as old, TTFont(out) as new:
        assert old.getBestCmap() == new.getBestCmap()
        assert {k:v[0] for k,v in new["hmtx"].metrics.items()} == advances
        for cp, name in cmap.items():
            if cp < 128 or 0x2200 <= cp <= 0x22FF or 0x3000 <= cp <= 0x303F:
                assert old["glyf"][name].getCoordinates(old["glyf"])[0] == new["glyf"][name].getCoordinates(new["glyf"])[0]
        after = measure(new, HAN)
        ref = json.loads(Path("test4/metrics.json").read_text())["faces"][style]["test4"]
        assert abs(after["width"] - before["width"]) < 0.01
        assert abs(after["height"] - ref["height"]) < 0.01
        assert abs(after["center"] - before["center"]) < 0.5
        with TTFont(next(Path("test4").glob(f"*-{style}.ttf"))) as t4:
            for name in names:
                points = new["glyf"][name].getCoordinates(new["glyf"])[0]
                xs = old["glyf"][name].getCoordinates(old["glyf"])[0]
                ys = t4["glyf"][name].getCoordinates(t4["glyf"])[0]
                assert len(xs) == len(ys) == len(points)
                assert all(p == (a[0], b[1]) for p,a,b in zip(points,xs,ys)), name
        print(style, len(names), before, after, flush=True)
        return dict(han_glyphs=len(names), test3=before, test6=after)


if __name__ == "__main__":
    meta = json.loads((SOURCE / "metrics.json").read_text())
    assert meta["trial"] == 3
    DEST.mkdir(exist_ok=True)
    for filename in ("OFL.txt", "AUTHORS.txt"):
        shutil.copy(SOURCE / filename, DEST)
    faces = {style:scale_face(style, data["final_han"]) for style,data in meta["faces"].items()}
    assert len(faces) == 4
    (DEST / "metrics.json").write_text(json.dumps(dict(trial=6, source=meta["commit"],
        han_scale_x=1, han_scale_y=SCALE, faces=faces), indent=2) + "\n")
