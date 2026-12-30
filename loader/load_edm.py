"""Extract the data from the storm overflow XLS files and load into the DB tables."""

import argparse
from openpyxl import load_workbook
from pathlib import Path

DATA_DIR = Path(r"./data")   # path to files parent folder containing 2020, 2021, ...

def find_workbooks(folder, skip):
    """Yield each workbook, leaving out Excel lock files and any skipped names."""
    for path in sorted(folder.rglob("*.xlsx")):
        name = path.name.lower()
        if name.startswith("~$") or any(text.lower() in name for text in skip):
            continue
        yield path

def clean(value):
    """Return a string of the value with non-string types as strings and multi-line values joined to a single value"""
    if value is None:
        return ""
    return " ".join(str(value).split())

def find_heading_row(ws):
    """Find the headings row by scanning the first 20 rows looking for a cell containing "water company". If not found raise and error. """
    for number, row in enumerate(ws.iter_rows(max_row=20, values_only=True), start=1):
        for value in row:
            # value is one cell
            cleanVal = clean(value)
            if "water company" in cleanVal.lower():
                return number

    raise ValueError(f"No heading row found in {ws.title} within first 20 rows.")



def main():
    parser = argparse.ArgumentParser(
        description="List the sheets in every .xlsx workbook under a folder.")
    parser.add_argument("--folder", type=Path, default="data", 
                        help="folder to search, including its subfolders")
    parser.add_argument("--skip", action="append", default=["summary data"], metavar="TEXT",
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

            if ws.title == "All WaSC":
                continue

            sheet_count += 1
            hidden = "" if ws.sheet_state == "visible" else f"  ({ws.sheet_state})"
            print(f"    {ws.title!r}{hidden}")

            heading_row = find_heading_row(ws)

            year = path.relative_to(args.folder).parts[0]

            print(f"  File: {path} year: {year} heading row {heading_row}")


        wb.close()

    print(f"\n{file_count} files, {sheet_count} sheets")

if __name__ == "__main__":
    main()