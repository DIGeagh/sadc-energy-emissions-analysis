"""Download the raw Our World in Data (OWID) energy and CO2 datasets.

Source: https://github.com/owid/energy-data and https://github.com/owid/co2-data
Both are published under the CC BY 4.0 licence.
"""
from pathlib import Path
import urllib.request

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
SOURCES = {
    "owid-energy-data.csv": "https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv",
    "owid-co2-data.csv": "https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv",
}


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for name, url in SOURCES.items():
        dest = RAW / name
        print(f"Downloading {name} ...")
        urllib.request.urlretrieve(url, dest)
        print(f"  saved to {dest} ({dest.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
