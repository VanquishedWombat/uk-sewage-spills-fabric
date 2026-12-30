#
# Extract the data from the XLS files and load into the DB tables.
#
from openpyxl import load_workbook
from pathlib import Path

DATA_DIR = Path(r"./data")   # path to files parent folder containing 2020, 2021, ...

file_cnt = 0
for path in sorted(DATA_DIR.rglob("*.xlsx")):

    # avoid blank file names
    if path.name.startswith("~$"):
        continue
    
    # skip summary data 
    if "summary data" in path.name.lower():
        print('Skipped >> ', path.parent.name, "|", path.name)
        continue

    print(path.parent.name, "|", path.name)

    # for the files we will process...
    year = path.relative_to(DATA_DIR).parts[0]
    file_cnt = file_cnt + 1

print('File count', file_cnt)