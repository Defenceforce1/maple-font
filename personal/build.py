"""Build the four personal static faces from independent V8 Latin and CN axes."""
from concurrent.futures import ProcessPoolExecutor
import json
import os
import shutil
from pathlib import Path
from fontTools.misc.fixedTools import otRound
import uharfbuzz as hb

from personal.compat import restore_missing
from personal.contrast import check_contrast, select_bold
from personal.measure import HAN, LATIN, compare, measure
from personal.profile import apply_chinese_only_profile, audit_font, excluded_codepoint
from personal.reference import PROFILE, WORK
from scripts.font_ops.fonttools import load_font, instantiate_variable_font, save_font_atomic
from scripts.pipeline.command import run_command
from scripts.pipeline.format.cjk.base import CJKBaseResolver
from scripts.pipeline.format.cjk.static import CJKStaticMergeJob, merge_job
from scripts.pipeline.paths import variable_paths

DEST = Path("trial")
FAMILY = "Maple Mono Compact V8 Test 5"
PS = FAMILY.replace(" ", "")
OPTIONS = PROFILE["initial_values"]


def instance(source, weight, target):
    with load_font(source) as vf:
        axis, = vf["fvar"].axes
        assert axis.axisTag == "wght" and axis.minValue <= weight <= axis.maxValue
        print("Sampling", source, weight, "range", axis.minValue, axis.defaultValue, axis.maxValue)
        with instantiate_variable_font(vf, {"wght": weight}, static=True) as font:
            assert "fvar" not in font
            if "STAT" in font:
                del font["STAT"]
            save_font_atomic(font, target)


def register(font, style, latin, cjk):
    name = font["name"]
    ps = f"{PS}-{style}"
    display = style.replace("BoldItalic", "Bold Italic")
    for number, value in {1:FAMILY, 2:display, 3:f"8.005;CompactV8;{ps}", 4:f"{FAMILY} {display}",
                          6:ps, 16:FAMILY, 17:display}.items():
        name.removeNames(nameID=number)
        name.setName(value, number, 3, 1, 0x409)
    for number in [21, 22, 25]:
        name.removeNames(nameID=number)
    font["OS/2"].usWeightClass = latin
    font["meta"].data["lwgt"] = str(latin).encode()
    font["meta"].data["cwgt"] = str(cjk).encode()
    apply_chinese_only_profile(font, OPTIONS["latin"]["max_ink_scale_x"], OPTIONS["cjk"]["max_ink_scale_x"])
    assert all(advance in (0, 550, 1100) for advance, _ in font["hmtx"].metrics.values())
    font["post"].isFixedPitch = 1


def calibrate(font, report, ref, target):
    # Match the V7 Chinese-to-Latin centroid gap, avoiding sub-unit changes.
    gaps = {v:report["han"][v]["center"] - report["latin"][v]["center"] for v in ("v7","v8")}
    han = report["han"]["v8"]
    report.update(gaps=gaps)
    # Match Test 4 height without distorting the V8 pre-expansion outlines.
    scale = target["height"] / han["height"]
    assert .9 < scale < 1
    shift = target["center"] - han["center"]
    report.update(scale_x=scale, scale_y=scale, applied_shift=shift, test4=target)
    pivot = han["center"]
    cmap = font.getBestCmap()
    assert cmap.keys() == ref.getBestCmap().keys()
    refmap = ref.getBestCmap()
    names = {name for cp,name in cmap.items() if 0x3400 <= cp <= 0x4DBF
             or 0x4E00 <= cp <= 0x9FFF or 0xF900 <= cp <= 0xFAFF or 0x20000 <= cp <= 0x323AF}
    count = 0
    for name in names:
        glyph = font["glyf"][name]
        advance, _ = font["hmtx"][name]
        assert glyph.numberOfContours >= 0
        if not glyph.numberOfContours or advance != 1100:
            continue
        count += 1
        for index, (x, y) in enumerate(glyph.coordinates):
            glyph.coordinates[index] = (otRound(550 + (x-550)*scale),
                                        otRound(pivot + (y-pivot)*scale + shift))
        glyph.recalcBounds(font["glyf"])
        font["hmtx"][name] = (advance, glyph.xMin)
    report["scaled_han"] = count
    assert count >= 27000
    # Keep Test 4's previously calibrated kana and check the fixed grid.
    for cp, name in cmap.items():
        rn = refmap[cp]
        assert font["hmtx"][name][0] == ref["hmtx"][rn][0]
        if 0x3040 <= cp <= 0x30FF and name not in names:
            font["glyf"][name] = ref["glyf"][rn]
            font["hmtx"][name] = ref["hmtx"][rn]
        if cp < 128 or 0x2200 <= cp <= 0x22FF:
            assert font["glyf"][name].getCoordinates(font["glyf"])[0] == ref["glyf"][rn].getCoordinates(ref["glyf"])[0]


def verify(path, style, old, report):
    with load_font(path) as f:
        cm = f.getBestCmap()
        assert "fvar" not in f and f["post"].isFixedPitch
        for key, group in (("lwgt", "latin"), ("cwgt", "cjk")):
            assert int(f["meta"].data[key]) == report["outline_weights"][group]
        assert f["head"].unitsPerEm == 1000
        assert f["name"].getDebugName(6) == path.stem
        assert f["OS/2"].usWeightClass == PROFILE["registered_weights"][style]
        assert bool(f["OS/2"].fsSelection & 32) == bool(f["head"].macStyle & 1) == style.startswith("Bold")
        assert bool(f["OS/2"].fsSelection & 1) == bool(f["head"].macStyle & 2) == style.endswith("Italic")
        assert (f["hhea"].ascent, f["hhea"].descent) == (918,-270)
        assert all(f["hmtx"][cm[cp]][0] == 1100 for cp in HAN)
        assert all(f["hmtx"][cm[cp]][0] == 550 for cp in range(32,127))
        check = audit_font(f)
        assert not check["nonmark_ligatures"] and not check["coding_features"]
        assert check["kana"] and not any(map(excluded_codepoint, cm))
        assert "Jpan" in str(f["meta"].data)
        assert set(range(0x239b,0x23b4)) <= cm.keys()
        final_han = measure(f, HAN)
        report["final_han"] = final_han
        for axis in ("width", "height"):
            relative_error = final_han[axis] / (report["han"]["v8"][axis]*report["scale_x"]) - 1
            print("Han size", style, axis, final_han[axis], "vs uniform target", relative_error)
            assert abs(relative_error) <= 0.002
        report["han"]["area_ratio"] = round(final_han["mean_area"]/report["han"]["v7"]["mean_area"], 5)
        final_gap = final_han["center"] - measure(f, LATIN)["center"]
        report["final_gap"] = round(final_gap, 3)
        assert abs(final_gap - report["gaps"]["v8"] - report["applied_shift"]) < 0.5
        assert abs(final_gap - report["gaps"]["v7"]) <= abs(report["gaps"]["v8"] - report["gaps"]["v7"]) + 0.01
        before = old.getBestCmap().keys()
        lost = sorted(before - cm.keys())
        assert not lost, lost
        assert f["hmtx"][cm[0x216B]][0] == 1100
        print("Final comparison", style, "gap", report["final_gap"], "shift", report["applied_shift"],
              "area ratios", report["han"]["area_ratio"], report["latin"]["area_ratio"],
              "gained", len(cm.keys()-before), "restored", report["restored"])
        report.update(audit=check, codepoints=len(cm), gained=len(cm.keys()-before),
                      lost=[f"U+{cp:04X}" for cp in lost])
        print("Coverage", style, len(cm), "lost",len(lost),report["lost"][:20])
    font = hb.Font(hb.Face(path.read_bytes()))
    for text in ("-> <-- ==> == === != !== <= >= >>= ffi fi fl", "[TODO] [INFO] [BUG] [REVIEW] __", "A\u0301", "e\u0301", "a\u0308"):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(font, buf, dict.fromkeys(("liga","calt","dlig","ss01","ss02","ss03","ss04","ss07","ss08","ss09","ss10","ss11"),True))
        if text.isascii():
            assert [g.cluster for g in buf.glyph_infos] == list(range(len(text)))
            assert all(p.x_advance == 550 for p in buf.glyph_positions)
        else:
            assert sum(p.x_advance for p in buf.glyph_positions) == 550


def build_style(cfg, entry, cores, bases, style, weights):
    print("Building", style)
    index = int(style.endswith("Italic"))
    key = "bold" if style.startswith("Bold") else "regular"
    latin, cjk = (weights[group]["selected"] if key == "bold" else OPTIONS[group][key]
                  for group in ("latin", "cjk"))
    core = WORK / f"Latin-{style}.ttf"
    cn = WORK / f"Chinese-{style}.ttf"
    instance(cores[index], latin, core)
    instance(bases[index], cjk, cn)
    merged = merge_job(CJKStaticMergeJob(entry, style, str(core), str(cn), str(WORK), cfg, "CN", False))
    target = DEST / f"{PS}-{style}.ttf"
    with load_font(WORK / f"v7-{style}.ttf") as old:
        with load_font(merged) as font:
            register(font, style, latin, cjk)
            restored = restore_missing(old, font)
            report = compare(old, font)
            report["restored"] = restored
            report["outline_weights"] = {"latin": latin, "cjk": cjk}
            target4 = json.loads(Path("test4/metrics.json").read_text())["faces"][style]["test4"]
            with load_font(next(Path("test4").glob(f"*-{style}.ttf"))) as ref:
                calibrate(font, report, ref, target4)
            save_font_atomic(font, target)
        verify(target, style, old, report)
    print("Metrics",style,json.dumps(report,ensure_ascii=False)[:1250])
    return report


def build(cfg):
    DEST.mkdir(exist_ok=True)
    entry, = cfg.get_selected_cjk_entries()
    cores = variable_paths(Path("fonts/Variable"), cfg.family_name_compact)
    bases = CJKBaseResolver(cfg).resolve_variable_base(entry)
    weights = {"latin": select_bold(cores[0], "latin"), "cjk": select_bold(bases[0], "cjk")}
    with ProcessPoolExecutor(max_workers=2) as pool:
        jobs = {style:pool.submit(build_style, cfg, entry, cores, bases, style, weights)
                for style in PROFILE["registered_weights"]}
        results = {style:job.result() for style, job in jobs.items()}
    assert len(list(DEST.glob("*.ttf"))) == 4
    for name in ("OFL.txt", "AUTHORS.txt", "personal/calibration.json", "config.json"):
        shutil.copy(name, DEST)
    (DEST / "metrics.json").write_text(json.dumps(
        dict(commit=os.getenv("GITHUB_SHA"), faces=results, trial=5,
             weight_search=weights, contrast=check_contrast(results)), indent=2, ensure_ascii=False)+"\n")


if __name__ == "__main__":
    run_command(build, ["--normal","--no-liga","--no-nf","--no-hinted","--cjk","cn","--format","ttf"])
