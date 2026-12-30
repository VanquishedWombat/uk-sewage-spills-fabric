"""List the sheets in every .xlsx workbook under a folder.

    python explore_xlsx.py data                         list the sheet names
    python explore_xlsx.py data --skip "summary data"   leave out files with this in the name
    python explore_xlsx.py data --rows 8                also show the first 8 rows of each sheet
"""
import argparse
from pathlib import Path

from openpyxl import load_workbook


def find_workbooks(folder, skip):
    """Yield each workbook, leaving out Excel lock files and any skipped names."""
    for path in sorted(folder.rglob("*.xlsx")):
        name = path.name.lower()
        if name.startswith("~$") or any(text.lower() in name for text in skip):
            continue
        yield path


def main():
    parser = argparse.ArgumentParser(
        description="List the sheets in every .xlsx workbook under a folder.")
    parser.add_argument("folder", type=Path,
                        help="folder to search, including its subfolders")
    parser.add_argument("--rows", type=int, default=0,
                        help="number of rows to preview from each sheet")
    parser.add_argument("--skip", action="append", default=[], metavar="TEXT",
                        help="leave out files with TEXT in the name; can be repeated")
    args = parser.parse_args()

    if not args.folder.is_dir():
        parser.error(f"folder not found: {args.folder.resolve()}")

    file_count = sheet_count = 0
    for path in find_workbooks(args.folder, args.skip):
        file_count += 1
        print(f"\n{path.relative_to(args.folder)}")

        wb = load_workbook(path, read_only=True, data_only=True)
        for ws in wb.worksheets:
            sheet_count += 1
            hidden = "" if ws.sheet_state == "visible" else f"  ({ws.sheet_state})"
            print(f"    {ws.title!r}{hidden}")

            if args.rows:
                rows = ws.iter_rows(max_row=args.rows, values_only=True)
                for number, row in enumerate(rows, start=1):
                    # First 5 filled cells, on one line and cut short
                    cells = [" ".join(str(v).split())[:30] for v in row if v is not None]
                    print(f"        row {number}: {cells[:5]}")
        wb.close()

    print(f"\n{file_count} workbooks, {sheet_count} sheets")


if __name__ == "__main__":
    main()