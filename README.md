# South African Crime Analysis (SAPS 2005-2026)

> Analysing a decade-plus of station-level crime records to find where, when and how crime in South Africa is changing. 

## Problem

Crime statistics are released every year, but the raw station-level data is large and messy. This project cleans the SAPS records, answers specific questions with SQL and pandas, and presents the findings in an interactive dashboard that a municipality or analyst could use to see trends and hotspots.

## Data

- **Source:** South African Police Service Annual Crime Records, distributed by DataFirst (University of Cape Town)
- **Link:** https://www.datafirst.uct.ac.za/dataportal/index.php/catalog/1012
- **Period covered:** 2005/06 to 2025/26 (SAPS financial years, April to March)
- **Level:** police station (1,205 stations), aggregable to municipality, district and national
- **Size:** 24,316 rows x 42 columns (after cleaning, which adds 4 columns)
- **Known issues:**
  - Coordinates were stored as text with comma decimals and had to be converted to numbers.
  - 378 rows have no municipality or coordinates.
  - `sexual_offences` is incomplete before 2008/09 (the Sexual Offences Act came into force in December 2007, partway through 2007/08), and several related columns have missing values.
  - One missing value in `theft_from_vehicle`.
- **Citation:** South African Police Service. *South African Police Service Annual Crime Records 2005-2026* [dataset]. Pretoria: SAPS [producer]; Cape Town: DataFirst [distributor].

> The raw data is not included in this repository. Download it from the link above and place it in `data/raw/`.

## Approach

1. **Cleaning** (`notebooks/01_data_cleaning.ipynb`): fix data types, handle missing and implausible values, standardise station and municipality names.
2. **Analysis** (`notebooks/02_exploratory_analysis.ipynb`, `sql/queries.sql`): answer the questions below using SQL and pandas.
3. **Insights** (`notebooks/03_insights.ipynb`): summarise key findings with clear charts.
4. **Dashboard** ([Tableau Public](https://public.tableau.com/app/profile/botshelo.malatji/viz/SouthAfricanCrimeAnalysis200506to202526/SouthAfricanCrimeAnalysis200506to202526), `src/export_dashboard.py`): interactive view of trends by crime category, year, area type and station.

## Questions explored

1. How has contact crime changed by district from 2005/06 to 2025/26?
2. Which crime categories have risen or fallen the most?
3. Which police stations have the highest number of contact crimes?
4. Are there noticeable changes around specific years, such as 2020 and 2021?
5. How do metro and non-metro stations compare per station?
6. Which stations improved the most since 2019/20?


## Key findings

1. **Metro stations record about 3 times the contact crime of non-metro stations.** In 2025/26, metro stations averaged about 990 contact crimes each versus about 340 for non-metro, a ratio of 2.9.
2. **Contact crime per station has fallen, faster in metros.** Between 2005/06 and 2025/26 it fell about 20% at metro stations and about 15% at non-metro stations. The ratio slipped from 3.1 to 2.9, but this narrowing is recent: the gap actually widened to 3.4 in 2019/20 before closing.
3. **2020/21 shows a sharp drop in both groups** (about 17% in metros and 11% elsewhere), consistent with COVID-19 lockdown restrictions. Contact crime rebounded by about 26 to 30% by 2023/24, and has fallen again since (about 10% in metros and 6% elsewhere). The recent fall is concentrated in robbery, burglary, theft and murder; assault (GBH −3.4%, common assault −0.8%), sexual offences (−3.2%) and attempted murder (−0.1%) were roughly flat, and police-initiated categories (drug crime, DUI) rose.

![Metro vs non-metro contact crime per station](reports/metro_vs_nonmetro.png)

*Average contact crime (murder, attempted murder, assault and robbery) per station each year. Metro means one of the 8 metropolitan municipalities. The 378 rows with no district are left out.*

4. **Property crime has fallen sharply, while violent robbery and murder have risen.** Between 2005/06 and 2025/26, reported vehicle theft fell about 65% and residential burglary about 51%. Over the same period murder rose about 25%, carjacking about 37%, and residential robbery roughly doubled (+101%). All three violent categories peaked in 2023/24 and have fallen since.
5. **The hotspots have shifted.** Four stations are in the top 10 in both 2005/06 and 2025/26: JHB Central, Mitchells Plain, Tembisa and Umlazi. JHB Central was in the top 10 in all 21 years. Hillbrow (1st in 2005/06) now ranks 18th. Five of the 2025/26 top 10 are in Cape Town (Mfuleni, Nyanga, Delft, Mitchells Plain and Kraaifontein), against one in 2005/06. The busiest station now records 4,284 contact crimes, 44% fewer than the busiest in 2005/06 (7,638).
6. **The largest falls since 2019/20 are at big Johannesburg stations.** After excluding about 10% of stations that show a sudden one-year drop of over 30% (possible new-station splits or data breaks), the biggest falls in contact crime between 2019/20 and 2025/26 were at JHB Central (4,694 to 3,103, -34%), Hillbrow (4,030 to 2,586, -36%) and Honeydew (3,031 to 1,754, -42%). Five of the ten largest falls are in the City of Johannesburg, and nine of the ten are at metro stations. These are recorded crimes, and the data cannot show why they fell.

![Category trends](reports/category_trends.png)

*National totals for each category, indexed so that 2005/06 = 100. A value of 200 means twice the 2005/06 level.*

![Top 10 stations](reports/top10_stations.png)

*Contact crime (murder, attempted murder, assault and robbery) at the 10 busiest stations in 2025/26. Query Q3b in `sql/queries.sql` compares this list with 2005/06.*

## Dashboard

![Dashboard overview](dashboard/screenshots/overview.png)

**[View the interactive dashboard on Tableau Public](https://public.tableau.com/app/profile/botshelo.malatji/viz/SouthAfricanCrimeAnalysis200506to202526/SouthAfricanCrimeAnalysis200506to202526)**

Pick a crime category to see total cases per year, metro vs non-metro averages per station, the top 10 stations for a chosen year, and a map of where cases were recorded. Figures are counts, not rates, because the source has no population data. The Top 10 view hides stations flagged as possible new-station splits (see Limitations).

## Project structure

```
SA-Crime-Analysis/
├── README.md
├── requirements.txt
├── data/
│   ├── raw/            # original downloads (not committed)
│   └── processed/      # generated by the src/ scripts (not committed)
├── notebooks/
│   ├── 01_data_cleaning.ipynb
│   ├── 02_exploratory_analysis.ipynb
│   └── 03_insights.ipynb
├── sql/
│   └── queries.sql
├── src/
│   ├── clean.py
│   └── export_dashboard.py
├── dashboard/          # Tableau screenshot (workbook is on Tableau Public)
│   └── screenshots/
│       └── overview.png
└── reports/            # charts used in this README
    ├── category_trends.png
    ├── metro_vs_nonmetro.png
    └── top10_stations.png
```

## How to run

```bash
git clone https://github.com/Botshel05/SA-Crime-Analysis
cd SA-Crime-Analysis
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
# download the dataset into data/raw/ before the next two steps
python src/clean.py              # writes data/processed/crime.db and sapacr_clean.csv
python src/export_dashboard.py   # writes data/processed/dashboard_data.csv
jupyter notebook
```

Then run the notebooks in order.

## Tools

Python (pandas, matplotlib), SQL (SQLite), Jupyter, Tableau Public, Git.

## Limitations and next steps

- Reported crime is not the same as actual crime. Reporting rates vary by area and crime type.
- Station boundaries and definitions can change over time, which affects comparisons.
- Some crime categories can't be compared across the full period:
  - `sexual_offences` is only comparable from 2008/09, because records before then are incomplete. Contact crime therefore excludes it.
  - `kidnapping` has an unchanged value from 2008 to 2012, so it's excluded.
  - Trends in `commercial_crime`, `drug_crime` and `dui` may reflect changes in recording or policing rather than real changes in crime.
- Reported crime fell in 20 of 26 main categories between 2023/24 and 2025/26, but not evenly: assault, sexual offences and attempted murder were roughly flat (each within 4%), and categories driven by police activity (drug crime, DUI) rose. This suggests the fall is not simply a recording gap, but the data cannot show whether it reflects less crime or changes in reporting. The latest year may also be revised.
- Changes in station rankings may partly reflect new stations opening, boundary changes and population growth, not only crime moving. The dataset cannot separate these. Some stations show sudden one-year steps rather than gradual change (Booysens -46% in 2012/13; Pretoria Central -28% in 2008/09 and -32% in 2024/25). No new station appears in the same metro in those years, so the drops are not explained by a station opening, and a boundary or recording change cannot be ruled out. Hillbrow's decline and Mfuleni's rise build up over many years instead: Hillbrow fell every year from 2009/10 to 2012/13 (by 6 to 20% a year), and Mfuleni never rose by more than 19% in a year from 2010/11 on.
- Many stations were renamed: about 27 in 2023/24 (e.g. Grahamstown to Makhanda, Uitenhage to Kariega) and 4 in 2025/26 (e.g. East London to KuGompo). Renamed rows often have no district or coordinates, so `src/clean.py` keeps a mapping of 28 old names to new names (saved as the `station_renames` table) and query Q6 uses it. Three stations (KwaMashu, Hopeville, Storms Water) disappear after 2022/23 with no matching new station and are not mapped. None of the renamed stations ranks in the top 20 in 2005/06 or 2025/26.
- Station-level "most improved" lists (Q6) are especially affected by splits. Randfontein's 58% fall since 2019/20 comes almost entirely from Mohlakeng station opening in 2023/24 and taking over part of its area: together the two are only about 1% lower than in 2019/20. Zebediela's 96% fall happens in one year (2021/22) across every category, which points to a boundary or recording change rather than less crime.
- About 10% of stations had a one-year fall of over 30% (outside 2020) and were excluded from the improvement ranking. The check is rough, because a split that removes less than 30% would pass it.
- Findings are per-station averages, not per-person rates, because the dataset has no population figures. Metro stations serve much larger populations, so the metro vs non-metro gap reflects workload per station, not individual risk.
- **Next step:** build a forecasting or classification model on this data (see the ML project in this portfolio).

## Author

**Botshelo Malatji** | Computer Science | [LinkedIn](https://www.linkedin.com/in/botshelo-malatji-9b62912b0)
