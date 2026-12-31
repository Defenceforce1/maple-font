# Maple Mono Compact V8 R1

[Download R1](https://github.com/Defenceforce1/maple-font/releases/tag/personal-v8.0-r1) · [Final settings and input hashes](https://github.com/Defenceforce1/maple-font/blob/personal-v8.0-r1/personal/compact-v8-r1.json) · [V7 reference](https://github.com/Defenceforce1/maple-font/releases/tag/personal-compact-l300-c300-b525-x108-103-line090-38497360671)

**Test 9 was accepted on 2026-12-31.** Install all four unhinted TTFs and choose
`Maple Mono Compact V8`. In graphical Emacs, use `(set-frame-font "Maple Mono Compact V8-26")`.
V7 and the trial families have distinct names. R1 keeps the approved outlines,
advances, spacing, layout features and style links. Only the name records and
the required whole-file checksum change.

## What determined the choice

1. **Han shape and strokes.** Compare the visible body, counters and horizontal
   and vertical strokes. V7 has projecting stroke ends. A rounded V8 glyph can
   look flatter at the same bounding-box height. Compare the body without those
   tips as a visual check. Preserve all strokes in the font. Uniform scaling in
   Test 5 did not give the desired proportions. Use one fitting rule across Han.
2. **Spacing.** Keep the V7 two-column grid and compare the actual white space
   between adjacent characters. Check full-width punctuation, parentheses,
   digits and formulas in continuous text without added spaces.
3. **Mixed text.** Compare Han with capitals as well as lowercase text. Check
   the relative ink centers, the dollar sign and the contrast from regular to
   bold in both scripts. Use 26 pt in graphical macOS Emacs as the primary
   reading size. Check 16, 22, 32 and 40 pt for size-dependent effects.

## Final settings

| Setting | Regular and Italic | Bold and Bold Italic |
| --- | ---: | ---: |
| Latin letter axis | 300 | 550 |
| Han axis | 266 | 496 |
| OS/2 style weight | 400 | 700 |
| Advance, Latin / full-width Han | 550 / 1100 | 550 / 1100 |
| Units per em | 1000 | 1000 |
| Ascent / descent / line gap | 918 / −270 / 0 | 918 / −270 / 0 |

- The base is Maple Mono v8.0, personal font version 8.005, Narrow, CN with
  kana, line-height factor 0.90. No coding ligatures, Nerd Font icons or
  hinting. The initial horizontal ink expansion is bounded at 1.08 for Latin
  and 1.03 for CJK. These are caps before fitting, not final width multipliers.
- Keep Test 3's fitted ink boxes. Test 7 fits Han at 266 / 496 to those boxes.
  For all 27,612 targeted Han glyphs per face, Test 8 keeps x and applies
  `y = otRound(380 + 1.01 * (y - 380) - 3)` to Test 7 coordinates, with
  positive y upward. Test 9 preserves that result. The JSON file records the
  earlier dimensions and origins separately from the accepted weights.
- Test 9 changes the 392 eligible Latin letters per bold face from 535 to 550.
  The change includes Bold Italic. Digits, punctuation, math symbols and
  all other glyphs keep their Test 8 designs. The registered weights select
  styles in applications and are independent of the sampled outline weights.

## Reading check

[26 pt comparison run](https://github.com/Defenceforce1/maple-font/actions/runs/52949078315) · [Accepted font build](https://github.com/Defenceforce1/maple-font/actions/runs/52947813945)

In GNU Emacs 31.1 on macOS, one Latin cell measured 14 px, a Han cell 28 px
and the line height 31 px at 26 pt. The sample included H国H, O圆O, 田ABC目,
PDE与ODE, $f(x)=x^2$, 定理(Theorem) and 证明(Proof). At a 20% ink threshold,
国 and 圆 measured 23 px high, H and O 21 px, and the dollar sign 25 px.
田, 目 and 日 were 22 px against 23 px in V7. A further global height increase
would also stretch the already well-matched characters.

| Comparison | V7 | Test 8 | Test 9 |
| --- | ---: | ---: | ---: |
| Mean filled area of bold Han / mean filled area of bold capitals | 2.3175 | 2.3510 | 2.3204 |
| Screen ink increase from regular to bold for PDE and ODE at 26 pt | 24.5% | 23.9% | 25.4% |

The area ratio uses 3,755 GB 2312 level-one Han and A–Z measured from the
outlines. The second row uses summed pixel darkness in the Emacs specimen.
Test 8 is closer for some isolated English words. Test 9 restores the
overall Han-to-capital balance to within about 0.12% of V7 and gives capital
abbreviations adequate emphasis. The slightly stronger Proof was accepted.
No separate rules for individual Han or point sizes are needed.

## Verification and source

The [read-only verification workflow](.github/workflows/compact-r1.yml)
checks the published ZIP against the pinned tag and SHA-256 digest. It restores
the original Test 9 names in a temporary directory, verifies all four original
file hashes, repeats promotion and checks the R1 hashes again. No temporary
Actions artifact is needed.

[26 pt Emacs screenshot](https://github.com/Defenceforce1/maple-font/releases/download/personal-v8.0-r1/Emacs-Compact-V8-R1-26pt.png) · [Verification report](https://github.com/Defenceforce1/maple-font/releases/download/personal-v8.0-r1/MapleMonoCompactV8-R1-report.txt)

Run `shasum -a 256 -c MapleMonoCompactV8-R1.sha256` next to the downloaded ZIP.
After extraction run `shasum -a 256 -c SHA256SUMS` in the font folder.
The release report includes the tested commit, face digests, coverage,
macOS reference measurements and actual Emacs font selection.
The release screenshot shows R1, Test 9 and V7 from top to bottom.

The source stages run in order from the repository root in a clean checkout
of tag `personal-v8.0-r1`. The intermediate directories are disposable.
Use the release ZIP for the exact accepted files. New builds can differ in
timestamps. The promotion check requires byte-identical input hashes.

```sh
export MAPLE_NO_NATIVE=1
uv sync --locked --python 3.13
cp personal/upstream.json config.json
uv run python -m personal.reference
uv run build.py --normal --no-liga --no-nf --no-hinted --format variable
uv run python -m personal.build
mv trial test3
uv run python -m personal.test7
mv trial test7
uv run python -m personal.test8
mv trial test8
uv run python -m personal.test9
```

For promotion, place the exact approved Test 9 TTFs in `candidate/` and run
`uv run python -m personal.release_r1`. The release step checks the original
hashes, compares every non-naming table, checks legacy coverage and verifies
HarfBuzz shaping. Only the release ZIP and its checksum are needed to install.
