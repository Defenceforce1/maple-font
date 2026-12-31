"""Generate temporary aliases for the prior trials on the disposable runner."""
from pathlib import Path

from fontTools.ttLib import TTFont


def alias(path, dest, label):
    # All builds ship the same names. Only the reference in this CI session
    # gets an alias. Never include these temporary files in an artifact.
    with TTFont(path, recalcTimestamp=False) as font:
        name = font["name"]
        for index in (1, 3, 4, 6, 16):
            value = name.getDebugName(index).replace("V8", label)
            name.removeNames(nameID=index)
            name.setName(value, index, 3, 1, 0x409)
        out = dest / path.name.replace("V8", label)
        font.save(out)
    with TTFont(path) as old, TTFont(out) as new:
        for tag in ("glyf", "hmtx", "cmap", "hhea", "OS/2"):
            assert old.getTableData(tag) == new.getTableData(tag), tag


if __name__ == "__main__":
    for style in ("Regular", "Italic", "Bold", "BoldItalic"):
        for label in ("First", "Second"):
            path, = Path(label.lower()).glob(f"*-{style}.ttf")
            alias(path, Path.home() / "Library/Fonts", label)
