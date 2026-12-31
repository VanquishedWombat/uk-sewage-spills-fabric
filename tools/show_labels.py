"""Show each filled row's label and first value, for files with some text in the name.

    python tools/show_labels.py data "summary data"
"""

import sys
from pathlib import Path
from openpyxl import load_workbook

sys.stdout.reconfigure(errors="replace")

folder = Path(sys.argv[1])
wanted = sys.argv[2].lower()

for path in sorted(folder.rglob("*.xlsx")):
    if path.name.startswith("~$") or wanted not in path.name.lower():
        continue

    wb = load_workbook(path, read_only=True, data_only=True)
    for ws in wb.worksheets:
        print(f"\n{path.name} | {ws.title}")
        for number, row in enumerate(ws.iter_rows(values_only=True), start=1):
            cells = [" ".join(str(value).split()) for value in row if value is not None]
            if cells:
                first_value = cells[1][:30] if len(cells) > 1 else ""
                print(f"{number:>4} | {len(cells):>2} cells | {cells[0][:140]} | {first_value}")
    wb.close()