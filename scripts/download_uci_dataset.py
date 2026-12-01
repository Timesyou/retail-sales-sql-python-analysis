"""Download the original UCI Online Retail workbook (not redistributed here)."""

from __future__ import annotations

import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DESTINATION = ROOT / "data" / "raw"
URL = "https://archive.ics.uci.edu/static/public/352/online+retail.zip"


def main() -> None:
    DESTINATION.mkdir(parents=True, exist_ok=True)
    archive = DESTINATION / "online-retail.zip"
    target = DESTINATION / "Online Retail.xlsx"
    if target.exists():
        print(f"Dataset already present: {target}")
        return

    request = urllib.request.Request(
        URL, headers={"User-Agent": "ShelfSense/1.0 (UCI dataset download)"}
    )
    with urllib.request.urlopen(request, timeout=90) as response, archive.open("wb") as output:
        output.write(response.read())

    with zipfile.ZipFile(archive) as bundle:
        candidates = [name for name in bundle.namelist() if name.lower().endswith(".xlsx")]
        if not candidates:
            raise RuntimeError("UCI archive did not contain an .xlsx workbook")
        with bundle.open(candidates[0]) as source, target.open("wb") as output:
            output.write(source.read())
    archive.unlink(missing_ok=True)
    print(f"Downloaded UCI workbook to: {target}")
    print("Source: UCI Machine Learning Repository, DOI 10.24432/C5BW33, CC BY 4.0")


if __name__ == "__main__":
    main()
