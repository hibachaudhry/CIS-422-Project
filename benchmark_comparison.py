import time
import statistics
import pandas as pd
import psycopg2
import duckdb

# Connect to PostgreSQL
pg = psycopg2.connect(
    dbname="cis422_project"
)
pg_cursor = pg.cursor()

# Connect to DuckDB
duck = duckdb.connect(
    "data/duckdb/nyc311.duckdb",
    read_only=True
)

# Equivalent analytical queries
postgres_queries = {
    "Requests by Borough": """
        SELECT b.borough_name, COUNT(*) AS total_requests
        FROM service_requests sr
        JOIN boroughs b
            ON sr.borough_id = b.borough_id
        GROUP BY b.borough_name
        ORDER BY total_requests DESC;
    """,

    "Requests by Agency": """
        SELECT a.agency_name, COUNT(*) AS total_requests
        FROM service_requests sr
        JOIN agencies a
            ON sr.agency = a.agency
        GROUP BY a.agency_name
        ORDER BY total_requests DESC;
    """,

    "Requests by Complaint Type": """
        SELECT ct.complaint_type,
               COUNT(sr.unique_key) AS total_requests
        FROM complaint_types ct
        LEFT JOIN service_requests sr
            ON ct.complaint_type_id = sr.complaint_type_id
        GROUP BY ct.complaint_type
        ORDER BY total_requests DESC
        LIMIT 15;
    """,

    "Daily Request Trends": """
        SELECT created_date::DATE AS request_date,
               COUNT(*) AS total_requests
        FROM service_requests
        WHERE created_date IS NOT NULL
        GROUP BY created_date::DATE
        ORDER BY request_date;
    """,

    "Top ZIP Codes": """
        SELECT TRIM(CAST(incident_zip AS VARCHAR)) AS zip_code,
               COUNT(*) AS total_requests
        FROM service_requests
        WHERE incident_zip IS NOT NULL
        GROUP BY TRIM(CAST(incident_zip AS VARCHAR))
        ORDER BY total_requests DESC
        LIMIT 15;
    """
}

duckdb_queries = {
    "Requests by Borough": """
        SELECT borough, COUNT(*) AS total_requests
        FROM nyc_311
        WHERE borough IS NOT NULL
        GROUP BY borough
        ORDER BY total_requests DESC;
    """,

    "Requests by Agency": """
        SELECT agency_name, COUNT(*) AS total_requests
        FROM nyc_311
        WHERE agency_name IS NOT NULL
        GROUP BY agency_name
        ORDER BY total_requests DESC;
    """,

    "Requests by Complaint Type": """
        SELECT complaint_type, COUNT(*) AS total_requests
        FROM nyc_311
        WHERE complaint_type IS NOT NULL
        GROUP BY complaint_type
        ORDER BY total_requests DESC
        LIMIT 15;
    """,

    "Daily Request Trends": """
        SELECT CAST(created_date AS DATE) AS request_date,
               COUNT(*) AS total_requests
        FROM nyc_311
        WHERE created_date IS NOT NULL
        GROUP BY CAST(created_date AS DATE)
        ORDER BY request_date;
    """,

    "Top ZIP Codes": """
        SELECT TRIM(CAST(incident_zip AS VARCHAR)) AS zip_code,
               COUNT(*) AS total_requests
        FROM nyc_311
        WHERE incident_zip IS NOT NULL
        GROUP BY TRIM(CAST(incident_zip AS VARCHAR))
        ORDER BY total_requests DESC
        LIMIT 15;
    """
}

results = []

# Warm-up and repeated measurements
REPEATS = 10

for name in postgres_queries:

    pg_times = []
    duck_times = []

    # PostgreSQL
    for i in range(REPEATS + 1):
        start = time.perf_counter()
        pg_cursor.execute(postgres_queries[name])
        pg_cursor.fetchall()
        elapsed = (time.perf_counter() - start) * 1000

        if i > 0:
            pg_times.append(elapsed)

    # DuckDB
    for i in range(REPEATS + 1):
        start = time.perf_counter()
        duck.execute(duckdb_queries[name]).fetchall()
        elapsed = (time.perf_counter() - start) * 1000

        if i > 0:
            duck_times.append(elapsed)

    pg_avg = statistics.mean(pg_times)
    duck_avg = statistics.mean(duck_times)

    results.append({
        "Query": name,
        "PostgreSQL Avg (ms)": round(pg_avg, 3),
        "DuckDB Avg (ms)": round(duck_avg, 3),
        "PostgreSQL Median (ms)": round(statistics.median(pg_times), 3),
        "DuckDB Median (ms)": round(statistics.median(duck_times), 3)
    })

    print(f"\n{name}")
    print(f"PostgreSQL: {pg_avg:.3f} ms")
    print(f"DuckDB: {duck_avg:.3f} ms")

# Save results
df = pd.DataFrame(results)

print("\n========== PERFORMANCE COMPARISON ==========")
print(df.to_string(index=False))

df.to_csv("postgres_duckdb_comparison.csv", index=False)

pg_cursor.close()
pg.close()
duck.close()

print("\nResults saved to postgres_duckdb_comparison.csv")
