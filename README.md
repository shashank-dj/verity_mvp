# Verity · Sustainability impact (MVP)

One page that answers one question for any facility: **is the carbon footprint of drone-based
inventory lower than counting with a forklift — and by how much?**

## Run it

```
pip install -r requirements.txt
streamlit run app.py
```
(or double-click `run_dashboard.bat` on Windows / `run_dashboard.command` on Mac). It opens at http://localhost:8501.

## What is on the page

- **Controls** (top): country, client, facility, **Results for** (last 24 hours, 7 days, **average week over the last 12 months** — the same basis as the Excel workbook — 4 weeks, 3 months, 12 months),
  **Trend by Day / Week / Month** (every trend chart), the **Count lighting CO₂e** switch (lighting sits in Labour · automation), and **Client values**
  to replace any default (including the country factors) for a site or industry.
- Every tab shows first **what the drones measured** (tag "Drone data"), then the **impact estimate**
  (tag "Estimate" = drone data × a published factor).
- **Tabs** (one click each, same page): Impact overview · Energy · Labour · Waste · Partial deliveries ·
  Manufacturing · Facility comparison · Method & assumptions.
- The overview gives the verdict (Yes/No, % lower), forklift reference vs drones per topic, monthly
  and cumulative CO₂e, and the warehouse status charts (coverage, issues by type).

## Data

| File | What | Used for |
|---|---|---|
| `data/verity_issues_export.csv` | Verity issues export, all facilities | locations, issue types, new issues, unreachable/out of time |
| `data/flight_logs.csv` | Carugate flight logs | flight hours, drones |
| `data/lock_unlock.csv` | Carugate lock/unlock log | dark hours (Labour · automation: lighting avoided) |

For facilities without flight logs, flight hours, drones and dark hours are **estimated** from
locations scanned using Carugate ratios; the page labels this. No client data is used.

**Production:** replace the CSV reads in `engine.load()` with queries to the client's AWS
(Athena/Redshift tables behind the Verity dashboards). The model and the page do not change.

## Model

Everything is computed **per day** from the drone reports and summed to the selected period.
Drone data replaces assumptions wherever it can (e.g. Partial deliveries uses the measured empty-location
issues as phantom stock). Grid and commuting factors are chosen by the facility's **country**
(Italy: ISPRA 2025 / ISTAT; Switzerland: Frischknecht 2025 grid mix; United States: EPA eGRID2023).
A missing country factor is never guessed: that topic is shown in drone units until a value is entered.

Every number = Verity drone data × a published benchmark (client values only override defaults),
compared with a manual forklift reference case. Formulas follow the final workbooks
(Energy, Labour, Waste v8 per issue type, Partial deliveries, Manufacturing). Each emission is
counted in one topic only. Lighting is shown in Labour · automation (drones work with the lights off); its CO₂e is a scenario, off by default, because nobody works on site at night.

**Impact overview** now opens with *In this warehouse*: Today (last 24 h) and This week (last 7 days) statements, e.g. "X kWh of lighting saved", manual hours freed, commuting trips avoided, pallets kept out of waste and second deliveries avoided. Below it: **Sustainability status** (overall verdict, topics with a lower footprint, change vs the previous period, coverage, data status, and a status table by topic) and **All topics together**, a stacked chart of CO₂e avoided by topic over time with the net total.
