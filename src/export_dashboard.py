"""
Create a Tableau-ready CSV from the cleaned SAPS data.

Put this file in <project>/src/ and run from the project root, AFTER clean.py:
    python src/export_dashboard.py

Reads:   data/processed/sapacr_clean.csv
Writes:  data/processed/dashboard_data.csv
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "processed" / "sapacr_clean.csv"
OUT = ROOT / "data" / "processed" / "dashboard_data.csv"

METROS = [
    "city of cape town", "city of johannesburg", "city of tshwane",
    "ekurhuleni", "ethekwini", "nelson mandela bay",
    "buffalo city", "mangaung",
]

# Left out of the dashboard:
#  - kidnapping: identical value every year from 2008 to 2012 (placeholder)
#  - sexual offence breakdowns: missing in several years (use sexual_offences)
#  - burglary_total, had_negative, year: helper columns not needed in Tableau
DROP = [
    "kidnapping", "attempted_sexoff", "rape", "sexual_assault",
    "contact_sexoff", "police_detected_sexoff",
    "burglary_total", "had_negative", "year",
]


def main() -> None:
    df = pd.read_csv(SRC)

    # Readable financial year, e.g. 2025 -> "2025/26"
    df["financial_year"] = df["year_start"].astype(int).map(
        lambda y: f"{y}/{str(y + 1)[-2:]}"
    )

    # Metro / non-metro label (rows with no district stay "Unknown")
    df["area_type"] = "Unknown"
    df.loc[df["dc_mn"].notna(), "area_type"] = "Non-metro"
    df.loc[df["dc_mn"].isin(METROS), "area_type"] = "Metro"

    # sexual_offences is only comparable from 2008 (definition change)
    df["sexual_offences"] = df["sexual_offences"].where(df["year_start"] >= 2008)

    # Flag stations with a sudden one-year fall of more than 30% (outside the
    # 2020 lockdown year). These may be new-station splits or data breaks.
    piv = df.pivot(index="year_start", columns="station", values="contact_crime")
    yoy = piv.pct_change().drop(index=2020)
    prev = piv.shift(1).drop(index=2020)
    flagged = ((yoy < -0.30) & (prev >= 300)).any()
    df["split_suspect"] = df["station"].isin(flagged[flagged].index)

    df = df.drop(columns=DROP)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"Saved {OUT.name}: {len(df):,} rows, {df.shape[1]} columns")
    print(f"Stations flagged as suspected splits: {int(flagged.sum())}")
    print(df["area_type"].value_counts().to_string())


if __name__ == "__main__":
    main()
