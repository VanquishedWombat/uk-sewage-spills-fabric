"""Check the loaded returns against the Environment Agency's published figures.

    python loader/reconcile.py

Changes nothing, so it is safe to run at any time. Every year found in
overflow_return is checked. Ends with exit code 1 if any check fails.
"""

import sys
from collections import defaultdict

import pyodbc

from load_edm import CONNECTION

# Which loaded rows count as overflows. Two kinds of row are left out:
# - notes typed below the data, which have no company name
# - Southern Water's 2020 emergency overflows, which the published figures exclude
IS_OVERFLOW = """
    company_name IS NOT NULL
    AND NOT (source_year = 2020
             AND company_name = 'Southern Water'
             AND COALESCE(activity_ref, '') = 'Emergency')
"""


def is_total(name):
    """Return True for a summary column such as "Totals / Average", which is not a company."""
    return "total" in name.lower() or "average" in name.lower()


def read_loaded(cursor):
    """Return {year: {company: (rows loaded, rows that are overflows)}}."""
    cursor.execute(f"""
        SELECT source_year, company_name, COUNT(*),
               SUM(CASE WHEN {IS_OVERFLOW} THEN 1 ELSE 0 END)
        FROM dbo.overflow_return
        GROUP BY source_year, company_name
    """)
    loaded = defaultdict(dict)
    for year, company, rows, overflows in cursor.fetchall():
        loaded[year][company] = (rows, overflows)
    return loaded


def read_published(cursor):
    """Return {year: {company or total column: published number of overflows}}."""
    cursor.execute("""
        SELECT source_year, company_name, published_value
        FROM dbo.control_total
        WHERE measure = 'overflows_listed'
    """)
    published = defaultdict(dict)
    for year, name, value in cursor.fetchall():
        published[year][name] = int(value)
    return published


def check_year(year, loaded, published):
    """Print one line for the year and return a list of the problems found."""
    companies = {name: value for name, value in published.items() if not is_total(name)}
    totals = {name: value for name, value in published.items() if is_total(name)}
    problems = []

    # Every company, whichever side it appears on. None is a row with no company name.
    for company in sorted((companies.keys() | loaded.keys()) - {None}):
        overflows = loaded.get(company, (0, 0))[1]
        if company not in companies:
            problems.append(f"{year} {company}: {overflows} loaded, but no published figure")
        elif overflows != companies[company]:
            problems.append(f"{year} {company}: {overflows} loaded, {companies[company]} published")

    rows = sum(count for count, _ in loaded.values())
    overflows = sum(count for _, count in loaded.values())
    for name, value in totals.items():
        if value != overflows:
            problems.append(f"{year} {name}: {overflows} loaded, {value} published")

    result = "DIFFERENT" if problems else "ok"
    print(f"{year} {rows:>9,} {rows - overflows:>9,} {overflows:>10,}"
          f" {sum(companies.values()):>10,}   {result}")
    return problems


def main():
    conn = pyodbc.connect(CONNECTION)
    cursor = conn.cursor()

    loaded = read_loaded(cursor)
    published = read_published(cursor)

    # The simulated correction changes real figures, so it should not be left in place
    cursor.execute("SELECT COUNT(*) FROM sys.tables WHERE name = 'overflow_return_correction'")
    correction_applied = cursor.fetchone()[0] > 0
    conn.close()

    problems = []
    if not loaded:
        problems.append("overflow_return is empty")
    if correction_applied:
        problems.append("The simulated correction is still applied. Run sql/04_undo_correction.sql")

    print("Year    Loaded  Left out  Overflows  Published")
    for year in sorted(loaded):
        problems += check_year(year, loaded[year], published[year])

    if problems:
        print(f"\nFAILED: {len(problems)} problems")
        for problem in problems:
            print(f"  {problem}")
        sys.exit(1)

    print("\nPASSED: every company and year matches the published figures")


if __name__ == "__main__":
    main()