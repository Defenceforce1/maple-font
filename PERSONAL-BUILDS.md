# Personal builds · 个人构建

These are custom builds from this fork. Each link opens a release with its ZIP files and corresponding SHA-256 files. Match both files within the same release, since different profiles may reuse filenames.

同名 ZIP 可能对应不同版本。请从同一行的发行页下载字体包和配套的校验文件。Latin 和 Chinese 分别表示西文与中文的常规字重，Bold 表示粗体字重。百分比表示字形加宽幅度。

[当前构建配置 / Active profile](.github/workflows/personal-300.yml) · Narrow, Latin 300 / Chinese 300, Bold 525, line height 0.90. [Matching build / 对应构建](https://github.com/Defenceforce1/maple-font/releases/tag/personal-compact-l300-c300-b525-x108-103-line090-38497360671)

<!-- personal-releases -->
| Build / 构建 | Profile / 字体配置 | ZIP |
| --- | --- | ---: |
| [38497360671](https://github.com/Defenceforce1/maple-font/releases/tag/personal-compact-l300-c300-b525-x108-103-line090-38497360671) | Maple Mono Compact CN — Latin 300 +8%, Chinese 300 +3%, Bold 525, line 0.90, fixed style matching | 1 |
| [38495565192](https://github.com/Defenceforce1/maple-font/releases/tag/personal-compact-l400-c300-b525-x108-103-line090-38495565192) | Maple Mono Compact CN — Latin 400 +8%, Chinese 300 +3%, Bold 525, line 0.90, fixed style matching | 1 |
| [38357562240](https://github.com/Defenceforce1/maple-font/releases/tag/personal-compact-l350-c300-b525-x105-103-line090-38357562240) | Maple Mono Compact CN — Latin 350 +5%, Chinese 300 +3%, Bold 525, line 0.90, fixed style matching | 1 |
| [38355352939](https://github.com/Defenceforce1/maple-font/releases/tag/personal-compact-350-525-line090-38355352939) | Maple Mono Compact CN — wider ink, Narrow cells, 350 / 525, line 0.90, fixed style matching | 1 |
| [38353094032](https://github.com/Defenceforce1/maple-font/releases/tag/personal-350-525-line090-stylefix-38353094032) | Maple Mono CN — Narrow and Standard, 350 / 525, line 0.90, fixed style matching | 2 |
| [38303668694](https://github.com/Defenceforce1/maple-font/releases/tag/personal-300-525-line090-stylefix-38303668694) | Maple Mono CN — Narrow, 300 / 525, line 0.90, fixed style matching | 1 |
| [38302775439](https://github.com/Defenceforce1/maple-font/releases/tag/personal-300-525-line090-38302775439) | Maple Mono CN — Narrow, 300 / 525, line 0.90 | 1 |
| [38301935820](https://github.com/Defenceforce1/maple-font/releases/tag/personal-300-525-38301935820) | Maple Mono CN — Narrow, 300 / 525, line 0.95 | 1 |
| [38300096108](https://github.com/Defenceforce1/maple-font/releases/tag/personal-300-500-38300096108) | Maple Mono CN — Chinese-only Narrow, 300 / 500 | 1 |
| [38297355391](https://github.com/Defenceforce1/maple-font/releases/tag/personal-300-600-38297355391) | Maple Mono CN — Narrow + Slim, 300 / 600 | 2 |
| [38295962189](https://github.com/Defenceforce1/maple-font/releases/tag/personal-300-38295962189) | Maple Mono Normal NL NR CN — Regular 300 | 4 |
<!-- /personal-releases -->

[Build workflow / 构建流程](.github/workflows/personal-300.yml) · [English](README.md) · [中文](README_CN.md)

## Updating the index / 更新索引

Run from the repository root after release. Review the diff before committing. The script checks filenames and upload status, not file contents. 发布后在仓库根目录执行，提交前核对差异。下载时仍需验证 SHA-256。

```sh
gh api --paginate --slurp repos/Defenceforce1/maple-font/releases | python3 .github/index_personal.py
```
