"""Measure baseline-relative ink at a common 1000 UPM without raster hints."""
from statistics import mean, median
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.statisticsPen import StatisticsPen
from fontTools.pens.recordingPen import RecordingPen

HAN = tuple(ord(bytes([r, c]).decode("gb2312"))
            for r in range(0xB0, 0xD8) for c in range(0xA1, 0xFF)
            if (r, c) <= (0xD7, 0xF9))
assert len(set(HAN)) == len(HAN) == 3755
LATIN = tuple(map(ord, "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"))
SYMBOLS = "①②⑩Ⅻⓐ❶➊…—“”‘’λ∇∂∑∫∞αβ≤≥≠ƛ"


def measure(font, sample):
    cmap = font.getBestCmap()
    glyphs = font.getGlyphSet()
    scale = 1000 / font["head"].unitsPerEm
    rows = []
    for cp in sample:
        if cp not in cmap:
            continue
        recording = RecordingPen()
        glyphs[cmap[cp]].draw(recording)
        pen = StatisticsPen(glyphs)
        bounds = BoundsPen(glyphs)
        recording.replay(pen)
        recording.replay(bounds)
        if not bounds.bounds or not pen.area:
            continue
        x1, y1, x2, y2 = bounds.bounds
        rows.append((pen.meanY * scale, (x2-x1)*scale, (y2-y1)*scale,
                     abs(pen.area)*scale**2, y1*scale, y2*scale))
    if not rows:
        raise ValueError("No matching glyphs")
    cy, w, h, area, low, high = zip(*rows)
    return dict(count=len(rows), center=round(mean(cy), 3),
                width=round(median(w), 3), height=round(median(h), 3),
                mean_area=round(mean(area), 2), bottom=round(min(low), 2),
                top=round(max(high), 2))


def widths(font):
    cmap = font.getBestCmap()
    return {c: font["hmtx"][cmap[ord(c)]][0] if ord(c) in cmap else None for c in SYMBOLS}


def compare(old, new):
    common = old.getBestCmap().keys() & new.getBestCmap().keys()
    report = {}
    for key, sample in [("han", HAN), ("latin", LATIN)]:
        shared = [cp for cp in sample if cp in common]
        before, after = measure(old, shared), measure(new, shared)
        assert before["count"] == after["count"] == len(sample), (key, before, after)
        report[key] = dict(v7=before, v8=after,
                           area_ratio=round(after["mean_area"]/before["mean_area"], 5))
    report["v7_widths"] = widths(old)
    report["v8_widths"] = widths(new)
    return report
