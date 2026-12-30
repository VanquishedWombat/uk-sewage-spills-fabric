"""Show which files, sheets and columns have a heading containing some text."""

import sys
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

folder = Path(sys.argv[1])
wanted = sys.argv[2].lower()

for path in sorted(folder.rglob("*.xlsx")):
    if path.name.startswith("~$"):
        continue
    wb = load_workbook(path, read_only=True, data_only=True)
    for ws in wb.worksheets:
        for number, row in enumerate(ws.iter_rows(max_row=10, values_only=True), start=1):
            for col, value in enumerate(row, start=1):
                text = " ".join(str(value or "").split())
                if wanted in text.lower():
                    print(f"{path.name} | {ws.title} | {get_column_letter(col)}{number} | {text}")
    wb.close()