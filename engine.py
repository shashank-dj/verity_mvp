"""Model behind the single-page MVP: drone inventory vs the forklift reference case.

Built to run on the data Verity's drones generate every day:
  * the issues export (every report: locations, issue types, new issues, unreachable, out of time)
  * flight logs and lock/unlock logs (flight hours, drones, dark hours)
Everything is computed per DAY and then summed to the last 24 hours, weeks or months.

Drone data is used wherever it can replace an assumption. Remaining factors are
published values, chosen per COUNTRY of the facility (grid, commuting). A client value
only overrides a default. In production the same tables come from the client's AWS.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).parent / "data"
TYPES = {"n_expected_barcode_found_empty": "empty", "n_expected_empty_found_barcode": "ne_bc",
         "n_expected_barcode_found_diff_barcode": "mismatch", "n_expected_empty_found_non_empty_no_barcode": "ne_nobc"}
TYPE_LABEL = {"empty": "Empty location", "ne_bc": "Non-empty (barcode)", "mismatch": "Barcode mismatch", "ne_nobc": "Non-empty (no barcode)"}
FLIGHT_SITE = {"INGK-IT-Carugate": "INGK-IT-CAR"}   # sites whose flight + lock logs are loaded in this demo
TOPICS = ["Energy", "Labour", "Waste", "Partial deliveries", "Manufacturing"]
COUNTRY_CODE = {"IT": "Italy", "CH": "Switzerland", "US": "United States", "DE": "Germany", "FR": "France", "NL": "Netherlands",
                "ES": "Spain", "UK": "United Kingdom", "GB": "United Kingdom", "BE": "Belgium", "SE": "Sweden", "PL": "Poland", "AT": "Austria"}

# ------------------------------------------------------------------ country factors (published values only)
# None = no published value loaded yet: the result is shown without CO₂e until a value is entered.
COUNTRY = {
    "Italy": dict(grid=(0.2347, "ISPRA (2025), Table 1.3, 2023 data"),
                  commute_km=(46, "ISTAT (2024) PSCL; SD Worx (2026)"), car_share=(0.75, "SD Worx (2026)"),
                  car_g=(0.18704, "ISPRA average car, as used in ISTAT PSCL (2024)")),
    "Switzerland": dict(grid=(0.120, "Frischknecht (2025), treeze for Stadt Zürich: Swiss consumption mix 70–164 g/kWh by month, ≈120 g average (2018–2022)"),
                        commute_km=(None, "No published value loaded"), car_share=(None, "No published value loaded"),
                        car_g=(None, "No published value loaded")),
    "United States": dict(grid=(0.3516, "US EPA eGRID2023: 775.2 lb CO₂e/MWh, U.S. total output rate"),
                          commute_km=(None, "No published value loaded"), car_share=(None, "No published value loaded"),
                          car_g=(None, "No published value loaded")),
}
COUNTRY_KEYS = ["grid", "commute_km", "car_share", "car_g"]


@dataclass
class A:
    label: str
    value: float | None
    unit: str
    source: str
    status: str
    topic: str
    pct: bool = False


DEFAULTS: dict[str, A] = {
    # country-dependent (value comes from COUNTRY; shown here for overrides)
    "grid": A("Grid emission factor", None, "kg CO₂e/kWh", "Per country (see country factors)", "Literature", "Country"),
    "commute_km": A("Commute, home–work–home", None, "km/day", "Per country", "Literature", "Country"),
    "car_share": A("Share of employees who drive", None, "%", "Per country", "Literature", "Country", True),
    "car_g": A("Average car emissions", None, "kg CO₂/km", "Per country", "Literature", "Country"),
    # reference case (manual counting with a forklift)
    "speed": A("Locations a person counts per hour", 60, "locations/h", "Ruiz & Kook (2025), MIT CTL", "Literature", "Reference case"),
    "search_min": A("Search time per stock error without drones", 15.69, "minutes", "University of Florence (2025), p.31", "Literature", "Reference case"),
    "search_cut": A("Share of search work drones remove", 0.95, "%", "University of Florence (2025), p.31", "Scenario", "Reference case", True),
    "freq": A("How often people would count, compared with the drones", 1.0, "%", "100% = same frequency as the drones", "Scenario", "Reference case", True),
    "truck_kwh": A("Forklift electricity", 3.7, "kWh/h", "University of Florence (2025), p.73", "Literature", "Energy"),
    "drone_kwh": A("Drone electricity per flight hour", 0.125, "kWh/h", "University of Florence (2025), p.73", "Literature", "Energy"),
    "light_kw": A("Extra lighting a manual night count would need", 60.81, "kW", "Agarwal & Phan (2026), MIT, p.14", "Literature", "Energy"),
    "light_share": A("Share of drone dark hours a manual count would need lit", 1.0, "%", "Lighting scenario only", "Scenario", "Energy", True),
    "shift_h": A("Hours per shift", 8, "hours", "Ruiz & Kook (2025), p.38", "Literature", "Labour"),
    "fte_h": A("Hours per full-time employee per year", 2080, "hours/yr", "Ruiz & Kook (2025), p.19", "Literature", "Labour"),
    "fewer_trips": A("Share of freed work time that means fewer trips to work", 1.0, "%", "0% if the same staff simply do other tasks", "Scenario", "Labour", True),
    "lost": A("Lost or misplaced pallets that end as a write-off (no drones)", 0.10, "%", "University of Florence (2025), p.71", "Literature", "Waste", True),
    "wo_cut": A("Write-offs drones prevent", 0.65, "%", "University of Florence (2025), p.31, p.91", "Literature", "Waste", True),
    "pair_share": A("Issues where one misplaced pallet shows twice", 0.043, "%", "University of Florence (2025), p.31", "Literature", "Waste", True),
    "sec_share": A("Secondary issue types that end as a write-off", 0.0, "%", "No published value; what-if only", "Scenario", "Waste", True),
    "pallet_kg": A("Goods per pallet", 600, "kg", "No published average (250–1,500 kg)", "To verify", "Waste"),
    "product_f": A("CO₂e to make 1 kg of goods (finished wooden furniture)", 1.71, "kg CO₂e/kg", "J. Cleaner Production (2022), vol. 379", "Literature", "Waste"),
    "replaced": A("Share of written-off goods replaced with new goods", 1.0, "%", "100% = upper limit; UNCTAD (2024)", "Scenario", "Waste", True),
    "wo_express": A("Share of replacements brought in by an express trip", 1.0, "%", "University of Florence (2025), p.59; 100% = upper limit", "Scenario", "Waste", True),
    "truck_km": A("Express truck 3.5–7.5 t, 50% laden", 0.50102, "kg CO₂e/km", "UK DESNZ (2025)", "Literature", "Waste"),
    "trip_km": A("Express trip distance (there and back)", 100, "km", "No published value", "To verify", "Waste"),
    "os_reach": A("Share of phantom-stock issues that would cause an oversold order", 1.0, "%", "Upper limit: each missing pallet is sold once before the record is fixed", "Scenario", "Partial deliveries", True),
    "os_cut": A("Oversells drones prevent", 0.40, "%", "University of Florence (2025), p.31, p.91", "Literature", "Partial deliveries", True),
    "os_ship": A("Share of oversold orders shipped later as an extra delivery", 1.0, "%", "100% = upper limit (Fluent Commerce 2023)", "Scenario", "Partial deliveries", True),
    "parcel": A("CO₂e per extra home delivery", 1.075, "kg CO₂e", "Oliver Wyman (2023)", "Literature", "Partial deliveries"),
    "parcel_best": A("CO₂e per extra delivery, best technology today", 0.448, "kg CO₂e", "Oliver Wyman (2023)", "Literature", "Partial deliveries"),
    "drone_emb": A("Build carbon of one drone", 27.65, "kg CO₂e", "Ruiz & Kook (2025), p.25", "Literature", "Manufacturing"),
    "drone_life": A("Drone working life", 5, "years", "Ruiz & Kook (2025), p.25", "Literature", "Manufacturing"),
    "fork_emb": A("Build carbon of one forklift", 14010, "kg CO₂e", "Ruiz & Kook (2025), p.25", "Literature", "Manufacturing"),
    "fork_life": A("Forklift working life", 10, "years", "Ruiz & Kook (2025), p.25", "Literature", "Manufacturing"),
    "fork_h": A("Forklift working hours per year", 4160, "hours/yr", "Ruiz & Kook (2025), p.19", "Literature", "Manufacturing"),
    "fork_removed": A("Share of replaced forklift capacity removed or not bought", 1.0, "%", "0% if the site keeps all its forklifts", "Literature", "Manufacturing", True),
    "batt_extra": A("Extra drone batteries per drone per year", 0, "batteries", "MIT counts one battery per drone life", "Literature", "Manufacturing"),
    "batt_emb": A("Build carbon of one drone battery", 3.5, "kg CO₂e", "Ruiz & Kook (2025), p.25 (0.25 kg Li-ion)", "Literature", "Manufacturing"),
}


def params(country: str, over: dict | None = None) -> dict:
    p = {k: a.value for k, a in DEFAULTS.items()}
    for k in COUNTRY_KEYS:
        p[k] = COUNTRY.get(country, {}).get(k, (None, ""))[0]
    p.update({k: v for k, v in (over or {}).items() if v is not None})
    return p


# ------------------------------------------------------------------ data
def load() -> dict:
    iss = pd.read_csv(DATA / "verity_issues_export.csv", encoding="utf-8-sig").rename(columns=TYPES)
    iss["t"] = pd.to_datetime(iss["report_time_start_utc"], format="%d-%m-%Y %H:%M")
    iss = iss.rename(columns={"facility_name": "site", "report_task_type": "rtype"})
    for c in ["n_locations_planned", "n_locations_scanned", "n_unreachable", "n_out_of_time", "n_issues", "n_issues_new",
              "n_potential_issues", "n_potential_issues_new", *TYPES.values()]:
        iss[c] = pd.to_numeric(iss[c], errors="coerce")
    ratio = (iss.n_issues_new / iss.n_issues).where(iss.n_issues > 0)
    grp = iss.groupby(["site", "rtype"])
    avg = (grp.n_issues_new.transform("sum") / grp.n_issues.transform("sum")).where(lambda s: s.notna(), 1.0)
    iss["new_ratio"] = ratio.fillna(avg).clip(0, 1)
    for c in TYPES.values():
        iss[c] = iss[c].fillna(0); iss[c + "_new"] = iss[c] * iss.new_ratio
    iss["issues_new"] = iss.n_issues.fillna(0) * iss.new_ratio
    iss["potential_new"] = iss.n_potential_issues_new.fillna(iss.n_potential_issues).fillna(0)
    iss["moved_main"] = np.where(iss.rtype == "Locations moved in the last 24 hours", iss.empty_new + iss.ne_bc_new, 0.0)
    iss["day"] = iss.t.dt.floor("D")
    iss["country"] = iss.site.str.split("-").str[1].map(COUNTRY_CODE).fillna("Other")
    iss["client"] = iss.site.str.split("-").str[0]

    fl = pd.read_csv(DATA / "flight_logs.csv", encoding="utf-8-sig")
    fl["t"] = pd.to_datetime(fl["Take-off"]); fl["h"] = fl["Duration [s]"] / 3600; fl["day"] = fl.t.dt.floor("D")
    lk = pd.read_csv(DATA / "lock_unlock.csv", encoding="utf-8-sig"); lk["t"] = pd.to_datetime(lk["Date / time"])
    win = []
    for _, g in lk.sort_values("t").groupby("Flight domain"):
        s = None
        for _, r in g.iterrows():
            if r.Event == "unlock": s = r.t
            elif r.Event == "lock" and s is not None: win.append((s, r.t)); s = None
    merged = []
    for s, e in sorted(win):
        if merged and s <= merged[-1][1]: merged[-1][1] = max(merged[-1][1], e)
        else: merged.append([s, e])
    dark = pd.DataFrame(merged, columns=["s", "e"]); dark["h"] = (dark.e - dark.s).dt.total_seconds() / 3600; dark["day"] = dark.s.dt.floor("D")

    car = iss[(iss.site == "INGK-IT-Carugate") & (iss.t >= fl.t.min()) & (iss.t <= fl.t.max())]
    fh = fl.h.sum(); span_y = (fl.t.max() - fl.t.min()).days / 365
    ratios = dict(loc_per_fh=car.n_locations_scanned.sum() / fh, flights_per_fh=len(fl) / fh,
                  dark_per_fh=dark[(dark.s >= fl.t.min()) & (dark.s <= fl.t.max())].h.sum() / fh,
                  fh_per_drone_year=fh / span_y / fl["Drone SN"].nunique())
    return dict(iss=iss, fl=fl, dark=dark, ratios=ratios, log_start=fl.day.min(), log_end=fl.day.max())


SUMS = ["n_locations_planned", "n_locations_scanned", "n_unreachable", "n_out_of_time", "n_issues", "issues_new",
        "potential_new", "moved_main", *TYPES.values(), *[c + "_new" for c in TYPES.values()]]


def site_end(data, site) -> pd.Timestamp:
    return data["iss"].loc[data["iss"].site == site, "t"].max()


def daily(data: dict, site: str, start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    """One row per calendar day (UTC) inside [start, end]: drone data, measured or estimated drone activity."""
    iss = data["iss"]
    g = iss[(iss.site == site) & (iss.t > start) & (iss.t <= end)]
    days = pd.date_range(start.floor("D"), end.floor("D"), freq="D")
    m = g.groupby("day")[SUMS].sum().reindex(days, fill_value=0.0)
    # share of each calendar day inside the window (first/last day can be partial)
    m["days"] = [(min(d + pd.Timedelta(days=1), end) - max(d, start)).total_seconds() / 86400 for d in days]
    r = data["ratios"]
    est = m.n_locations_scanned / r["loc_per_fh"]
    m["flight_hours"], m["flights"], m["dark_hours"], m["measured"], m["drones_day"] = est, est * r["flights_per_fh"], est * r["dark_per_fh"], False, np.nan
    if site in FLIGHT_SITE:
        fl, dk = data["fl"], data["dark"]
        f = fl[(fl.t > start) & (fl.t <= end)].groupby("day").agg(fh=("h", "sum"), n=("h", "size"), dr=("Drone SN", "nunique"))
        d = dk[(dk.s > start) & (dk.s <= end)].groupby("day").h.sum()
        inlog = (m.index >= data["log_start"]) & (m.index <= data["log_end"])
        idx = m.index[inlog]
        m.loc[inlog, "flight_hours"] = f.fh.reindex(idx).fillna(0).values
        m.loc[inlog, "flights"] = f.n.reindex(idx).fillna(0).values
        m.loc[inlog, "dark_hours"] = d.reindex(idx).fillna(0).values
        m.loc[inlog, "drones_day"] = f.dr.reindex(idx).values
        m.loc[inlog, "measured"] = True
    m.index.name = "day"
    return m


def fleet_size(data, site, start, end, m: pd.DataFrame) -> tuple[float, bool]:
    """Drones in service: measured from flight logs where available, else estimated from flight hours."""
    if site in FLIGHT_SITE and end <= data["log_end"] + pd.Timedelta(days=1):
        f = data["fl"][(data["fl"].t > min(start, end - pd.Timedelta(days=30))) & (data["fl"].t <= end)]
        if len(f): return float(f["Drone SN"].nunique()), True
    span = data["iss"]
    g = span[(span.site == site) & (span.t > end - pd.Timedelta(days=365)) & (span.t <= end)]
    fh_year = g.n_locations_scanned.sum() / data["ratios"]["loc_per_fh"]
    return max(1.0, round(fh_year / data["ratios"]["fh_per_drone_year"])), False


# ------------------------------------------------------------------ the five topics, for any period
def _mul(*xs):
    out = 1.0
    for x in xs:
        if x is None or (isinstance(x, float) and np.isnan(x)): return np.nan
        out *= x
    return out


def topics(d: dict, p: dict, lighting: bool) -> dict:
    yrs = max(d["days"], 1e-9) / 365
    loc, iss_ = d["n_locations_scanned"], d["n_issues"]
    grid = p["grid"] if p["grid"] is not None else np.nan
    # Energy — drone data: locations, issues, flight hours, dark hours
    count_h = loc / p["speed"] * p["freq"]
    search_h = iss_ * p["search_min"] / 60 * p["search_cut"]
    count_kwh, search_kwh = count_h * p["truck_kwh"], search_h * p["truck_kwh"]
    drone_kwh = d["flight_hours"] * p["drone_kwh"]
    E = dict(count_h=count_h, search_h=search_h, count_kwh=count_kwh, search_kwh=search_kwh, drone_kwh=drone_kwh,
             ref_kwh=count_kwh + search_kwh, net_kwh=count_kwh + search_kwh - drone_kwh,
             ref=(count_kwh + search_kwh) * grid, drone=drone_kwh * grid)
    # Labour — hours from drone data; CO₂e = commuting only (equipment electricity is in Energy)
    s5 = iss_ * p["search_min"] / 60
    left = s5 * (1 - p["search_cut"])
    commute_day = _mul(p["commute_km"], p["car_share"], p["car_g"], p["fewer_trips"])
    # Automation: drones work in the dark, so the lights a manual (night) count would need stay off.
    # Shown every time; added to the CO₂e total only when the lighting scenario is switched on.
    light_kwh = d["dark_hours"] * p["light_kw"] * p["light_share"]
    light_co2 = light_kwh * grid
    trips, trips_w = (count_h + s5) / p["shift_h"], left / p["shift_h"]
    c_ref, c_drn = trips * commute_day, trips_w * commute_day
    if lighting:
        ref = (0.0 if np.isnan(c_ref) else c_ref) + (0.0 if np.isnan(light_co2) else light_co2)
        drn = 0.0 if np.isnan(c_drn) else c_drn
        if np.isnan(c_ref) and np.isnan(light_co2): ref = drn = np.nan
    else:
        ref, drn = c_ref, c_drn
    L = dict(manual_h=count_h + s5, left_h=left, removed_h=count_h + s5 - left, fte=(count_h + s5 - left) / p["fte_h"] / yrs,
             commute_day=commute_day, trips=trips, trips_w=trips_w, commute_ref=c_ref, commute_drone=c_drn, commute_avoided=c_ref - c_drn,
             dark_hours=d["dark_hours"], flight_hours=d["flight_hours"], light_kwh=light_kwh, light_co2=light_co2,
             light_counted=lighting, ref=ref, drone=drn)
    # Waste — per drone issue type (v8)
    pairs = d["issues_new"] * p["pair_share"]
    main = d["empty_new"] + d["ne_bc_new"] - pairs
    sec = d["mismatch_new"] + d["ne_nobc_new"] + d["potential_new"]
    wo = main * p["lost"] + sec * p["sec_share"]; wo_with = wo * (1 - p["wo_cut"])
    goods = p["pallet_kg"] * p["product_f"]; trip = p["truck_km"] * p["trip_km"]; impact = p["replaced"] * (goods + p["wo_express"] * trip)
    W = dict(main=main, pairs=pairs, sec=sec, wo=wo, wo_with=wo_with, saved=wo - wo_with, tonnes=(wo - wo_with) * p["pallet_kg"] / 1000,
             goods_saved=(wo - wo_with) * p["replaced"] * goods, trips_saved=(wo - wo_with) * p["replaced"] * p["wo_express"] * trip,
             by_type={k: d[k + "_new"] * (p["lost"] if k in ("empty", "ne_bc") else p["sec_share"]) * p["wo_cut"] * impact for k in TYPES.values()}
             | {"pairs": -pairs * p["lost"] * p["wo_cut"] * impact, "potential": d["potential_new"] * p["sec_share"] * p["wo_cut"] * impact},
             ref=wo * impact, drone=wo_with * impact)
    # Partial deliveries — phantom stock MEASURED by the drones: empty location issues (WMS expects a pallet, none found)
    os_ = d["empty_new"] * p["os_reach"]; os_w = os_ * (1 - p["os_cut"])
    P = dict(oversells=os_, oversells_w=os_w, deliveries_saved=(os_ - os_w) * p["os_ship"], best=(os_ - os_w) * p["os_ship"] * p["parcel_best"],
             ref=os_ * p["os_ship"] * p["parcel"], drone=os_w * p["os_ship"] * p["parcel"])
    # Manufacturing — drones in service (flight logs) vs forklift capacity the counting work would need
    fork_hours = count_h + search_h
    forklifts = fork_hours / p["fork_h"] / yrs
    M = dict(fork_hours=fork_hours, forklifts=forklifts, drones=d["drones"],
             ref=forklifts * p["fork_emb"] / p["fork_life"] * p["fork_removed"] * yrs,
             drone=d["drones"] * (p["drone_emb"] / p["drone_life"] + p["batt_extra"] * p["batt_emb"]) * yrs)
    out = {"Energy": E, "Labour": L, "Waste": W, "Partial deliveries": P, "Manufacturing": M}
    for v in out.values(): v["avoided"] = v["ref"] - v["drone"]
    ok = [k for k in TOPICS if not np.isnan(out[k]["ref"])]
    ref = sum(out[k]["ref"] for k in ok); drn = sum(out[k]["drone"] for k in ok)
    out["Total"] = dict(ref=ref, drone=drn, avoided=ref - drn, reduction=(ref - drn) / ref if ref else np.nan,
                        missing=[k for k in TOPICS if k not in ok])
    return out


TOPIC_BASIS = {
    "Energy": "locations counted, issues, flight hours",
    "Labour": "locations counted, issues, dark hours",
    "Waste": "issues by type (empty, non-empty barcode), new vs repeated",
    "Partial deliveries": "new empty-location issues",
    "Manufacturing": "drones in service, forklift hours replaced",
}

FREQ = {"Day": "D", "Week": "W-SUN", "Month": "M"}


def summarise(m: pd.DataFrame, drones: float) -> dict:
    tot = m[SUMS + ["flight_hours", "flights", "dark_hours", "days"]].sum().to_dict()
    tot["drones"] = drones
    return tot


def run(data, site, start, end, p, lighting):
    m = daily(data, site, start, end)
    if m.n_locations_scanned.sum() == 0 and m.n_issues.sum() == 0: return None
    drones, measured_drones = fleet_size(data, site, start, end, m)
    tot = summarise(m, drones)
    return dict(total=topics(tot, p, lighting), drone_data=tot, measured=bool(m.measured.all()),
                partly_measured=bool(m.measured.any()), measured_drones=measured_drones, start=start, end=end)


def run_avg_week(data, site, end, p, lighting):
    """Average week over the last 12 months: 12-month drone totals x 7/365, like the workbook (365 / 7 = 52.14 weeks)."""
    start = end - pd.DateOffset(months=12)
    m = daily(data, site, start, end)
    if m.n_locations_scanned.sum() == 0 and m.n_issues.sum() == 0: return None
    drones, measured_drones = fleet_size(data, site, start, end, m)
    tot = summarise(m, drones)
    f = 7 / tot["days"]
    wk = {k: (v * f if k not in ("drones",) else v) for k, v in tot.items()}
    return dict(total=topics(wk, p, lighting), drone_data=wk, measured=bool(m.measured.all()),
                partly_measured=bool(m.measured.any()), measured_drones=measured_drones, start=start, end=end)


def trend(data, site, end, gran, p, lighting) -> pd.DataFrame:
    """Daily (last 30 days), weekly (last 26 weeks) or monthly (last 12 months) series."""
    back = {"Day": pd.Timedelta(days=30), "Week": pd.Timedelta(weeks=26), "Month": pd.DateOffset(months=12)}[gran]
    start = end - back
    m = daily(data, site, start, end)
    drones, _ = fleet_size(data, site, start, end, m)
    m["bin"] = m.index.to_period(FREQ[gran]).start_time
    rows = []
    for b, g in m.groupby("bin"):
        d = summarise(g, drones); t = topics(d, p, lighting)
        rows.append({"bin": b, "days": d["days"], **{f"{k}|ref": t[k]["ref"] for k in TOPICS}, **{f"{k}|drone": t[k]["drone"] for k in TOPICS},
                     "ref": t["Total"]["ref"], "drone": t["Total"]["drone"], "avoided": t["Total"]["avoided"],
                     "energy_count_kwh": t["Energy"]["count_kwh"], "energy_search_kwh": t["Energy"]["search_kwh"],
                     "energy_drone_kwh": t["Energy"]["drone_kwh"], **{f"{k}|avoided": t[k]["avoided"] for k in TOPICS},
                     "light_kwh": t["Labour"]["light_kwh"], "light_co2": t["Labour"]["light_co2"], "commute_avoided": t["Labour"]["commute_avoided"],
                     "waste_saved": t["Waste"]["saved"], "waste_tonnes": t["Waste"]["tonnes"], "waste_main": t["Waste"]["main"],
                     "labour_removed_h": t["Labour"]["removed_h"], "labour_left_h": t["Labour"]["left_h"],
                     "waste_wo": t["Waste"]["wo"], "waste_wo_with": t["Waste"]["wo_with"],
                     "partial_os": t["Partial deliveries"]["oversells"], "partial_os_w": t["Partial deliveries"]["oversells_w"],
                     "fork_ref": t["Manufacturing"]["ref"], "fork_drone": t["Manufacturing"]["drone"],
                     "scanned": d["n_locations_scanned"], "planned": d["n_locations_planned"], "unreachable": d["n_unreachable"],
                     "out_of_time": d["n_out_of_time"], "issues": d["n_issues"], "issues_new": d["issues_new"],
                     "potential_new": d["potential_new"], "flight_hours": d["flight_hours"], "dark_hours": d["dark_hours"],
                     **{k: d[k] for k in TYPES.values()}, **{k + "_new": d[k + "_new"] for k in TYPES.values()},
                     "measured": bool(g.measured.all())})
    out = pd.DataFrame(rows)
    out["issue_rate"] = out.issues / out.scanned.where(out.scanned > 0)
    out["new_rate"] = out.issues_new / out.scanned.where(out.scanned > 0)
    return out


if __name__ == "__main__":
    D = load()
    site = "INGK-IT-Carugate"
    p = params("Italy")
    r = run(D, site, pd.Timestamp("2025-10-26 23:59"), pd.Timestamp("2026-10-26 23:59"), p, False)
    t = r["total"]
    print("12 months:", {k: round(t[k]["avoided"]) for k in TOPICS}, f'{t["Total"]["reduction"]:.1%}', "measured", r["measured"])
    end = site_end(D, site)
    r24 = run(D, site, end - pd.Timedelta(hours=24), end, p, False)
    print("last 24 h until", end, {k: round(r24["total"][k]["avoided"], 1) for k in TOPICS}, round(r24["drone_data"]["n_locations_scanned"]))
    tr = trend(D, site, end, "Week", p, False); print(tr[["bin", "days", "ref", "drone", "scanned"]].tail(3))
    ch = params("Switzerland"); rc = run(D, "INGK-CH-Aubonne", end - pd.Timedelta(days=7), end, ch, False)
    print("CH 7d", {k: round(rc["total"][k]["avoided"], 1) for k in TOPICS}, rc["total"]["Total"]["missing"])
