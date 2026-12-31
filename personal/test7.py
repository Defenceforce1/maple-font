"""Trial 7: use the V8 Han weight axis inside the exact Test 3 ink boxes."""
import json
import shutil
from concurrent.futures import ProcessPoolExecutor
from math import ceil
from pathlib import Path
from statistics import median, mean

from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from personal.measure import HAN, measure
from personal.reference import WORK
from scripts.pipeline.command import run_command
from scripts.pipeline.format.cjk.base import CJKBaseResolver

DEST = Path("trial")
SOURCE = Path("test3")
FAMILY = "Maple Mono Compact V8 Test 7"
SAMPLE = HAN[::23]


def is_han(cp):
    return (0x3400 <= cp <= 0x4DBF or 0x4E00 <= cp <= 0x9FFF
            or 0xF900 <= cp <= 0xFAFF or 0x20000 <= cp <= 0x323AF)


def bounds(glyph):
    pen = BoundsPen(None)
    glyph.draw(pen)
    return pen.bounds


def fitted(glyphs, name, box):
    trace = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(trace)
    pen = BoundsPen(None)
    trace.replay(pen)
    x, y, r, t = pen.bounds
    a, b, c, d = box
    sx, sy = (c-a)/(r-x), (d-b)/(t-y)
    output = TTGlyphPen(None)
    trace.replay(TransformPen(output, (sx, 0, 0, sy, a-x*sx, b-y*sy)))
    return output.glyph()


class Stems(BasePen):
    """Sample near-parallel stroke edges, counting overlapping fills once."""
    def __init__(self):
        super().__init__(None)
        self.cuts = [{}, {}]

    def _moveTo(self, p):
        self.start = self.last = p

    def _lineTo(self, p):
        for axis in (0, 1):
            x, y = self.last[axis], self.last[1-axis]
            u, v = p[axis], p[1-axis]
            if u == x:
                continue
            slope = (v-y)/(u-x)
            for k in range(ceil((min(x,u)-.37)/10), ceil((max(x,u)-.37)/10)):
                self.cuts[axis].setdefault(k, []).append(
                    (y+(k*10+.37-x)*slope, 1 if u>x else -1, abs(slope)<.05))
        self.last = p

    def _qCurveToOne(self, p, q):
        x, y = self.last
        for i in range(1, 9):
            t = i/8
            u = 1-t
            self._lineTo((x*u*u+2*u*t*p[0]+t*t*q[0], y*u*u+2*u*t*p[1]+t*t*q[1]))

    def _closePath(self):
        self._lineTo(self.start)

    def result(self):
        vals = []
        ink = 0
        for axis, cuts in enumerate(self.cuts):
            widths = []
            for line in cuts.values():
                winding = 0
                for pos, sign, straight in sorted(line):
                    if not winding:
                        begin, flat = pos, straight
                    winding += sign
                    if not winding:
                        w = pos-begin
                        if flat and straight and 10<w<175:
                            widths.append(w)
                        if axis == 0:
                            ink += w
            vals.append(median(widths) if len(widths)>=5 else None)
        return (*vals, ink)


def metrics(g):
    pen = Stems()
    g.draw(pen)
    return pen.result()


def select(path, style):
    src, = SOURCE.glob(f"*-{style}.ttf")
    with TTFont(path) as vf, TTFont(src) as t3, TTFont(WORK/f"v7-{style}.ttf") as old:
        cmap, refmap, last = vf.getBestCmap(), old.getBestCmap(), t3.getBestCmap()
        ref, fixed = old.getGlyphSet(), t3.getGlyphSet()
        sample = [(cmap[c],bounds(fixed[last[c]]),metrics(ref[refmap[c]]))
                  for c in SAMPLE if c in cmap]
        assert len(sample)>150
        scores = {}

        def check(w):
            if w not in scores:
                gs = vf.getGlyphSet(location={"wght":w})
                ratios = [[],[],[]]
                for name,box,baseline in sample:
                    shape = fitted(gs,name,box)
                    pen = Stems()
                    shape.draw(pen,None)
                    for values, a, b in zip(ratios,pen.result(),baseline):
                        if a and b:
                            values.append(a/b)
                diffs = [round(median(v)-1,5) for v in ratios]
                scores[w] = diffs
                print("Weight",style,w,"horizontal, vertical, fill",diffs,flush=True)
            return scores[w]

        lo, hi = (420,610) if style=="Bold" else (160,300)
        while lo<=hi:
            mid = (lo+hi)//2
            h,v,a = check(mid)
            if h+v+0.65*a < 0:
                lo = mid+1
            else:
                hi = mid-1
        for w in range(lo-2,lo+3):
            check(w)
        def loss(w):
            h,v,a = scores[w]
            return h*h+v*v+.65*a*a
        chosen = min(scores,key=loss)
        print("Selected",style,chosen,scores[chosen],flush=True)
        return chosen, scores


def face(path, style, weight):
    src, = SOURCE.glob(f"*-{style}.ttf")
    ps = FAMILY.replace(" ", "")+"-"+style
    out = DEST/(ps+".ttf")
    with TTFont(src) as font, TTFont(path) as vf:
        cmap, m = font.getBestCmap(), vf.getBestCmap()
        ref, gs = font.getGlyphSet(), vf.getGlyphSet(location={"wght":weight})
        targets = {name:cp for cp,name in cmap.items() if is_han(cp) and cp in m
                   and font["hmtx"][name][0]==1100}
        assert all(cmap[cp] in targets for cp in HAN)
        for name,cp in targets.items():
            box = bounds(ref[name])
            if not box:
                continue
            g = fitted(gs,m[cp],box)
            g.recalcBounds(font["glyf"])
            font["glyf"][name] = g
            font["hmtx"][name] = (1100,g.xMin)
        display = style.replace("BoldItalic","Bold Italic")
        for number,value in {1:FAMILY,3:f"8.005;Trial7;{ps}",4:f"{FAMILY} {display}",
                             6:ps,16:FAMILY}.items():
            font["name"].removeNames(nameID=number)
            font["name"].setName(value,number,3,1,0x409)
        font["meta"].data["cwgt"] = str(weight).encode()
        font.save(out)
    with TTFont(src) as old, TTFont(out) as new:
        assert old.getBestCmap()==new.getBestCmap()
        assert old.getGlyphOrder()==new.getGlyphOrder()
        a,b = old["hmtx"].metrics, new["hmtx"].metrics
        assert all(a[n][0]==b[n][0] for n in a)
        for tag in ("GSUB","GPOS","OS/2"):
            if tag in old:
                assert old.getTableData(tag)==new.getTableData(tag)
        for n in a.keys()-targets.keys():
            assert a[n]==b[n]
            assert old["glyf"][n].getCoordinates(old["glyf"])[0] == new["glyf"][n].getCoordinates(new["glyf"])[0]
        before, after = old.getGlyphSet(), new.getGlyphSet()
        errors = []
        for n in targets:
            x,y = bounds(before[n]),bounds(after[n])
            if x:
                errors.append(max(abs(v-u) for u,v in zip(x,y)))
        assert max(errors)<1.01, max(errors)
        metrics7 = measure(new,HAN)
        print("Verified",style,weight,len(targets),max(errors),metrics7,flush=True)
        return dict(weight=weight, han_count=len(targets), max_box_error=max(errors),
                    mean_box_error=mean(errors), han=metrics7)


def build(cfg):
    DEST.mkdir(exist_ok=True)
    entry, = cfg.get_selected_cjk_entries()
    bases = CJKBaseResolver(cfg).resolve_variable_base(entry)
    with ProcessPoolExecutor(max_workers=2) as pool:
        picks = {st:pool.submit(select,bases[0],st) for st in ("Regular","Bold")}
        search = {st:f.result() for st,f in picks.items()}
        jobs = {st:pool.submit(face,bases[int(st.endswith("Italic"))],st,
                              search["Bold" if st.startswith("Bold") else "Regular"][0])
                for st in ("Regular","Bold","Italic","BoldItalic")}
        faces = {k:f.result() for k,f in jobs.items()}
    for filename in ("OFL.txt","AUTHORS.txt"):
        shutil.copy(SOURCE/filename, DEST)
    (DEST/"metrics.json").write_text(json.dumps(dict(trial=7,source_trial=3,
        search=search,faces=faces),indent=2)+"\n")


if __name__=="__main__":
    run_command(build, ["--normal","--no-liga","--no-nf","--no-hinted","--cjk","cn","--format","ttf"])
