"""Check that Python can connect to the SewageSpills database."""

import pyodbc

CONNECTION = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    r"SERVER=localhost\SQLEXPRESS;"
    "DATABASE=uk_sewage_data;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)

conn = pyodbc.connect(CONNECTION)
cursor = conn.cursor()
cursor.execute("SELECT DB_NAME(), COUNT(*) FROM dbo.overflow_return")
database, rows = cursor.fetchone()
print(f"Connected to {database}: {rows} rows in overflow_return")
conn.close()