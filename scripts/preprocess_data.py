
import pandas as pd
from pathlib import Path

INPUT_DIR = Path("data/raw/monthly")
OUTPUT_DIR = Path("data/processed")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

csv_files = sorted(INPUT_DIR.glob("nyc_311_*.csv"))

if not csv_files:
    print("No monthly CSV files found.")
    raise SystemExit

print(f"Found {len(csv_files)} monthly file(s).")

for input_file in csv_files:
    output_file = OUTPUT_DIR / f"{input_file.stem}_clean.csv"

    print(f"\nProcessing {input_file.name}...")

    df = pd.read_csv(input_file)

    print("Original shape:", df.shape)

    original_count = len(df)

    # Remove duplicate service requests
    df = df.drop_duplicates(subset=["unique_key"])

    duplicates_removed = original_count - len(df)

    # Clean text columns
    text_columns = [
        "agency",
        "agency_name",
        "complaint_type",
        "descriptor",
        "status",
        "borough"
    ]

    for col in text_columns:
        df[col] = df[col].fillna("Unknown").astype(str).str.strip()

    # Convert dates
    df["created_date"] = pd.to_datetime(
        df["created_date"], errors="coerce"
    )

    df["closed_date"] = pd.to_datetime(
        df["closed_date"], errors="coerce"
    )

    # Convert coordinates
    df["latitude"] = pd.to_numeric(
        df["latitude"], errors="coerce"
    )

    df["longitude"] = pd.to_numeric(
        df["longitude"], errors="coerce"
    )

    # Preserve ZIP codes
    df["incident_zip"] = df["incident_zip"].astype("string")

    # Save cleaned dataset
    df.to_csv(output_file, index=False)

    print("Final shape:", df.shape)
    print("Duplicate requests removed:", duplicates_removed)
    print("Missing values:")
    print(df.isnull().sum())
    print("Saved to:", output_file)

print("\nALL PREPROCESSING COMPLETE")
