# Compact V8 test 1

[Build source](https://github.com/Defenceforce1/maple-font/commit/43e1cbe1aa7c370cf582b942ee3b1cf30ba6d360) · [Actions run](https://github.com/Defenceforce1/maple-font/actions/runs/52890456052) · [Trial ZIP](https://github.com/Defenceforce1/maple-font/actions/runs/52890456052/artifacts/18298279269)

The artifact expires on 2027-01-07 UTC. Rebuild from the source commit with
the pinned [V7 reference](../personal/calibration.json) after expiration.
The four static files total 72,992,252 bytes. The Actions ZIP is 40,218,007 bytes.
Its SHA-256 is `316d36838a399566427c58deade8290eb1a4706ce5478db42f22a5f0f8306bb6`.

## Coverage

All four faces have 30,973 Unicode mappings, including all 22,711 mappings in
the corresponding V7 face, 6,592 CJK Extension A characters and all 256
Mathematical Operators at U+2200 through U+22FF. The grid remains 550/1100.
The V7 reference supplies nine missing outlines (U+019B, U+01D6, U+01D8,
U+01DA, U+01DC, U+02B0, U+2630, U+312E and U+312F). No Nerd Font assets,
private-use mappings or non-mark ligatures are present. The full-width cv95
choice restores the advance of U+216B. Check the different numbering styles
in the editor since U+2460 and U+278A span two cells and U+2776 spans one.

## Optical fit

Each row compares 3,755 GB 2312 level-one characters with 62 Latin letters
and digits at 1000 UPM. Gap measures Han minus Latin vertical ink center.
The area columns compare the final font to V7. Ink area also responds to
scaling and does not directly measure stroke width.

| Face | V7 gap | V8 initial | Shift | V8 final | Latin area | Han area |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Regular | 48.65 | 41.20 | +7 | 48.16 | 101.34% | 103.49% |
| Italic | 48.64 | 41.25 | +7 | 48.21 | 100.86% | 102.72% |
| Bold | 50.29 | 41.98 | +8 | 49.93 | 100.40% | 98.09% |
| Bold Italic | 50.31 | 42.00 | +8 | 49.96 | 99.92% | 97.35% |

The final Regular Han centroid is 382.18, compared with 382.83 in V7.
The macOS reference run measured 383.56 for Hiragino Sans GB W3.
The V8 Regular Latin centroid is 334.02, compared with 334.18 in V7 and
335.55 for Menlo Regular. Reference measurements guide visual review.
The position adjustment uses V7. Check real text in Emacs before promotion.

## macOS verification

The [macOS 26.7.3 check](https://github.com/Defenceforce1/maple-font/actions/runs/52890456052/job/163752994101)
verified the four SHA-256 checksums in the original trial artifact. Core Text
selected the expected PostScript name and style traits for each face. At
14 pt, all four measured 7.7 pt for A and 15.4 pt for 中. Registration lasted
only for the lifetime of the test process.

All six reference faces were available. The following vertical ink centers
use the same 1000 UPM scale and the corresponding Latin or Han sample above.

| System face | Center |
| --- | ---: |
| Menlo Regular | 335.550 |
| Menlo Italic | 335.281 |
| Menlo Bold | 334.924 |
| Menlo Bold Italic | 334.803 |
| Hiragino Sans GB W3 | 383.559 |
| Hiragino Sans GB W6 | 383.712 |

## Storage experiment

The shipped fonts were left intact. For each face, run the same FontTools
4.61.1 subset pass with all mapped code points and again with the indicated
set removed. Keep all layout features, names and the meta table. Sum the
size differences over four faces using ZIP Deflate level 6 for compressed
sizes. Results include any dependent glyphs that become unused. Compression
and shared glyphs make the combined result non-additive.

| Excluded set | Code points per face | TTF bytes saved | ZIP bytes saved |
| --- | ---: | ---: | ---: |
| U+2150–215E fractions | 15 | 18,464 | 4,721 |
| All vulgar fractions including ¼ ½ ¾ | 18 | 21,880 | 6,165 |
| Enclosed and styled numeric labels | 150 | 283,012 | 101,840 |
| 15 fractions and 150 labels together | 165 | 301,456 | 107,244 |
| CJK Extension A alone | 6,592 | 17,570,928 | 9,936,500 |

Labels include Unicode category No in U+2460–24FF, U+2776–2793, U+3248–324F,
U+3251–325F and U+32B1–32BF. Roman numerals and superscripts were excluded
from this experiment. Keep these characters for the first trial. Removing
Extension A would reduce coverage and may lead to fallback fonts.
