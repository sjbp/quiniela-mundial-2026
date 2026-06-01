"""Fetch raw datasets into data/raw/. Run once after cloning:  python data/fetch.py

Sources are NOT committed (see .gitignore) to respect their licenses and keep the repo lean.
Provenance and licenses: data/README.md.
"""
import urllib.request, pathlib

RAW = pathlib.Path(__file__).resolve().parent / "raw"
RAW.mkdir(parents=True, exist_ok=True)

SOURCES = {
    "international_results.csv":
        "https://raw.githubusercontent.com/martj42/international_results/master/results.csv",
    "worldcup_matches.csv":
        "https://raw.githubusercontent.com/jfjelstul/worldcup/master/data-csv/matches.csv",
}

if __name__ == "__main__":
    for name, url in SOURCES.items():
        dest = RAW / name
        print(f"fetching {name} ...", end=" ", flush=True)
        urllib.request.urlretrieve(url, dest)
        print(f"{dest.stat().st_size:,} bytes")
    print("done.")
