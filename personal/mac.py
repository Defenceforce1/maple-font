"""Measure reference faces installed on the macOS runner. Save numbers only."""
import json
import platform
from pathlib import Path
from fontTools.ttLib import TTCollection
from personal.measure import LATIN, HAN, measure
from personal.reference import PROFILE


def read_faces():
    rows = {}
    for family, group, sample in [("Menlo", "latin", LATIN), ("Hiragino Sans GB", "cjk", HAN)]:
        for path in Path("/System/Library/Fonts").rglob(f"{family}*.ttc"):
            with TTCollection(path, lazy=True) as collection:
                for face in collection.fonts:
                    names = face["name"]
                    if names.getBestFamilyName() != family:
                        continue
                    label = family + " " + names.getBestSubFamilyName()
                    if label not in PROFILE["references"][group]:
                        continue
                    rows[label] = dict(metrics=measure(face, sample), version=names.getDebugName(5),
                                       postscript=names.getDebugName(6))
    return rows


if __name__ == "__main__":
    faces = read_faces()
    expected = PROFILE["references"]["latin"] + PROFILE["references"]["cjk"]
    result = dict(macos=platform.mac_ver()[0], measured=faces, skipped=sorted(set(expected)-faces.keys()))
    output = json.dumps(result, indent=2)
    print(output)
    Path("mac-reference.json").write_text(output+"\n")
