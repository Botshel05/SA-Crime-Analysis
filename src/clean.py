"""
Clean the SAPS Annual Crime Records and load them into SQLite.

Put this file in <project>/src/ and run from the project root:
    python src/clean.py

Reads:   data/raw/sapacr-2005-2026-v1.5.csv
Writes:  data/processed/sapacr_clean.csv
         data/processed/crime.db   (table: crime)
"""
from pathlib import Path
import sqlite3

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "sapacr-2005-2026-v1.5.csv"
OUT_CSV = ROOT / "data" / "processed" / "sapacr_clean.csv"
OUT_DB = ROOT / "data" / "processed" / "crime.db"

ID_COLS = ["year", "station", "loc_mn", "dc_mn", "longitude", "latitude"]

# Official SAPS "contact crime" grouping. VERIFY against the dataset codebook:
# only top-level categories are used so sub-categories are not double counted
# (e.g. carjacking is assumed to sit inside aggr_robbery).
#
# sexual_offences is deliberately left out. Records before 2008 are incomplete
# (the Sexual Offences Act of late 2007 widened what was counted), so including
# it understates early contact crime and creates a false jump around 2008.
CONTACT_CRIME = [
    "murder",
    "attempted_murder",
    "assault_gbh",
    "common_assault",
    "aggr_robbery",
    "common_robbery",
]


# Stations that were renamed, mapped old name -> current name, with the first
# financial year (start) under the new name. Matched by comparing each
# station's crime counts in its last year under the old name with the first
# year under the new name: every pair has near-identical totals.
# Dingleton -> Siyathemba is a likely match, not a confirmed one (Dingleton's
# residents were relocated to Siyathemba near Kathu).
# Not mapped, because no new station matches their counts: kwamashu,
# hopeville and storms water (last year 2022/23).
STATION_RENAMES = {
    # renamed from 2023/24
    "berlin": ("ntabozuko", 2023),
    "bityi": ("bhityi", 2023),
    "cradock": ("nxuba", 2023),
    "dingleton": ("siyathemba", 2023),
    "elliot": ("khowa", 2023),
    "fort beaufort": ("kwamaqoma", 2023),
    "grahamstown": ("makhanda", 2023),
    "jamestown": ("james calata", 2023),
    "katkop": ("ngqayi", 2023),
    "king william's town": ("qonce", 2023),
    "kirkwood": ("nqweba", 2023),
    "komga": ("qumrha", 2023),
    "lady frere": ("cacadu", 2023),
    "maclear": ("nqanqarhu", 2023),
    "maluti": ("maloti", 2023),
    "middelburg mpumalanga": ("middelburg mpumalang", 2023),
    "mooiplaas": ("khwenxurha", 2023),
    "mount ayliff": ("maxesibeni", 2023),
    "mount fletcher": ("tlokoeng", 2023),
    "mount frere": ("kwabhaca", 2023),
    "protea glen": ("protea", 2023),
    "queenstown": ("komani", 2023),
    "somerset east": ("kwanojoli", 2023),
    "uitenhage": ("kariega", 2023),
    # renamed from 2025/26
    "aberdeen": ("xamdeboo", 2025),
    "barkly east": ("ekhephinit", 2025),
    "east london": ("kugompo", 2025),
    "graaff-reinet": ("robert sobukwe", 2025),
}


def clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # 1. Text columns: trim whitespace
    for col in ["year", "station", "loc_mn", "dc_mn"]:
        df[col] = df[col].astype("string").str.strip()

    # 2. Financial year -> numeric start year (e.g. "2005/2006" -> 2005)
    df["year_start"] = pd.to_numeric(
        df["year"].str.extract(r"(\d{4})")[0], errors="coerce"
    ).astype("Int64")

   # 3. Coordinates stored as text with comma decimals -> numbers
    for col in ["longitude", "latitude"]:
        df[col] = pd.to_numeric(
            df[col].astype("string").str.replace(",", ".", regex=False),
            errors="coerce",
        )

    crime_cols = [c for c in df.columns if c not in ID_COLS + ["year_start"]]

    # 4. Negative counts are not plausible -> set to missing and flag the row
    negative = df[crime_cols] < 0
    n_neg = int(negative.sum().sum())
    df["had_negative"] = negative.any(axis=1)
    df[crime_cols] = df[crime_cols].mask(negative)

    # 5. Duplicates
    n_exact = int(df.duplicated().sum())
    df = df.drop_duplicates()
    n_key = int(df.duplicated(subset=["year", "station"]).sum())

    # 6. Helper columns (skipna=False so a missing part gives a missing total)
    df["contact_crime"] = df[CONTACT_CRIME].sum(axis=1, skipna=False)
    df["burglary_total"] = df["burglary_res"] + df["burglary_nonres"]

    # --- Report ---
    print(f"Rows: {len(df):,}   Columns: {df.shape[1]}")
    print(f"Years: {df['year_start'].min()} to {df['year_start'].max()}")
    print(f"Stations: {df['station'].nunique():,}")
    print(f"Negative values set to missing: {n_neg}")
    print(f"Exact duplicate rows dropped: {n_exact}")
    print(f"Duplicate year+station pairs remaining: {n_key}")
    print(f"Rows without coordinates: {int(df['latitude'].isna().sum()):,}")
    print(f"Rows without municipality: {int(df['loc_mn'].isna().sum()):,}")
    missing = df[crime_cols].isna().sum()
    print("Crime columns with missing values:")
    print(missing[missing > 0].to_string())
    return df


def main() -> None:
    df = pd.read_csv(RAW)
    df = clean(df)

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_CSV, index=False)

    with sqlite3.connect(OUT_DB) as con:
        df.to_sql("crime", con, if_exists="replace", index=False)
        con.execute("CREATE INDEX IF NOT EXISTS idx_year ON crime(year_start)")
        con.execute("CREATE INDEX IF NOT EXISTS idx_station ON crime(station)")
        renames = pd.DataFrame(
            [(old, new, year) for old, (new, year) in STATION_RENAMES.items()],
            columns=["old_name", "new_name", "renamed_in"],
        )
        renames.to_sql("station_renames", con, if_exists="replace", index=False)
    print(f"\nSaved {OUT_CSV.name} and {OUT_DB.name} in {OUT_CSV.parent}")
    print(f"Station renames table: {len(renames)} rows")


if __name__ == "__main__":
    main()