# Maple Mono Compact V8

This branch starts at [Maple Mono v8.0](https://github.com/subframe7536/maple-font/releases/tag/v8.0).
[Compact V8 test](https://github.com/Defenceforce1/maple-font/actions/workflows/personal-v8.yml?query=branch%3Apersonal-v8)
creates a trial archive on eligible pushes. Open a successful run and download
**MapleMonoCompact-V8-Test1** under Artifacts. Check the commit in `metrics.json`
to distinguish runs. This workflow does not publish releases or change V7.

The [build workflow](.github/workflows/personal-v8.yml) copies
[the V8 preset](personal/upstream.json) into the runner's checkout, compiles
the narrow Latin masters and resolves the CN variable pair. The personal
builder reads [calibration.json](personal/calibration.json), samples both
axes, applies the V7 profile and compares the four merged faces with V7.
It translates Han and kana vertically by the nearest integer correction to
the centroid gap, capped at 20 units and limited by sampled vertical clearance.
Han and kana ink can shrink by up to 2% per axis to approach V7 median bounds. Advance widths are unchanged. The V8 cv95 feature restores full-width Roman numerals. The macOS job
checks family selection and compares installed reference faces separately.
Missing system faces are recorded as skipped. No Apple outlines are packaged.

The trial ZIP contains four TTFs, SHA256SUMS, licensing, inputs and reports.
Check the files with `shasum -a 256 -c SHA256SUMS` inside the extracted folder.
The summary uses the pre-shift measurements and the measured final gap.
Nine known V7 omissions are restored from matching flattened faces. Further coverage loss fails the build.

[Test 1 results and download](documentation/compact-v8-test1.md)

## Reference builds

Use [the V7 L300 C300 release](https://github.com/Defenceforce1/maple-font/releases/tag/personal-compact-l300-c300-b525-x108-103-line090-38497360671)
as the main visual reference. The [V7 index](https://github.com/Defenceforce1/maple-font/blob/v7/PERSONAL-BUILDS.md)
also contains trials with different settings. Download the ZIP and its matching SHA-256
file from the pinned release. Check the ZIP against both the supplied digest and the
digest recorded in the calibration file. A filename alone cannot identify a build.
The V7 branch can advance independently of the release commit.

| Reference | What to compare |
| --- | --- |
| Compact V7 | Column alignment, line spacing, apparent size, stroke density, punctuation and all four linked styles |
| Menlo | Latin x-height, capitals, digits, operators, counters and spacing within a cell |
| Hiragino Sans GB W3 and W6 | Upright Chinese regular and bold reference samples, including stroke density, vertical position and interior whitespace |

W3 and W6 are comparison faces. Their names do not specify axis coordinates for
WenYuan Rounded SC 1.110. Keep the Maple Latin and WenYuan Chinese outlines.
Use V7 for Chinese italics. Compare system fonts only when the exact face is
available. Verify the resolved family, style and glyph coverage to detect fallback.
Record the OS and face versions. Never commit, cache or redistribute Apple font files.

## Layout and tuning

- Keep 550 and 1100 unit advances at 1000 units per em, with zero advance for
  combining marks where appropriate. Start with line height 0.90 and preserve
  V7 hhea ascent 918 and descent -270. Check actual line spacing in Emacs.
- Start at 300 and 525 for Latin and Chinese independently. These are intended
  Maple-axis sample locations. Check the mapping to the Chinese source masters.
  Keep the upstream weight map strictly increasing. Sample outlines before
  registering Regular and Italic at 400 and Bold and Bold Italic at 700.
- Limit horizontal ink expansion to 8% for Latin and 3% for CJK initially.
  Preserve existing overhangs, mark positioning and box drawing. Prevent new
  collisions. Protect multi-line mathematical components from broken joins.
- Compare the final merged faces after narrowing and feature freezing. Keep the
  V7 grid when reference metrics disagree. Adjust optical size, vertical offset
  and weight separately. Record the measurements and reason for each change.
  Keep initial and accepted settings distinct.

### Measuring Chinese alignment

Adapt the [Yinshui method, section 3.3](https://mirrors.ctan.org/fonts/yinshui/yinshui.pdf).
Measure the 3,755 GB 2312 level-one characters from B0A1 through D7F9 in row
order (columns A1 through FE, ending at F9 in the last row). Check for duplicates
and report missing characters per face. Compare the same set of supported
characters across faces and flag incomplete samples.

1. Normalize outlines to 1000 units per em and use a common baseline, positive
   upwards. Compute the vertical centroid of the filled area of each character,
   excluding counters. Average character centroids with equal weight.
2. Report mean centroid, median ink width and height, and ink area relative to
   the cell. Include outliers and the gap between Chinese and Latin centroids.
   Compare this gap with V7. Chinese and Latin need not have identical centers.
3. Use the V7 minus V8 centroid difference as an initial shift estimate after
   scaling. Compare regular and bold separately. Review kana, punctuation,
   accents, descenders and adjacent lines before accepting any shift.
4. Check a fixed mixed-language sample at the same point size, display scale
   and rendering settings. Record missing reference faces as skipped.

```text
数学研究 Linear estimates 0O 1Il | Hx ag fj MW
中文(English), 中文（English）。「注」——例…… ① Ⅻ ⓐ
α β λ ω ∇ ∂ ∫ ∑ ∞ ≤ ≥ ≠ → ⇒   x_i := a_i + b_i
```

Compare the advances of enclosed characters and Roman numerals with V7 before
choosing cv95. Check glyphs added in V8 independently of the V7 coverage test.

## GitHub build and storage plan

| Location | Contents |
| --- | --- |
| Git, branch `personal-v8` | Configuration, scripts, tests, this guide, compact metrics and an index of accepted builds |
| GitHub Actions on Ubuntu | Build from a pinned revision with uv and the upstream lockfile. Set `MAPLE_NO_NATIVE=1` for the first comparison. Use temporary directories for downloaded fonts, intermediates and test installations. |
| GitHub Actions on macOS | Check Core Text style selection and measure available reference faces. Report missing faces explicitly. |
| Actions artifacts | Trial packages, checksums and detailed comparison reports. Start with seven days of retention. |
| GitHub Releases | Selected builds only. Attach the four-face ZIP, SHA-256 and a concise report with the source commit, inputs and accepted settings. |
| Local Mac | Keep installed fonts and only the candidate needed for visual acceptance. No permanent checkout, Python environment, Rust toolchain or build archive is required. |

Follow the [V7 workflow](https://github.com/Defenceforce1/maple-font/blob/v7/.github/workflows/personal-300.yml)
for build and test separation. Limit automatic V8 builds to relevant changes on
`personal-v8`. Documentation alone should not trigger compilation. Use branch
push triggers for V8 and enable manual runs from the default branch.
Keep write permissions confined to an explicit release job. Pin every release
tag to the tested commit. Use `personal-v8.0-test.N` for selected prereleases
and `personal-v8.0-rN` for accepted revisions. Use `personal-v8` as the
default development branch. Keep V7 as the latest stable download during
evaluation and maintain a separate V8 index.

## Acceptance checklist

- [ ] Four linked static unhinted CN TTFs with distinct V8 family and PostScript names, installable alongside V7.
- [ ] Verify actual sampled outlines, OS/2 weights, style bits and Core Text matching for all four faces.
- [ ] Check the 2:1 grid, vertical metrics, punctuation widths, tabular alignment and mixed Chinese and Latin line spacing.
- [ ] Compare V7 coverage, kana and language metadata, supplementary characters, Greek letters and mathematical components.
- [ ] Exclude Nerd Font icons, private-use code points, U+FB00 through U+FB06 and non-mark ligatures. Test combining marks and programming sequences with HarfBuzz.
- [ ] Record the V7 comparison, available Menlo and Hiragino measurements, and any skipped checks. Confirm final rendering in macOS Emacs before promotion.
