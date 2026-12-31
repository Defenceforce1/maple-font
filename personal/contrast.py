"""Choose stronger bold instances without changing text weight or cell widths."""
from fontTools.pens.statisticsPen import StatisticsPen
from fontTools.ttLib import TTFont

from personal.measure import HAN, LATIN
from personal.reference import PROFILE


def select_bold(path, group):
    # Ratios between two bold instances of the same master largely cancel
    # the fixed ink expansion applied later. Verify the final static files too.
    sample = LATIN if group == "latin" else HAN[::23]
    config = PROFILE["bold_trial"]
    base = PROFILE["initial_values"][group]["bold"]
    scores = {}
    with TTFont(path) as font:
        cmap = font.getBestCmap()
        for weight in config["candidates"]:
            axis = font["fvar"].axes[0]
            assert axis.axisTag == "wght" and axis.minValue <= weight <= axis.maxValue
            glyphs = font.getGlyphSet(location={"wght": weight})
            total = 0
            for cp in sample:
                pen = StatisticsPen(glyphs)
                glyphs[cmap[cp]].draw(pen)
                total += abs(pen.area)
            scores[weight] = total
    ratios = {w: round(area / scores[base], 5) for w, area in scores.items()}
    chosen = min(ratios, key=lambda w: abs(ratios[w] - config[group]))
    assert chosen > base
    print("Bold trial", group, ratios, "selected", chosen)
    return dict(selected=chosen, area_vs_first_bold=ratios, sample_size=len(sample))


def check_contrast(faces):
    result = {}
    for bold, plain in [("Bold", "Regular"), ("BoldItalic", "Italic")]:
        result[bold] = {}
        for group in ("latin", "han"):
            def ink(style, revision):
                face = faces[style]
                if group == "han" and revision == "v8":
                    return face["final_han"]["mean_area"]
                return face[group][revision]["mean_area"]

            ratios = {r: round(ink(bold, r) / ink(plain, r), 5) for r in ("v7", "v8")}
            print("Contrast", bold, group, ratios)
            assert ratios["v7"] < ratios["v8"] < ratios["v7"] * 1.10, ratios
            result[bold][group] = ratios
    return result
