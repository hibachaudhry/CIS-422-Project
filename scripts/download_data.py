
import requests
import pandas as pd
import os
import calendar
import time
from datetime import datetime, timezone

BASE_URL = "https://" + "data.cityofnewyork.us/resource/erm2-nwe9.json"

START_YEAR = 2023
END_YEAR = 2024

PAGE_SIZE = 500
OUTPUT_DIR = "data/raw/monthly"

FIELDS = [
    "unique_key",
    "created_date",
    "closed_date",
    "agency",
    "agency_name",
    "complaint_type",
    "descriptor",
    "status",
    "borough",
    "incident_zip",
    "latitude",
    "longitude"
]

os.makedirs(OUTPUT_DIR, exist_ok=True)

session = requests.Session()

total_new_records = 0

def get_records(params):
    delays = [30, 60, 120, 240, 300, 300, 300, 300]

    for attempt, delay in enumerate(delays):
        try:
            response = session.get(
                BASE_URL,
                params=params,
                timeout=(20, 120)
            )

            if response.status_code in [429, 500, 502, 503, 504]:
                print(
                    f"Server returned {response.status_code}. "
                    f"Retrying in {delay} seconds..."
                )
                time.sleep(delay)
                continue

            response.raise_for_status()
            return response.json()

        except requests.exceptions.RequestException as error:
            print(f"Request error: {error}")

            if attempt == len(delays) - 1:
                raise

            print(f"Retrying in {delay} seconds...")
            time.sleep(delay)

    raise RuntimeError("Maximum retry attempts reached.")


print("NYC 311 DOWNLOAD")
print("Period: 2023-2024")

for year in range(START_YEAR, END_YEAR + 1):

    for month in range(1, 13):

        month_name = f"{year}_{month:02d}"

        output_file = os.path.join(
            OUTPUT_DIR,
            f"nyc_311_{month_name}.csv"
        )

        done_file = output_file + ".done"

        if os.path.exists(done_file):
            print(f"Skipping {month_name}: completed")
            continue

        start_date = f"{year}-{month:02d}-01"

        next_month = (
            f"{year + 1}-01-01"
            if month == 12
            else f"{year}-{month + 1:02d}-01"
        )

        # Resume from records already saved
        if os.path.exists(output_file):
            existing_count = len(
                pd.read_csv(
                    output_file,
                    usecols=["unique_key"]
                )
            )
        else:
            existing_count = 0

        offset = existing_count
        month_records = existing_count
        first_page = existing_count == 0

        print(f"\nProcessing {month_name}")
        print(f"Already saved: {existing_count:,}")

        while True:

            params = {
                "$select": ",".join(FIELDS),
                "$where": (
                    f"created_date >= '{start_date}T00:00:00' "
                    f"AND created_date < '{next_month}T00:00:00'"
                ),
                "$limit": PAGE_SIZE,
                "$offset": offset,
                "$order": "created_date ASC, unique_key ASC"
            }

            records = get_records(params)

            if not records:
                break

            df = pd.DataFrame(records)

            df.to_csv(
                output_file,
                mode="w" if first_page else "a",
                header=first_page,
                index=False
            )

            first_page = False

            count = len(records)
            offset += count
            month_records += count

            print(
                f"Saved {month_records:,} records "
                f"for {month_name}"
            )

            if count < PAGE_SIZE:
                break

            time.sleep(2)

        with open(done_file, "w") as marker:
            marker.write(
                f"Records: {month_records}\n"
                f"Completed UTC: "
                f"{datetime.now(timezone.utc).isoformat()}\n"
            )

        total_new_records += month_records - existing_count

        print(f"Completed {month_name}: {month_records:,}")

print("\nDOWNLOAD PROCESS FINISHED")
print(f"New records downloaded: {total_new_records:,}")
print(f"Files saved in: {OUTPUT_DIR}")
