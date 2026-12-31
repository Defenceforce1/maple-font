"""Measure changes in the static faces, independently of display fallback."""
import json
from pathlib import Path
from statistics import median

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.statisticsPen import StatisticsPen
from fontTools.ttLib import TTFont


HAN = "".join(bytes([row, col]).decode("gb2312")
              for row in range(0xB0, 0xD8) for col in range(0xA1, 0xFF)
              if (row, col) <= (0xD7, 0xF9))
GROUPS = {
    "latin": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz",
    "digits": "0123456789",
    "ascii": "".join(chr(c) for c in range(33, 127) if not chr(c).isalnum()),
    "punctuation": "，。！？；：、（）《》“”‘’—…【】",
    "greek": "αβγδεζηθικλμνξοπρστυφχψωΓΔΘΛΞΠΣΥΦΨΩ",
    "han": HAN,
}


def sample(font):
    cmap = font.getBestCmap()
    glyphs = font.getGlyphSet()
    result = {}
    for c in "".join(GROUPS.values()):
        glyph = glyphs[cmap[ord(c)]]
        pen = DecomposingRecordingPen(glyphs)
        glyph.draw(pen)
        stats = StatisticsPen(glyphs)
        pen.replay(stats)
        result[c] = (glyph.width, pen.value, abs(stats.area))
    return result


def compare(style):
    path, = Path("trial").glob(f"*-{style}.ttf")
    with TTFont(f"fonts/personal-work/v7-{style}.ttf") as old, TTFont(path) as new:
        assert old["head"].unitsPerEm == new["head"].unitsPerEm == 1000
        a, b = sample(old), sample(new)
        if style == "Regular":
            # Keep this block count distinct from the mixed Emacs sample.
            for label, font in (("V7", old), ("V8", new)):
                cmap = font.getBestCmap()
                count = len(set(range(0x2200, 0x2300)).intersection(cmap))
                print("Operators", label, count, "of 256")
                print("Native", label, "".join(c for c in "αβλ∂∑∫∞∇≲ℕℝℤℂϑ⩽⅓①" if ord(c) in cmap))
    output = {}
    for key, chars in GROUPS.items():
        ratios = [b[c][2] / a[c][2] for c in chars if a[c][2]]
        row = dict(count=len(chars), same_advance=sum(a[c][0] == b[c][0] for c in chars),
                   same_path=sum(a[c][1] == b[c][1] for c in chars),
                   median_area_ratio=round(median(ratios), 4))
        if key != "han":
            row["changed_path"] = "".join(c for c in chars if a[c][1] != b[c][1])
            row["area_ratio"] = {c: round(b[c][2] / a[c][2], 4) for c in chars if a[c][2]}
        output[key] = row
        print(style, key, row["count"], row["same_advance"], row["same_path"],
              row["median_area_ratio"], row.get("changed_path", ""))
    return output


if __name__ == "__main__":
    data = {style: compare(style) for style in ("Regular", "Italic", "Bold", "BoldItalic")}
    Path("result/text.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
