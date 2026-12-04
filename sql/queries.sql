-- SAPS crime analysis: starter queries (SQLite)
-- Database: data/processed/crime.db   Table: crime
-- Run them in VS Code with the SQLite extension, or with pandas.read_sql_query.
--
-- NOTES
--  * The data has no province column. Use dc_mn (district municipality)
--    or loc_mn (local municipality) for geography.
--  * The data has no population column, so these are counts, not rates.
--  * year_start 2025 = financial year April 2025 to March 2026.


-- 0. DATA QUALITY CHECKS ------------------------------------------------

-- Rows per year (looks for years with unusually few stations)
SELECT year_start, COUNT(*) AS stations
FROM crime
GROUP BY year_start
ORDER BY year_start;

-- Rows flagged for negative values, by year
SELECT year_start, COUNT(*) AS rows_with_negatives
FROM crime
WHERE had_negative = 1
GROUP BY year_start
ORDER BY year_start;

-- List of district municipalities (useful for Q5)
SELECT DISTINCT dc_mn FROM crime ORDER BY dc_mn;


-- Q1. How has contact crime changed by district, 2005/06 to 2025/26? -----
SELECT dc_mn, year_start, SUM(contact_crime) AS contact_crime
FROM crime
WHERE dc_mn IS NOT NULL
GROUP BY dc_mn, year_start
ORDER BY dc_mn, year_start;


-- Q2. Which crime categories rose or fell the most (first vs last year)? -
WITH yearly AS (
    SELECT year_start,
           SUM(murder)           AS murder,
           SUM(assault_gbh)      AS assault_gbh,
           SUM(burglary_res)     AS burglary_res,
           SUM(vehicle_theft)    AS vehicle_theft,
           SUM(aggr_robbery)     AS aggr_robbery,
           SUM(drug_crime)       AS drug_crime,
           SUM(dui)              AS dui
    FROM crime
    GROUP BY year_start
),
bounds AS (
    SELECT MIN(year_start) AS first_year, MAX(year_start) AS last_year FROM yearly
)
SELECT 'murder' AS category, f.murder AS first_year, l.murder AS last_year,
       ROUND(100.0 * (l.murder - f.murder) / f.murder, 1) AS pct_change
FROM yearly f, yearly l, bounds b
WHERE f.year_start = b.first_year AND l.year_start = b.last_year
UNION ALL
SELECT 'assault_gbh', f.assault_gbh, l.assault_gbh,
       ROUND(100.0 * (l.assault_gbh - f.assault_gbh) / f.assault_gbh, 1)
FROM yearly f, yearly l, bounds b
WHERE f.year_start = b.first_year AND l.year_start = b.last_year
UNION ALL
SELECT 'burglary_res', f.burglary_res, l.burglary_res,
       ROUND(100.0 * (l.burglary_res - f.burglary_res) / f.burglary_res, 1)
FROM yearly f, yearly l, bounds b
WHERE f.year_start = b.first_year AND l.year_start = b.last_year
UNION ALL
SELECT 'vehicle_theft', f.vehicle_theft, l.vehicle_theft,
       ROUND(100.0 * (l.vehicle_theft - f.vehicle_theft) / f.vehicle_theft, 1)
FROM yearly f, yearly l, bounds b
WHERE f.year_start = b.first_year AND l.year_start = b.last_year
UNION ALL
SELECT 'aggr_robbery', f.aggr_robbery, l.aggr_robbery,
       ROUND(100.0 * (l.aggr_robbery - f.aggr_robbery) / f.aggr_robbery, 1)
FROM yearly f, yearly l, bounds b
WHERE f.year_start = b.first_year AND l.year_start = b.last_year
UNION ALL
SELECT 'drug_crime', f.drug_crime, l.drug_crime,
       ROUND(100.0 * (l.drug_crime - f.drug_crime) / f.drug_crime, 1)
FROM yearly f, yearly l, bounds b
WHERE f.year_start = b.first_year AND l.year_start = b.last_year
UNION ALL
SELECT 'dui', f.dui, l.dui,
       ROUND(100.0 * (l.dui - f.dui) / f.dui, 1)
FROM yearly f, yearly l, bounds b
WHERE f.year_start = b.first_year AND l.year_start = b.last_year
ORDER BY pct_change;
-- Tip: drug_crime and dui depend on police activity, so changes there may
-- reflect enforcement, not more crime. Mention this in your findings.


-- Q3. Top 10 stations by contact crime in the latest year ---------------
SELECT station, loc_mn, dc_mn, contact_crime
FROM crime
WHERE year_start = (SELECT MAX(year_start) FROM crime)
  AND contact_crime IS NOT NULL
ORDER BY contact_crime DESC
LIMIT 10;


-- Q3b. Do the same stations stay at the top? ------------------------------
-- Top 10 stations by contact crime in the first and latest year, with each
-- station's rank in the other year (NULL = no data that year, e.g. renamed).
WITH ranked AS (
    SELECT station, dc_mn, year_start, contact_crime,
           RANK() OVER (PARTITION BY year_start ORDER BY contact_crime DESC) AS rnk
    FROM crime
    WHERE contact_crime IS NOT NULL
),
bounds AS (
    SELECT MIN(year_start) AS first_year, MAX(year_start) AS last_year FROM crime
)
SELECT CASE WHEN t.year_start = b.first_year THEN 'first year' ELSE 'latest year' END AS top10_in,
       t.rnk AS rank_in_that_year,
       t.station, t.dc_mn, t.contact_crime,
       o.rnk AS rank_in_other_year,
       o.contact_crime AS contact_crime_other_year
FROM ranked t
JOIN bounds b ON t.year_start IN (b.first_year, b.last_year)
LEFT JOIN ranked o
       ON o.station = t.station
      AND o.year_start = CASE WHEN t.year_start = b.first_year THEN b.last_year ELSE b.first_year END
WHERE t.rnk <= 10
ORDER BY t.year_start, t.rnk;


-- Q4. National contact crime by year, with year-on-year change ----------
WITH yearly AS (
    SELECT year_start, SUM(contact_crime) AS contact_crime
    FROM crime
    GROUP BY year_start
)
SELECT year_start,
       contact_crime,
       ROUND(100.0 * (contact_crime - LAG(contact_crime) OVER (ORDER BY year_start))
             / LAG(contact_crime) OVER (ORDER BY year_start), 1) AS yoy_pct_change
FROM yearly
ORDER BY year_start;
-- Look at the 2020 and 2021 rows for lockdown effects.


-- Q5. Metro vs non-metro contact crime per station ----------------------
-- Divide contact_crime by stations to get the per-station average.
SELECT CASE WHEN dc_mn IN (
            'city of cape town', 'city of johannesburg', 'city of tshwane',
            'ekurhuleni', 'ethekwini', 'nelson mandela bay',
            'buffalo city', 'mangaung')
            THEN 'Metro' ELSE 'Non-metro' END AS area_type,
       year_start,
       SUM(contact_crime) AS contact_crime,
       COUNT(DISTINCT station) AS stations
FROM crime
WHERE dc_mn IS NOT NULL
GROUP BY area_type, year_start
ORDER BY area_type, year_start;


-- Q6. Stations with the biggest fall in contact crime, 2019/20 to 2025/26 --
-- * 2019/20 is the base year so the 2020/21 lockdown dip doesn't distort it.
-- * Only stations with at least 300 contact crimes in 2019/20.
-- * Renamed stations (e.g. Grahamstown -> Makhanda in 2023/24) are matched to
--   their current name through the station_renames table built by clean.py.
-- * Stations with any one-year fall of more than 30% (from at least 300, and
--   not counting the 2020/21 lockdown year) are left out. A sudden step like
--   that usually means a split or boundary change, not less crime: e.g.
--   Randfontein lost part of its area to Mohlakeng in 2023/24, and Zebediela
--   collapsed across every category in 2021/22.
WITH keyed AS (
    SELECT c.*, COALESCE(r.new_name, c.station) AS station_key
    FROM crime c
    LEFT JOIN station_renames r ON r.old_name = c.station
),
steps AS (
    SELECT station_key, year_start, contact_crime,
           LAG(contact_crime) OVER (PARTITION BY station_key ORDER BY year_start) AS prev
    FROM keyed
),
flagged AS (
    SELECT DISTINCT station_key
    FROM steps
    WHERE year_start <> 2020
      AND prev >= 300
      AND contact_crime < 0.7 * prev
)
SELECT n.station_key AS station,
       COALESCE(n.dc_mn, o.dc_mn) AS dc_mn,
       o.contact_crime AS y2019,
       n.contact_crime AS y2025,
       n.contact_crime - o.contact_crime AS change,
       ROUND(100.0 * (n.contact_crime - o.contact_crime) / o.contact_crime, 1) AS pct_change
FROM keyed n
JOIN keyed o ON o.station_key = n.station_key
WHERE n.year_start = 2025 AND o.year_start = 2019
  AND o.contact_crime >= 300
  AND n.contact_crime IS NOT NULL
  AND n.station_key NOT IN (SELECT station_key FROM flagged)
ORDER BY change
LIMIT 10;