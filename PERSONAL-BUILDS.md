# Maple Mono Compact V8.1

[Download](https://github.com/Defenceforce1/maple-font/releases/tag/personal-v8.1-r1) · [Settings](https://github.com/Defenceforce1/maple-font/blob/personal-v8.1-r1/personal/compact-v81.json) · [V8 R1 design notes](https://github.com/Defenceforce1/maple-font/blob/personal-v8.0-r1/PERSONAL-BUILDS.md)

Install all four unhinted CN TTFs. In graphical Emacs use
`(set-frame-font "Maple Mono Compact V8.1-26")`. V8 R1 can remain installed.

The Latin and symbol masters come from [Maple Mono v8.1](https://github.com/subframe7536/maple-font/releases/tag/v8.1).
The new lowercase e and italic math fixes are included. Keep the existing f and k
with cv14 and cv15 disabled. Coding ligatures and Nerd Font icons remain off.

The 26 pt reading test prioritizes Han proportions, white space between glyphs,
and the alignment and relative weight of Han and Latin capitals. Keep the exact
R1 full-width Han and kana outlines, including the accepted Han height correction
of 1.01 around y = 380 and a downward shift of 3 units. Apply no further scaling.

| Setting | Regular and Italic | Bold and Bold Italic |
| --- | ---: | ---: |
| Latin letters | 300 | 550 |
| Han | 266 | 496 |
| Symbols | 300 | 580 |
| Registered weight | 400 | 700 |
| Cell widths | 550 / 1100 | 550 / 1100 |

The grid uses 1000 units per em, line-height factor 0.90, ascent 918, descent
−270 and zero line gap. The comparison shows V8.1, V8 R1 and V7 in that order.

The GitHub workflow checks out the pinned upstream commit in a separate directory
and applies the personal preset and build module there. It verifies the R1 archive
digest, character coverage, outlines, advances, shaping and Core Text style selection.
Check the downloaded ZIP with `shasum -a 256 -c MapleMonoCompact-V8.1.sha256`
and check the extracted fonts with `shasum -a 256 -c SHA256SUMS`.
