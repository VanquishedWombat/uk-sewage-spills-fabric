"""Extract the data from the storm overflow XLS files and load into the DB tables."""

import argparse
from openpyxl import load_workbook
from pathlib import Path
from column_map import COLUMN_MAP, IGNORED_HEADINGS

REQUIRED = {
    "company_name", "site_name_ea", "permit_ref_ea", "activity_ref",
    "shellfish_water", "bathing_water", "spill_duration", "spill_count",
    "edm_operational_pct",
}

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
    """Find the headings row by scanning the first 20 rows looking for a cell containing "water company name". If not found raise an error. """
    for number, row in enumerate(ws.iter_rows(max_row=20, values_only=True), start=1):
        for value in row:
            # value is one cell
            clean_val = clean(value)
            if "water company name" in clean_val.lower():
                return number

    raise ValueError(f"No heading row found in {ws.title} within first 20 rows.")

def map_columns(heading_values):
    """Return a dictionary of standard column name to position in the row."""
    positions = {}

    for col, value in enumerate(heading_values):
        heading = clean(value).lower()

        if heading == "" or heading in IGNORED_HEADINGS:
            continue

        if heading not in COLUMN_MAP:
            raise ValueError(f"Unknown heading: {heading!r}")

        name = COLUMN_MAP[heading]

        if name in positions:
            raise ValueError(f"Two headings both map to {name}")

        positions[name] = col

    return positions

def read_rows(ws, heading_row, positions):
    """Yield each data row as a dictionary of standard column name to text."""
    first = heading_row + 1

    for number, row in enumerate(ws.iter_rows(min_row=first, values_only=True), start=first):
        record = {}

        for name, col in positions.items():
            value = row[col] if col < len(row) else None
            record[name] = None if value is None else str(value)

        if all(value is None for value in record.values()):
            continue

        record["source_row"] = number
        yield record

def filled_rows(ws, heading_row):
    """Return the Excel row numbers below the headings that hold any value at all."""
    first = heading_row + 1
    rows = enumerate(ws.iter_rows(min_row=first, values_only=True), start=first)
    return {number for number, row in rows if any(value is not None for value in row)}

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

    file_count = sheet_count = row_count = 0

    for path in find_workbooks(args.folder, args.skip):
        file_count += 1
        year = path.relative_to(args.folder).parts[0]

        # print(f"\n{path.relative_to(args.folder)}")

        wb = load_workbook(path, read_only=True, data_only=True)
        for ws in wb.worksheets:

            if ws.title == "All WaSC":
                continue

            sheet_count += 1
            hidden = "" if ws.sheet_state == "visible" else f"  ({ws.sheet_state})"
            # print(f"    {ws.title!r}{hidden}")

            heading_row = find_heading_row(ws)
            
            heading_values = next(ws.iter_rows(min_row=heading_row, max_row=heading_row, values_only=True))

            for heading in heading_values:
                clean_val = clean(heading).lower()
                if clean_val == "":
                    continue
                # headings.setdefault(clean_val, set()).add(year)

                positions = map_columns(heading_values)

            missing = REQUIRED - positions.keys()
            if missing:
                raise ValueError(f"{path.name} | {ws.title} is missing {missing}")

            sheet_rows = 0
            for record in read_rows(ws, heading_row, positions):
                sheet_rows += 1

            kept_rows = set()
            for record in read_rows(ws, heading_row, positions):
                kept_rows.add(record["source_row"])

            lost_rows = filled_rows(ws, heading_row) - kept_rows
            if lost_rows:
                raise ValueError(
                    f"{path.name} | {ws.title}: {len(lost_rows)} rows lost, "
                    f"Excel rows {sorted(lost_rows)[:10]}"
                )

            row_count += len(kept_rows)
            print(year, ws.title, len(kept_rows))

        wb.close()

    print(f"\n{file_count} files, {sheet_count} sheets, {row_count} rows")
    # for heading, years in sorted(headings.items()):
    #     print(sorted(years), heading)

if __name__ == "__main__":
    main()