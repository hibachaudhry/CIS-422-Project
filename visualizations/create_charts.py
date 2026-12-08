
import os
import pandas as pd
import matplotlib.pyplot as plt
import psycopg2

# Connect to PostgreSQL
conn = psycopg2.connect(dbname="cis422_project")

# Create output directory
OUTPUT_DIR = "visualizations/charts"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# SQL queries
queries = {
    "borough": """
        SELECT b.borough_name, COUNT(*) AS total_requests
        FROM service_requests sr
        JOIN boroughs b ON sr.borough_id = b.borough_id
        GROUP BY b.borough_name
        ORDER BY total_requests DESC;
    """,

    "agency": """
        SELECT a.agency, a.agency_name, COUNT(*) AS total_requests
        FROM service_requests sr
        JOIN agencies a ON sr.agency = a.agency
        GROUP BY a.agency, a.agency_name
        ORDER BY total_requests DESC;
    """,

    "complaints": """
        SELECT ct.complaint_type, COUNT(*) AS total_requests
        FROM service_requests sr
        JOIN complaint_types ct
            ON sr.complaint_type_id = ct.complaint_type_id
        GROUP BY ct.complaint_type
        ORDER BY total_requests DESC
        LIMIT 10;
    """,

    "daily": """
        SELECT DATE(created_date) AS request_date,
               COUNT(*) AS total_requests
        FROM service_requests
        GROUP BY DATE(created_date)
        ORDER BY request_date;
    """,

    "zip": """
        SELECT REGEXP_REPLACE(incident_zip, '\\.0$', '') AS zip_code,
               COUNT(*) AS total_requests
        FROM service_requests
        WHERE incident_zip IS NOT NULL
        GROUP BY REGEXP_REPLACE(incident_zip, '\\.0$', '')
        ORDER BY total_requests DESC
        LIMIT 10;
    """
}

# Retrieve query results
data = {
    name: pd.read_sql_query(query, conn)
    for name, query in queries.items()
}

conn.close()

# 1. Requests by borough
df = data["borough"]
plt.figure(figsize=(10, 6))
plt.bar(df["borough_name"], df["total_requests"])
plt.title("NYC 311 Service Requests by Borough")
plt.xlabel("Borough")
plt.ylabel("Number of Requests")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/requests_by_borough.png", dpi=300)
plt.close()

# 2. Requests by agency
df = data["agency"]
plt.figure(figsize=(12, 7))
plt.barh(df["agency_name"], df["total_requests"])
plt.title("NYC 311 Service Requests by Agency")
plt.xlabel("Number of Requests")
plt.ylabel("Agency")
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/requests_by_agency.png", dpi=300)
plt.close()

# 3. Top 10 complaint types
df = data["complaints"]
plt.figure(figsize=(12, 7))
plt.barh(df["complaint_type"], df["total_requests"])
plt.title("Top 10 NYC 311 Complaint Types")
plt.xlabel("Number of Requests")
plt.ylabel("Complaint Type")
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/top_complaint_types.png", dpi=300)
plt.close()

# 4. Daily request trends
df = data["daily"]
plt.figure(figsize=(12, 6))
plt.plot(df["request_date"], df["total_requests"], marker="o")
plt.title("Daily NYC 311 Service Request Trends")
plt.xlabel("Date")
plt.ylabel("Number of Requests")
plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/daily_request_trends.png", dpi=300)
plt.close()

# 5. Top 10 ZIP codes
df = data["zip"]
plt.figure(figsize=(10, 6))
plt.bar(df["zip_code"], df["total_requests"])
plt.title("Top 10 ZIP Codes by Service Request Volume")
plt.xlabel("ZIP Code")
plt.ylabel("Number of Requests")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/top_zip_codes.png", dpi=300)
plt.close()

print("Successfully created 5 visualizations:")
for filename in os.listdir(OUTPUT_DIR):
    if filename.endswith(".png"):
        print(f"- {filename}")

