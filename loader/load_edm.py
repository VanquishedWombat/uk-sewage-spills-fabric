"""Extract the data from the storm overflow XLS files and load into the DB tables."""

import argparse
from openpyxl import load_workbook
from pathlib import Path

from column_map import COLUMN_MAP, IGNORED_HEADINGS

import pyodbc
CONNECTION = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    r"SERVER=localhost\SQLEXPRESS;"
    "DATABASE=uk_sewage_data;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)

SOURCE_COLUMNS = ["source_year", "source_file", "source_sheet", "source_row"]
INSERT_COLUMNS = SOURCE_COLUMNS + sorted(set(COLUMN_MAP.values()))
BATCH_SIZE = 500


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

def insert_rows(cursor, records):
    """Insert a list of records into the source table, one batch at a time."""
    columns = ", ".join(INSERT_COLUMNS)
    markers = ", ".join("?" for _ in INSERT_COLUMNS)
    sql = f"INSERT INTO dbo.overflow_return ({columns}) VALUES ({markers})"

    rows = [tuple(record.get(name) for name in INSERT_COLUMNS) for record in records]
    for start in range(0, len(rows), BATCH_SIZE):
        cursor.executemany(sql, rows[start:start + BATCH_SIZE])


def check_loaded(cursor, expected):
    """Raise an error if SQL Server's row count differs from what was read, for any sheet."""
    cursor.execute("""
        SELECT source_file, source_sheet, COUNT(*)
        FROM dbo.overflow_return
        GROUP BY source_file, source_sheet
    """)
    loaded = {(file, sheet): count for file, sheet, count in cursor.fetchall()}

    for key, count in expected.items():
        if loaded.get(key, 0) != count:
            raise ValueError(f"{key}: read {count} rows, SQL Server has {loaded.get(key, 0)}")

def main():
    parser = argparse.ArgumentParser(
        description="Load the storm overflow annual returns into SQL Server.")
    parser.add_argument("--folder", type=Path, default="data",
                        help="folder to search, including its subfolders")
    parser.add_argument("--skip", action="append", default=["summary data"], metavar="TEXT",
                        help="leave out files with TEXT in the name; can be repeated")
    parser.add_argument("--years", nargs="+", required=True, metavar="YEAR",
                        help="years to load, such as 2020 2021")
    args = parser.parse_args()

    if not args.folder.is_dir():
        parser.error(f"folder not found: {args.folder.resolve()}")

    conn = pyodbc.connect(CONNECTION)
    cursor = conn.cursor()
    cursor.fast_executemany = True

    file_count = 0
    expected = {}   # (file, sheet) -> number of rows read

    for path in find_workbooks(args.folder, args.skip):
        year = path.relative_to(args.folder).parts[0]
        if year not in args.years:
            continue
        file_count += 1

        wb = load_workbook(path, read_only=True, data_only=True)
        for ws in wb.worksheets:
            if ws.title == "All WaSC":
                continue

            heading_row = find_heading_row(ws)
            heading_values = next(ws.iter_rows(min_row=heading_row, max_row=heading_row, values_only=True))
            positions = map_columns(heading_values)

            missing = REQUIRED - positions.keys()
            if missing:
                raise ValueError(f"{path.name} | {ws.title} is missing {missing}")

            records = list(read_rows(ws, heading_row, positions))
            lost_rows = filled_rows(ws, heading_row) - {record["source_row"] for record in records}
            if lost_rows:
                raise ValueError(
                    f"{path.name} | {ws.title}: {len(lost_rows)} rows lost, "
                    f"Excel rows {sorted(lost_rows)[:10]}"
                )

            for record in records:
                record["source_year"] = int(year)
                record["source_file"] = path.name
                record["source_sheet"] = ws.title

            insert_rows(cursor, records)
            expected[(path.name, ws.title)] = len(records)
            print(year, ws.title, len(records))
        wb.close()

    check_loaded(cursor, expected)
    conn.commit()
    conn.close()

    print(f"\n{file_count} files, {len(expected)} sheets, {sum(expected.values())} rows loaded")

if __name__ == "__main__":
    main()