"""Write the measurements of the serialized test fonts to the Actions run."""
import json
import os
from pathlib import Path


def summarize(faces):
    weights = faces["Bold"]["outline_weights"]
    lines = ["## Maple Mono Compact V8 · Test 3", "",
             f"Bold and Bold Italic use Latin {weights['latin']} and CJK {weights['cjk']}.",
             "Regular and Italic remain at 300. Han height and width follow V7. Style registration stays at 400/700.", "",
             "All distances in design units at 1000 UPM. Area ratios use V7 as 1.00.",
             "", "|Style|Han sample|V7 gap|V8 gap before|Y shift|V8 gap after|Latin area|Han area|Added|Missing|",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for style, r in faces.items():
        lines.append(f"|{style}|{r['han']['v8']['count']}|{r['gaps']['v7']:.2f}|{r['gaps']['v8']:.2f}|"
                     f"{r['applied_shift']}|{r['final_gap']:.2f}|{r['latin']['area_ratio']:.3f}|"
                     f"{r['han']['area_ratio']:.3f}|{r['gained']}|{len(r['lost'])}|")
    lines += ["", "Gap = mean Han ink center minus mean Latin ink center.",
              "The tests cover all four linked styles. Check visual comfort in Emacs before promotion.", ""]
    for style, r in faces.items():
        if r["lost"]:
            lines.append(f"- {style} missing compared with V7: " + ", ".join(r["lost"][:30]))
    return "\n".join(lines)+"\n"


if __name__ == "__main__":
    metrics = json.loads(Path("trial/metrics.json").read_text())
    summary = summarize(metrics["faces"])
    Path("trial/REPORT.md").write_text(summary)
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a") as out:
            out.write(summary)
