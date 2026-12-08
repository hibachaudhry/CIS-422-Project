import duckdb
import os

csv_file = "data/processed/nyc_311_2023_01_clean.csv"
db_file = "data/duckdb/nyc311.duckdb"

os.makedirs("data/duckdb", exist_ok=True)

print("Connecting to DuckDB...")

con = duckdb.connect(db_file)

print("Importing CSV...")

con.execute(f"""
    CREATE OR REPLACE TABLE nyc_311 AS
    SELECT *
    FROM read_csv_auto('{csv_file}')
""")

count = con.execute(
    "SELECT COUNT(*) FROM nyc_311"
).fetchone()[0]

print("\nDUCKDB IMPORT COMPLETE")
print("Records imported:", count)

print("\nSample records:")
print(con.execute(
    "SELECT * FROM nyc_311 LIMIT 5"
).fetchdf())

con.close()
