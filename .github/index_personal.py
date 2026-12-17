"""Generate the personal font table from a complete JSON list of GitHub releases."""
import json
import re
import sys
from pathlib import Path

START = "<!-- personal-releases -->"
END = "<!-- /personal-releases -->"
ROOT = Path(__file__).resolve().parents[1]
URL = "https://github.com/Defenceforce1/maple-font/releases/tag/"


def render(releases):
    rows = []
    seen = set()
    for release in sorted(releases, key=lambda r: r["published_at"] or "", reverse=True):
        tag = release["tag_name"]
        if release["draft"] or not tag.startswith("personal-"):
            continue
        if not re.fullmatch(r"personal-[a-zA-Z0-9.-]+-\d+", tag) or tag in seen:
            raise ValueError(f"Unexpected or duplicate tag: {tag}")
        seen.add(tag)
        assets = {a["name"] for a in release["assets"] if a["state"] == "uploaded"}
        packages = {name[:-4] for name in assets if name.endswith(".zip")}
        checks = {name[:-7] for name in assets if name.endswith(".sha256")}
        if not packages or packages != checks:
            raise ValueError(f"Missing package or checksum: {tag}")
        name = " ".join((release["name"] or tag).split()).replace("|", r"\|")
        run = tag.rsplit("-", 1)[1]
        rows.append(f"| [{run}]({URL}{tag}) | {name} | {len(packages)} |")
    if not rows:
        raise ValueError("No published personal builds")
    return "\n".join(rows)


def main():
    page = ROOT / "PERSONAL-BUILDS.md"
    original = page.read_text(encoding="utf-8")
    before, rest = original.split(START)
    table, after = rest.split(END)
    header = table.splitlines()[:3]
    data = json.load(sys.stdin)
    if data and isinstance(data[0], list):
        data = [item for page_items in data for item in page_items]
    rows = render(data)
    if not set(re.findall(r"\]\((https://[^)]+)\)", table)).issubset(
        re.findall(r"\]\((https://[^)]+)\)", rows)
    ):
        raise ValueError("Incomplete input: refusing to drop existing links")
    updated = before + START + "\n".join(header) + "\n" + rows + "\n" + END + after
    if updated != original:
        page.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
