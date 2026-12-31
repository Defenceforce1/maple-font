"""Preserve only the observed V7 omissions, using the corresponding static face."""
from copy import deepcopy

RESTORABLE = {0x019B, 0x01D6, 0x01D8, 0x01DA, 0x01DC, 0x02B0, 0x2630, 0x312E, 0x312F}


def restore_missing(old, new):
    before = old.getBestCmap()
    missing = before.keys() - new.getBestCmap().keys()
    if missing - RESTORABLE:
        raise ValueError(f"Unexpected coverage loss: {sorted(missing - RESTORABLE)}")
    assert old["head"].unitsPerEm == new["head"].unitsPerEm
    order = list(new.getGlyphOrder())
    for cp in sorted(missing):
        source = before[cp]
        glyph = deepcopy(old["glyf"][source])
        assert not glyph.isComposite(), "V7 reference must contain flattened outlines"
        glyph.removeHinting()
        target = f"v7uni{cp:04X}"
        assert target not in order
        new["glyf"][target] = glyph
        order.append(target)
        new["hmtx"][target] = old["hmtx"][source]
        for table in new["cmap"].tables:
            if table.isUnicode() and table.format in (4, 12):
                table.cmap[cp] = target
    new.setGlyphOrder(order)
    new["maxp"].numGlyphs = len(order)
    new["OS/2"].recalcUnicodeRanges(new)
    return [f"U+{cp:04X}" for cp in sorted(missing)]
