
# NYC 311 Service Requests Database Project
**CIS 422 - Database Systems**

## Project Overview

This project analyzes NYC 311 service request data using PostgreSQL and DuckDB. The goal is to organize the data into a normalized relational database, perform analytical queries, compare database query performance, and create visualizations.

The current analysis uses a dataset containing 76,000 service requests from January 1–10, 2023.

## Technologies Used

- Python
- PostgreSQL
- DuckDB
- SQL
- Pandas
- Matplotlib
- Psycopg2

## Project Structure

```text
CIS 422 Project/
│
├── data/
│   ├── raw/
│   ├── processed/
│   │   └── nyc_311_2023_01_clean.csv
│   └── duckdb/
│       └── nyc311.duckdb
│
├── docs/
│   └── diagrams/
│       ├── cis422_postgresql_er_diagram.png
│       └── cis422_postgresql_er_diagram.mmd
│
├── scripts/
│   ├── download_data.py
│   ├── preprocess_data.py
│   ├── import_postgres.py
│   ├── import_duckdb.py
│   └── normalize_postgres.sql
│
├── sql/
│   └── analysis/
│       └── analytical_queries.sql
│
├── visualizations/
│   ├── charts/
│   │   ├── requests_by_borough.png
│   │   ├── requests_by_agency.png
│   │   ├── top_complaint_types.png
│   │   ├── daily_request_trends.png
│   │   └── top_zip_codes.png
│   └── create_charts.py
│
├── benchmark_comparison.py
├── duckdb_benchmark_results.csv
├── postgres_duckdb_comparison.csv
├── requirements.txt
└── README.md
```

## Database Design

The PostgreSQL database uses a normalized relational structure with four main tables:

| Table | Description |
|---|---|
| agencies | Stores agency identifiers and names |
| boroughs | Stores borough identifiers and names |
| complaint_types | Stores complaint type identifiers and descriptions |
| service_requests | Stores individual 311 service requests and references the dimension tables |

The original `complaints` table is retained as the raw source table.

Primary keys and foreign keys maintain relationships between the normalized tables.

The ER diagram is available in `docs/diagrams/`.

## Dataset Information

The current dataset contains:

- Total records: 76,000
- Unique service requests: 76,000
- Date range: January 1–10, 2023
- Number of agencies: 14
- Number of borough categories: 7
- Number of complaint types: 161

The data collection script is configured to download NYC 311 records for 2023 and 2024. However, the current PostgreSQL and DuckDB analysis uses the cleaned January 2023 sample containing 76,000 records from January 1–10, 2023.

Some records contain missing ZIP codes and geographic coordinates.

## Setup Instructions

### 1. Clone the repository

```bash
git clone git@github.com:hibachaudhry/CIS-422-Project.git
cd CIS-422-Project 
cd "CIS 422 Project"
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

Before proceeding, make sure PostgreSQL is installed and running. The cleaned dataset must also be available at `data/processed/nyc_311_2023_01_clean.csv`.

### 4. Create the PostgreSQL database

```bash
createdb cis422_project
```

### 5. Import the source data into PostgreSQL

```bash
python scripts/import_postgres.py
```

This imports the cleaned January 2023 dataset into the PostgreSQL `complaints` table.

### 6. Normalize the PostgreSQL database

```bash
psql cis422_project -v ON_ERROR_STOP=1 -f scripts/normalize_postgres.sql
```

This creates the normalized tables and transfers the service request records into them.

**Note:** These instructions are for a fresh database. Do not run the import or normalization scripts again if the tables already exist.

### 7. Import data into DuckDB

```bash
python scripts/import_duckdb.py
```

This imports the processed CSV data into `data/duckdb/nyc311.duckdb`.

## Analytical Queries

The SQL analysis file is located at:

`sql/analysis/analytical_queries.sql`

It contains five analytical queries:

1. Number of service requests by borough.
2. Number of service requests by agency.
3. Most common complaint types.
4. Daily service request trends.
5. Top 10 ZIP codes by service request volume.

Run the queries with:

```bash
psql cis422_project -v ON_ERROR_STOP=1 -f sql/analysis/analytical_queries.sql
```

## Performance Benchmarking

The project compares PostgreSQL and DuckDB using five analytical workloads:

- Requests by borough
- Requests by agency
- Requests by complaint type
- Daily request trends
- Top ZIP codes

The benchmark runs each query multiple times, excludes the first run as a warm-up, and calculates average and median execution times.

Run the benchmark:

```bash
python benchmark_comparison.py
```

Results are saved in:

- `postgres_duckdb_comparison.csv`
- `duckdb_benchmark_results.csv`

### Benchmark Results

Average execution times from the recorded PostgreSQL versus DuckDB comparison:

| Query | PostgreSQL (ms) | DuckDB (ms) |
|---|---:|---:|
| Requests by Borough | 8.230 | 0.584 |
| Requests by Agency | 7.588 | 0.771 |
| Requests by Complaint Type | 8.012 | 1.474 |
| Daily Request Trends | 6.363 | 1.598 |
| Top ZIP Codes | 7.330 | 7.282 |

DuckDB had lower average execution times in four of the five tested queries. The Top ZIP Codes query had nearly identical performance in both databases. These results describe this particular setup and dataset. PostgreSQL uses normalized tables and joins, while DuckDB uses a flat table, so the comparison is not a perfectly controlled test of database engines alone.

## Data Visualizations

The project generates five charts:

1. Requests by Borough
2. Requests by Agency
3. Top Complaint Types
4. Daily Request Trends
5. Top ZIP Codes

Charts are saved in `visualizations/charts/`.

The visualization script connects to PostgreSQL and generates the five charts using the analytical query results. Make sure PostgreSQL is running and the project database is available before generating the charts.

Generate the charts with:

```bash
python visualizations/create_charts.py
```

## Main Findings

- Brooklyn had the highest number of service requests among the borough categories.
- NYPD received the largest number of requests among the agencies.
- Illegal Parking was the most common complaint type.
- January 9, 2023 had the highest daily request volume in the analyzed period.
- ZIP code 10467 had the highest number of requests among the top 10 ZIP codes.
- DuckDB returned lower average query execution times in four of the five benchmark comparisons.

## Limitations

- The current analysis uses a 76,000-record sample covering January 1–10, 2023, rather than the entire NYC 311 dataset.
- Some records have missing geographic information.
- The benchmark compares different data layouts: normalized PostgreSQL tables and a flat DuckDB table.
- Query execution times can vary depending on hardware, caching, database configuration, and system activity.
