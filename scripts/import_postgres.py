
import psycopg2
from pathlib import Path

CSV_FILE = Path("data/processed/nyc_311_2023_01_clean.csv")

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS complaints (
    unique_key BIGINT PRIMARY KEY,
    created_date TIMESTAMP,
    closed_date TIMESTAMP,
    agency VARCHAR(20),
    agency_name TEXT,
    complaint_type TEXT,
    descriptor TEXT,
    status VARCHAR(50),
    borough VARCHAR(50),
    incident_zip TEXT,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION
);
"""

COPY_SQL = """
COPY complaints (
    unique_key,
    created_date,
    closed_date,
    agency,
    agency_name,
    complaint_type,
    descriptor,
    status,
    borough,
    incident_zip,
    latitude,
    longitude
)
FROM STDIN WITH (FORMAT CSV, HEADER TRUE, NULL '');
"""

def main():
    if not CSV_FILE.exists():
        raise FileNotFoundError(f"CSV file not found: {CSV_FILE}")

    print("Connecting to PostgreSQL...")

    conn = psycopg2.connect(dbname="cis422_project")

    try:
        with conn.cursor() as cur:
            cur.execute(CREATE_TABLE_SQL)

            cur.execute("SELECT COUNT(*) FROM complaints;")
            existing_count = cur.fetchone()[0]

            if existing_count > 0:
                raise RuntimeError(
                    f"Table already contains {existing_count:,} records. "
                    "Import cancelled to prevent overwriting existing data."
                )

            print("Importing cleaned CSV...")

            with CSV_FILE.open("r", encoding="utf-8") as csv_file:
                cur.copy_expert(COPY_SQL, csv_file)

            cur.execute("SELECT COUNT(*) FROM complaints;")
            imported_count = cur.fetchone()[0]

        conn.commit()

        print("\nPOSTGRESQL IMPORT COMPLETE")
        print("Records imported:", imported_count)

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    main()
