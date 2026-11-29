# South African Crime Analysis (SAPS 2005-2026)

> Analysing a decade-plus of station-level crime records to find where, when and how crime in South Africa is changing. *(Update this line with your main finding once you have it.)*

## Problem

Crime statistics are released every year, but the raw station-level data is large and messy. This project cleans the SAPS records, answers specific questions with SQL and pandas, and presents the findings in an interactive dashboard that a municipality or analyst could use to see trends and hotspots.

## Data

- **Source:** South African Police Service Annual Crime Records, distributed by DataFirst (University of Cape Town)
- **Link:** https://www.datafirst.uct.ac.za/dataportal/index.php/catalog/1012
- **Period covered:** 2005/06 to 2025/26 (SAPS financial years, April to March)
- **Level:** police station (1,205 stations), aggregable to municipality, district, province and national
- **Size:** 24,316 rows x 42 columns (after cleaning, which adds 4 columns)
- **Known issues:**
  - Coordinates were stored as text with comma decimals and had to be converted to numbers.
  - 378 rows have no municipality or coordinates.
  - Several sexual offence columns have missing values, probably from years when those categories weren't recorded.
  - One missing value in `theft_from_vehicle`.
- **Citation:** South African Police Service. *South African Police Service Annual Crime Records 2005-2026* [dataset]. Pretoria: SAPS [producer]; Cape Town: DataFirst [distributor].

> The raw data is not included in this repository. Download it from the link above and place it in `data/raw/`.

## Approach

1. **Cleaning** (`notebooks/01_data_cleaning.ipynb`): fix data types, handle missing and implausible values, standardise station and municipality names.
2. **Analysis** (`notebooks/02_exploratory_analysis.ipynb`, `sql/queries.sql`): answer the questions below using SQL and pandas.
3. **Insights** (`notebooks/03_insights.ipynb`): summarise key findings with clear charts.
4. **Dashboard** (`dashboard/`): interactive view of trends by province, crime category and year.

## Questions explored

1. How has total reported crime changed by province from 2005 to 2026?
2. Which crime categories have risen or fallen the most?
3. Which police stations have the highest rates of contact crime?
4. Are there noticeable changes around specific years, such as 2020 and 2021?
5. How do metro and rural areas compare?
6. Which stations improved the most over the last five years?

*(Edit this list to match what you actually analyse.)*

## Key findings

1. **Metro stations record about 3 times the contact crime of non-metro stations.** In 2025/26, metro stations averaged about 1,060 contact crimes each versus about 376 for non-metro, a ratio of 2.8.
2. **The gap has narrowed.** The ratio fell from 3.1 in 2005/06 to 2.8 in 2025/26, because metro stations fell about 16% over that period against about 7% for non-metro.
3. **2020/21 shows a sharp drop in both groups** (about 16% in metros and 11% elsewhere), consistent with COVID-19 lockdown restrictions. Contact crime rebounded by about 24 to 29% by 2023/24, and has fallen again since.

![Metro vs non-metro contact crime per station](reports/metro_vs_nonmetro.png)

*Average contact crime (murder, attempted murder, sexual offences, assault and robbery) per station each year. Metro means one of the 8 metropolitan municipalities. The 378 rows with no district are left out.*

## Dashboard

![Dashboard overview](dashboard/screenshots/overview.png)

Live link: `<Power BI / Tableau Public / Streamlit URL>`

## Project structure

```
sa-crime-analysis/
├── README.md
├── requirements.txt
├── data/
│   ├── raw/            # original downloads (not committed)
│   └── processed/      # cleaned data
├── notebooks/
│   ├── 01_data_cleaning.ipynb
│   ├── 02_exploratory_analysis.ipynb
│   └── 03_insights.ipynb
├── sql/
│   └── queries.sql
├── src/
│   └── clean.py
├── dashboard/
│   └── screenshots/
└── reports/
    └── findings.md
```

## How to run

```bash
git clone <your-repo-url>
cd sa-crime-analysis
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
jupyter notebook
```

Then download the dataset into `data/raw/` and run the notebooks in order.

## Tools

Python (pandas, matplotlib, seaborn), SQL (SQLite), Jupyter, `<Power BI / Tableau / Streamlit>`, Git

## Limitations and next steps

- Reported crime is not the same as actual crime. Reporting rates vary by area and crime type.
- Station boundaries and definitions can change over time, which affects comparisons.
- Findings are per-station averages, not per-person rates, because the dataset has no population figures. Metro stations serve much larger populations, so the metro vs non-metro gap reflects workload per station, not individual risk.
- **Next step:** build a forecasting or classification model on this data (see the ML project in this portfolio).

## Author

**`<Your name>`** | Computer Science | [LinkedIn](`<your-linkedin-url>`) | `<your-email>`
