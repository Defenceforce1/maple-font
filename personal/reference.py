"""Verify the exact V7 release before comparing fonts."""

import hashlib
import json
import shutil
import urllib.request
from pathlib import Path
from zipfile import ZipFile

PROFILE = json.loads(Path("personal/calibration.json").read_text())
WORK = Path("fonts/personal-work")


def fetch():
    ref = PROFILE["baseline"]
    WORK.mkdir(parents=True, exist_ok=True)
    archive = WORK / ref["archive"]
    base = f"https://github.com/{ref['repository']}/releases/download/{ref['tag']}"
    with urllib.request.urlopen(f"{base}/{archive.stem}.sha256", timeout=60) as response:
        expected = response.read().decode().strip().split()[0]
    if expected != ref["sha256"]:
        raise ValueError("V7 checksum does not match the pinned release")
    with urllib.request.urlopen(f"{base}/{archive.name}", timeout=120) as response, archive.open("wb") as stream:
        shutil.copyfileobj(response, stream)
    with archive.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError("V7 archive verification failed")
    with ZipFile(archive) as source:
        for style in PROFILE["registered_weights"]:
            member, = [name for name in source.namelist() if name.endswith(f"-{style}.ttf")]
            (WORK / f"v7-{style}.ttf").write_bytes(source.read(member))
            print("Verified", member)


if __name__ == "__main__":
    fetch()
