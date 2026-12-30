# Get a quick list of the files we need to process.
from pathlib import Path

DATA_DIR = Path(r"./data")   # path to files parent folder containing 2020, 2021, ...

for path in sorted(DATA_DIR.rglob("*.xlsx")):
    if path.name.startswith("~$"):
        continue
    print(path.parent.name, "|", path.name)
