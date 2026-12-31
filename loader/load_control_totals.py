"""Load the published summary figures into dbo.control_total, to reconcile against later."""

import argparse
import re
from pathlib import Path

import pyodbc
from openpyxl import load_workbook

from load_edm import CONNECTION, clean

# The wording changes between years, so each measure is found with a pattern
MEASURES = {
    "overflows_listed":
        r"overflows listed"
        r"|total (no\.|number of) storm overflows listed in the annual return in \d{4}",
    "overflows_with_spill_data":
        r"overflows with numeric data"
        r"|total (no\.|number of) storm overflows with spill data( in \d{4})?",
    "spill_count":
        r"number of spill events in \d{4} return"
        r"|total (no\. )?number of (monitored )?spill events in \d{4}",
    "spill_hours":
        r"(total )?duration \(hrs\) of (monitored )?spill events in \d{4}( return)?",
}

# Published names that differ from the name used in the annual returns
COMPANY_NAMES = {
    "United Utilities Water": "United Utilities",
}


def company_name(heading):
    """Return the company's standard name, without initials such as (AWS) at the end."""
    name = re.sub(r"(\s*\([^)]*\))+$", "", clean(heading))
    return COMPANY_NAMES.get(name, name)


def find_measure(label):
    """Return the measure a row label stands for, or None if it isn't one we want."""
    for measure, pattern in MEASURES.items():
        if re.fullmatch(pattern, label.lower()):
            return measure
    return None


def read_totals(ws):
    """Return a dictionary of (company, measure) to (published value, Excel row number)."""
    totals = {}
    companies = {}   # column position -> company name, from the nearest heading row above

    for number, row in enumerate(ws.iter_rows(values_only=True), start=1):
        filled = [(col, value) for col, value in enumerate(row) if value is not None]
        if len(filled) < 2:
            continue

        (_, label), *cells = filled

        if clean(cells[0][1]).lower().startswith("anglian water"):
            companies = {col: company_name(value) for col, value in cells}
            continue

        measure = find_measure(clean(label))
        if measure is None:
            continue

        for col, value in cells:
            key = (companies[col], measure)
            if key in totals and totals[key][0] != value:
                raise ValueError(f"Row {number}: {key} is {value}, but was {totals[key][0]} earlier")
            totals.setdefault(key, (value, number))

    missing = MEASURES.keys() - {measure for _, measure in totals}
    if missing:
        raise ValueError(f"{ws.title}: no row found for {missing}")
    return totals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder", type=Path, default="data",
                        help="folder to search, including its subfolders")
    args = parser.parse_args()

    rows = []
    for path in sorted(args.folder.rglob("*summary data*.xlsx")):
        if path.name.startswith("~$"):
            continue
        year = int(path.relative_to(args.folder).parts[0])

        wb = load_workbook(path, read_only=True, data_only=True)
        totals = read_totals(wb.worksheets[0])
        wb.close()

        for (company, measure), (value, source_row) in totals.items():
            if clean(value) == "-":
                print(f"    No published figure: {year} {company}, {measure} (row {source_row})")
                continue
            rows.append((year, company, measure, float(value), path.name, source_row))
        print(year, len(totals), "figures")

    conn = pyodbc.connect(CONNECTION)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM dbo.control_total")
    cursor.executemany(
        "INSERT INTO dbo.control_total"
        " (source_year, company_name, measure, published_value, source_file, source_row)"
        " VALUES (?, ?, ?, ?, ?, ?)",
        rows,
    )
    conn.commit()
    conn.close()

    print(f"\n{len(rows)} control totals loaded")


if __name__ == "__main__":
    main()