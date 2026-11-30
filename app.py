"""Verity · Sustainability impact MVP — one page, one tab per topic.

Run:  streamlit run app.py
"""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import engine as E

st.set_page_config(page_title="Verity · Sustainability impact", page_icon="🌱", layout="wide")

ORANGE, BLUE, PURPLE, TEAL, RED, GREY = "#EF8D22", "#3E8FC9", "#8E57B6", "#8ED8BF", "#E2626E", "#8A96A3"
FORK, DRONE = ORANGE, TEAL
TOPIC_COL = {"Energy": ORANGE, "Labour": BLUE, "Waste": PURPLE, "Partial deliveries": TEAL, "Manufacturing": RED}
TEXT, MUTED, LINE, PANEL = "#D8DEE4", "#93A1AF", "#2D3B4B", "#182432"

st.markdown(f"""
<style>
.block-container {{padding: 0.6rem 1.2rem 2rem 1.2rem; max-width: 100%;}}
header[data-testid="stHeader"] {{height: 0; background: transparent;}}
div[data-testid="stToolbar"] {{display:none;}}
/* AWS-style tab strip */
div[role="tablist"] {{background:#F2F3F3; gap:0 !important; padding:0 !important; border-bottom:1px solid #D5DBDB;}}
div[data-testid="stTab"] {{padding:9px 16px !important; border-right:1px solid #D5DBDB; margin:0 !important;}}
div[data-testid="stTab"] p {{color:#16191F !important; font-size:13px !important;}}
div[data-testid="stTab"][aria-selected="true"] {{background:#FFFFFF;}}
div[data-testid="stTab"][aria-selected="true"] p {{font-weight:700 !important;}}
div[data-testid="stTab"]:hover {{background:#E9EBED;}}
.react-aria-SelectionIndicator {{display:none;}}
/* panels */
div[data-testid="stVerticalBlockBorderWrapper"] {{border-color:{LINE} !important; border-radius:0 !important; background:{PANEL};}}
.v-brand {{text-align:center; padding:14px 0 10px 0; border-bottom:1px solid {LINE}; margin-bottom:12px;}}
.v-brand img {{height:46px;}}
.v-brand-sub {{font-size:12.5px; letter-spacing:0.06em; color:{MUTED}; margin-top:4px; text-transform:uppercase;}}
.v-title {{text-align:center; font-size:30px; color:#E9EDF1; margin:10px 0 2px 0; font-weight:500;}}
.v-sub {{text-align:center; font-size:13px; color:#C7CFD7; margin-bottom:10px;}}
.v-sub a {{color:#5AA6E8;}}
.v-section {{text-align:center; font-size:18px; font-weight:700; color:#E9EDF1; border-top:1px solid {LINE}; border-bottom:1px solid {LINE}; padding:8px 0; margin:6px 0 10px 0;}}
.v-ptitle {{font-size:14px; color:#E9EDF1; margin:2px 0 0 2px;}}
.v-pnote {{font-size:12.5px; color:{MUTED}; margin:2px 0 4px 2px;}}
.v-kpi {{border:1px solid {LINE}; background:{PANEL}; padding:12px 14px; height:100%;}}
.v-kpi .l {{font-size:12px; color:{MUTED};}}
.v-kpi .v {{font-size:28px; color:#F1F4F7; font-weight:600; line-height:1.25;}}
.v-kpi .s {{font-size:12px; color:{MUTED};}}
.v-verdict {{border:1px solid {LINE}; border-left:5px solid {TEAL}; background:#1A2A33; padding:12px 16px; font-size:16px; color:#E9EDF1; margin-bottom:10px;}}
.v-verdict.no {{border-left-color:{RED};}}
.v-badge {{display:inline-block; font-size:11.5px; padding:2px 8px; border:1px solid {LINE}; border-radius:10px; color:{MUTED}; margin-right:6px;}}
.v-badge.est {{color:{ORANGE}; border-color:{ORANGE};}}
.v-badge.ok {{color:{TEAL}; border-color:{TEAL};}}
.v-foot {{font-size:11.5px; color:{MUTED}; margin-top:6px;}}
</style>""", unsafe_allow_html=True)
st.markdown(f"""<style>
.v-tag {{display:inline-block; font-size:10.5px; padding:1px 7px; border-radius:9px; margin-left:6px; vertical-align:middle;}}
.v-tag.drn {{color:#7FC4F5; border:1px solid #3E8FC9;}}
.v-tag.est {{color:{ORANGE}; border:1px solid {ORANGE};}}
.v-row {{font-size:12.5px; color:{MUTED}; margin:4px 0 6px 2px;}}
.v-hl {{border:1px solid {LINE}; background:{PANEL}; padding:12px 16px 8px 16px; height:100%;}}
.v-hl h4 {{font-size:15px; color:#F1F4F7; margin:0 0 2px 0; font-weight:600;}}
.v-hl .w {{font-size:11.5px; color:{MUTED}; margin-bottom:8px;}}
.v-hl .i {{font-size:13.5px; color:#DCE2E8; padding:5px 0 5px 10px; border-left:3px solid {LINE}; margin:0 0 6px 0; line-height:1.35;}}
.v-hl .i b {{color:#FFFFFF;}}
.v-hl .i .n {{color:{MUTED}; font-size:11.5px;}}
.v-st {{border:1px solid {LINE}; background:{PANEL}; padding:10px 14px; height:100%;}}
.v-st .l {{font-size:12px; color:{MUTED};}}
.v-st .v {{font-size:19px; font-weight:600; line-height:1.35;}}
.v-st .s {{font-size:11.5px; color:{MUTED};}}
.v-ok {{color:{TEAL};}} .v-bad {{color:{RED};}} .v-warn {{color:{ORANGE};}}
table.v-tbl {{width:100%; border-collapse:collapse; font-size:13px; color:#DCE2E8;}}
table.v-tbl th {{text-align:left; color:{MUTED}; font-weight:500; border-bottom:1px solid {LINE}; padding:6px 8px;}}
table.v-tbl td {{border-bottom:1px solid {LINE}; padding:7px 8px;}}
table.v-tbl td.r, table.v-tbl th.r {{text-align:right;}}
.v-dot {{display:inline-block; width:9px; height:9px; border-radius:5px; margin-right:7px;}}
</style>""", unsafe_allow_html=True)

DRN_TAG = '<span class="v-tag drn">Drone data</span>'
EST_TAG = '<span class="v-tag est">Estimate</span>'
AVG_WEEK = "Average week (last 12 months)"
PERIODS = {"Last 24 hours": pd.Timedelta(hours=24), "Last 7 days": pd.Timedelta(days=7), AVG_WEEK: pd.DateOffset(months=12), "Last 4 weeks": pd.Timedelta(weeks=4),
           "Last 3 months": pd.DateOffset(months=3), "Last 12 months": pd.DateOffset(months=12)}
GRAN_NOTE = {"Day": "per day, last 30 days", "Week": "per week, last 26 weeks", "Month": "per month, last 12 months"}


# ------------------------------------------------------------------ data + model (cached)
@st.cache_data(show_spinner="Loading Verity data …")
def data():
    return E.load()


@st.cache_data(show_spinner=False)
def model_avg_week(site, end, ptuple, lighting):
    return E.run_avg_week(data(), site, end, dict(ptuple), lighting)


@st.cache_data(show_spinner=False)
def model(site, start, end, ptuple, lighting):
    return E.run(data(), site, start, end, dict(ptuple), lighting)


@st.cache_data(show_spinner=False)
def trend(site, end, gran, ptuple, lighting):
    return E.trend(data(), site, end, gran, dict(ptuple), lighting)


D = data()
ISS = D["iss"]


# ------------------------------------------------------------------ helpers
def co2(v):
    if v is None or pd.isna(v): return "needs a country value"
    return f"{v / 1000:,.1f} t" if abs(v) >= 10000 else f"{v:,.1f} kg" if abs(v) < 100 else f"{v:,.0f} kg"


def num(v, d=0):
    return "–" if v is None or pd.isna(v) else f"{v:,.{d}f}"


def kpis(items, tag=None):
    cols = st.columns(len(items))
    for c, (lab, val, sub) in zip(cols, items):
        c.markdown(f'<div class="v-kpi"><div class="l">{lab}{tag or ""}</div><div class="v">{val}</div><div class="s">{sub}</div></div>', unsafe_allow_html=True)


def style(fig, h=330, legend=True, ytitle=None, barmode=None):
    fig.update_layout(height=h, margin=dict(l=8, r=8, t=30 if legend else 10, b=8), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color=TEXT, size=11), showlegend=legend,
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(size=11), bgcolor="rgba(0,0,0,0)"),
                      hoverlabel=dict(bgcolor="#0F1822", font_color=TEXT))
    if barmode: fig.update_layout(barmode=barmode, bargap=0.25)
    fig.update_xaxes(gridcolor=LINE, linecolor=LINE, zeroline=False, tickfont=dict(size=10))
    fig.update_yaxes(gridcolor=LINE, linecolor=LINE, zeroline=False, title=ytitle, title_font=dict(size=11), tickfont=dict(size=10))
    return fig


def panel(title, note=None, tag=None):
    box = st.container(border=True)
    box.markdown(f'<div class="v-ptitle">{title}{tag or ""}</div>' + (f'<div class="v-pnote">{note}</div>' if note else ""), unsafe_allow_html=True)
    return box


def show(box, fig):
    box.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def section(t):
    st.markdown(f'<div class="v-section">{t}</div>', unsafe_allow_html=True)


def pair_bars(fig, x, ref, drn, ref_name="Forklift reference", drn_name="With drones"):
    fig.add_bar(x=x, y=ref, name=ref_name, marker_color=FORK)
    fig.add_bar(x=x, y=drn, name=drn_name, marker_color=DRONE)
    return fig


def _i(col, txt, note=""):
    return f'<div class="i" style="border-left-color:{col}">{txt}' + (f' <span class="n">{note}</span>' if note else "") + "</div>"


def highlight_card(r, title, when):
    if r is None:
        return f'<div class="v-hl"><h4>{title}</h4><div class="w">{when}</div>' + _i(GREY, "No drone report in this window.") + "</div>"
    t, d = r["total"], r["drone_data"]
    L, En, W, Pd = t["Labour"], t["Energy"], t["Waste"], t["Partial deliveries"]
    est = "" if r["measured"] else "estimated flight hours"
    h = [_i(ORANGE, f'<b>{num(L["light_kwh"])} kWh of lighting saved</b>: the drones worked {num(d["dark_hours"], 1)} h with the lights off',
            ("counted in CO₂e: " + co2(L["light_co2"])) if lighting else "scenario · not in the CO₂e total"),
         _i(ORANGE, f'<b>{num(En["net_kwh"])} kWh</b> of forklift electricity avoided (net of the drones’ own {num(En["drone_kwh"], 1)} kWh)', est),
         _i(BLUE, f'<b>{num(L["removed_h"], 1)} manual hours freed</b> for other work: {num(d["n_locations_scanned"])} locations counted with no people'),
         _i(BLUE, f'<b>{num(L["trips"] - L["trips_w"], 1)} commuting trips</b> to site avoided' + (f' · {co2(L["commute_avoided"])}' if not pd.isna(L["commute_avoided"]) else ""),
            "" if not pd.isna(L["commute_avoided"]) else "CO₂e needs a country commuting factor"),
         _i(PURPLE, f'<b>{num(W["saved"], 1)} pallets ({num(W["tonnes"], 2)} t)</b> kept out of waste: {num(d["empty_new"] + d["ne_bc_new"])} lost or misplaced pallets flagged'),
         _i(TEAL, f'<b>{num(Pd["deliveries_saved"], 1)} second deliveries</b> avoided: {num(d["empty_new"])} empty locations found before an order was promised'),
         _i("#F1F4F7", f'<b>{co2(t["Total"]["avoided"])} CO₂e avoided</b> · footprint {abs(t["Total"]["reduction"]):.0%} {"lower" if t["Total"]["reduction"] > 0 else "higher"} than the forklift case'
            if not pd.isna(t["Total"]["reduction"]) else "<b>CO₂e</b> needs a country value")]
    return f'<div class="v-hl"><h4>{title}</h4><div class="w">{when}</div>' + "".join(h) + "</div>"


def down_fig(ref, drn, h=300, legend=True, small=False):
    """Manual work (forklift reference) vs drones over time; the shaded band between the lines is the CO₂e avoided."""
    mode = "lines" if gran == "Day" or small else "lines+markers"
    fig = go.Figure()
    fig.add_scatter(x=TR.bin, y=ref, name="Manual work (forklift reference)", mode=mode, line=dict(color=FORK, width=2.2), marker=dict(size=5))
    fig.add_scatter(x=TR.bin, y=drn, name="With drones (shaded = CO₂e avoided)", mode=mode, line=dict(color=DRONE, width=2.2), marker=dict(size=5),
                    fill="tonexty", fillcolor="rgba(142,216,191,0.22)")
    fig.update_layout(hovermode="x unified")
    return style(fig, h, legend=legend, ytitle=None if small else "kg CO₂e")


def pct(v):
    return f"{abs(v):.1%}" if 0.99 <= abs(v) < 1 else f"{abs(v):.0%}"


def red_txt(ref, drn):
    r, d = pd.Series(ref).sum(min_count=1), pd.Series(drn).sum(min_count=1)
    if pd.isna(r) or not r: return None
    return (r - d) / r


def down_panel(k, h=300):
    ref, drn = (TR.ref, TR.drone) if k == "Total" else (TR[f"{k}|ref"], TR[f"{k}|drone"])
    red = red_txt(ref, drn)
    name = "All topics" if k == "Total" else k
    if red is None:
        box = panel(f"{name} CO₂e: manual work vs drones ({GRAN_NOTE[gran]})", tag=EST_TAG)
        box.markdown(f'<div class="v-foot">No CO₂e for {name} here: it needs a {site_country} country value (add one in Client values).</div>', unsafe_allow_html=True)
        return
    word = "lower" if red >= 0 else "higher"
    box = panel(f'{name} CO₂e: manual work vs drones ({GRAN_NOTE[gran]}) · <b>{pct(red)} {word} with drones</b>',
                "Orange = the same work done manually with a forklift · teal = with drones · the shaded gap is the CO₂e avoided"
                + (" · lighting included" if k in ("Labour", "Total") and lighting else ""), EST_TAG)
    show(box, down_fig(ref, drn, h))


def status_tile(col, lab, val, sub, cls=""):
    col.markdown(f'<div class="v-st"><div class="l">{lab}</div><div class="v {cls}">{val}</div><div class="s">{sub}</div></div>', unsafe_allow_html=True)


def change(now, before):
    if before is None or pd.isna(before) or pd.isna(now) or abs(before) < 1e-9: return None
    return (now - before) / abs(before)


# ------------------------------------------------------------------ controls (shared by every tab)
import base64 as _b64
from pathlib import Path as _Path
_logo = _b64.b64encode((_Path(__file__).parent / "assets" / "verity_logo_white.png").read_bytes()).decode()
st.markdown(f'''<div class="v-brand"><img src="data:image/png;base64,{_logo}" alt="Verity"/>
<div class="v-brand-sub">Sustainability impact of drone inventory</div></div>''', unsafe_allow_html=True)

with st.expander("Controls", expanded=True):
    c1, c2, c3, c4, c5, c6 = st.columns([1, 0.8, 1.15, 1.15, 1.1, 1.3])
    country = c1.selectbox("Country", ["All"] + sorted(ISS.country.unique()))
    client = c2.selectbox("Client", sorted(ISS.client.unique()))
    sites = sorted(ISS[(ISS.client == client) & ((ISS.country == country) | (country == "All"))].site.unique())
    site = c3.selectbox("Facility", sites, index=sites.index("INGK-IT-Carugate") if "INGK-IT-Carugate" in sites else 0)
    period = c4.selectbox("Results for", list(PERIODS), index=0,
                          help="Headline results. 'Last 24 hours' = the 24 hours before the latest drone report. "
                               "'Average week' = last 12 months ÷ 52.14 weeks, the same basis as the Excel workbook.")
    with c5:
        gran = st.segmented_control("Trend by", ["Day", "Week", "Month"], default="Day", help="Granularity of every trend chart")
        gran = gran or "Day"
    with c6:
        lighting = st.toggle("Count lighting CO₂e", value=False,
                             help="Drones fly in the dark, so a manual count at the same hours would need the lights on. The kWh are always shown in Labour; "
                                  "this switch adds their CO₂e to the totals. Off by default: nobody works on site at night today, so it is a scenario.")
        st.caption("Reference case: manual counting with a forklift")

    if "ov" not in st.session_state: st.session_state.ov = {}
    site_country = ISS.loc[ISS.site == site, "country"].iloc[0]
    with st.popover(f"Client values: change the default assumptions (country factors: {site_country})", width="stretch"):
        st.caption(f"Country factors are loaded for {site_country} where a published value exists. Type a client, country or industry value to replace any default; "
                   "leave empty to keep it. Percentages as numbers (75 = 75%).")
        base = E.params(site_country)
        rows = [{"key": k, "Topic": a.topic, "Assumption": a.label,
                 "Default": None if base[k] is None else base[k] * (100 if a.pct else 1),
                 "Client value": (st.session_state.ov[k] * (100 if a.pct else 1)) if k in st.session_state.ov else None,
                 "Unit": "%" if a.pct else a.unit,
                 "Source": E.COUNTRY.get(site_country, {}).get(k, (None, "No published value loaded for this country"))[1] if a.topic == "Country" else a.source,
                 "Status": ("To verify" if base[k] is None else a.status)} for k, a in E.DEFAULTS.items()]
        ed = st.data_editor(pd.DataFrame(rows), hide_index=True, width="stretch", height=420, key="ov_editor",
                            disabled=["Topic", "Assumption", "Default", "Unit", "Source", "Status"],
                            column_order=["Topic", "Assumption", "Default", "Client value", "Unit", "Source", "Status"],
                            column_config={"Client value": st.column_config.NumberColumn(format="%.4g"), "Default": st.column_config.NumberColumn(format="%.4g")})
        b1, b2 = st.columns(2)
        if b1.button("Apply client values", type="primary", width="stretch"):
            st.session_state.ov = {r.key: float(r["Client value"]) / (100 if E.DEFAULTS[r.key].pct else 1)
                                   for _, r in ed.iterrows() if r["Client value"] is not None and not pd.isna(r["Client value"])}
            st.rerun()
        if b2.button("Back to defaults", width="stretch"):
            st.session_state.ov = {}; st.session_state.pop("ov_editor", None); st.rerun()

P = E.params(site_country, st.session_state.ov)
PT = tuple(sorted((k, v) for k, v in P.items()))
END = E.site_end(D, site)
START = END - PERIODS[period]
R = model_avg_week(site, END, PT, lighting) if period == AVG_WEEK else model(site, START, END, PT, lighting)
TR = trend(site, END, gran, PT, lighting)
R_DAY = model(site, END - pd.Timedelta(hours=24), END, PT, lighting)
R_WEEK = model(site, END - pd.Timedelta(days=7), END, PT, lighting)
R_PREV = (model_avg_week(site, END - pd.DateOffset(months=12), PT, lighting) if period == AVG_WEEK
          else model(site, START - PERIODS[period], START, PT, lighting))
PREV_TXT = "the 12 months before" if period == AVG_WEEK else f"the previous {period.lower().replace('last ', '')}"

st.markdown('<div class="v-title">Drone vs forklift: is the carbon footprint lower?</div>', unsafe_allow_html=True)
st.markdown(f'<div class="v-sub">{period} at {site}: {START:%d %b %Y %H:%M} – {END:%d %b %Y %H:%M} UTC (latest drone report). '
            'Results start from what Verity\'s drones measure; CO₂e uses published factors for the facility\'s country. '
            'Demo: data from a Verity export — in production the same tables are read from the client\'s AWS account every day.</div>', unsafe_allow_html=True)

if R is None:
    st.warning("No drone reports for this facility in the selected period. Choose a longer period."); st.stop()

T, DD = R["total"], R["drone_data"]
badge = ('<span class="v-badge ok">Drone activity: measured from flight logs</span>' if R["measured"] else
         '<span class="v-badge est">Drone activity: partly estimated</span>' if R["partly_measured"] else
         '<span class="v-badge est">Flight hours estimated from locations scanned (flight logs not loaded for this site/period)</span>')
grid_txt = f'{P["grid"]:.4g} kg CO₂e/kWh' if P["grid"] is not None else "no grid factor"
st.markdown(badge + f'<span class="v-badge">{site_country} · grid {grid_txt}</span>'
            + ('<span class="v-badge est">Lighting counted (Labour · automation)</span>' if lighting else "")
            + (f'<span class="v-badge est">{len(st.session_state.ov)} client value(s) in use</span>' if st.session_state.ov else ""), unsafe_allow_html=True)
st.write("")

tabs = st.tabs(["Impact overview", "Energy", "Labour", "Waste", "Partial deliveries", "Manufacturing", "Facility comparison", "Method & assumptions"])

# ================================================================== overview
with tabs[0]:
    section(f"In this warehouse · {site}")
    a, b = st.columns(2)
    a.markdown(highlight_card(R_DAY, "Today", f"Last 24 hours · until {END:%d %b %Y %H:%M} UTC (latest drone report)"), unsafe_allow_html=True)
    b.markdown(highlight_card(R_WEEK, "This week", f"Last 7 days · {END - pd.Timedelta(days=7):%d %b} – {END:%d %b %Y}"), unsafe_allow_html=True)
    st.write("")

    # ---- sustainability status
    section(f"Sustainability status · {period.lower()}")
    tot = T["Total"]
    ok_t = [k for k in E.TOPICS if not pd.isna(T[k]["avoided"])]
    lower = [k for k in ok_t if T[k]["avoided"] > 0]
    ch_tot = change(tot["avoided"], R_PREV["total"]["Total"]["avoided"] if R_PREV else None)
    cov = DD["n_locations_scanned"] / DD["n_locations_planned"] if DD["n_locations_planned"] else float("nan")
    s1, s2, s3, s4, s5 = st.columns(5)
    good_all = tot["reduction"] > 0
    status_tile(s1, "Overall", ("✓ Footprint lower" if good_all else "✗ Footprint higher"), f'{abs(tot["reduction"]):.0%} vs forklift case', "v-ok" if good_all else "v-bad")
    status_tile(s2, "Topics with a lower footprint", f"{len(lower)} of {len(E.TOPICS)}",
                ("not included: " + ", ".join(tot["missing"])) if tot["missing"] else "all topics included", "v-ok" if len(lower) == len(E.TOPICS) else "v-warn")
    status_tile(s3, f"CO₂e avoided vs {PREV_TXT}", "–" if ch_tot is None else f'{"▲" if ch_tot >= 0 else "▼"} {abs(ch_tot):.0%}',
                "–" if ch_tot is None else f'{co2(R_PREV["total"]["Total"]["avoided"])} before', "" if ch_tot is None else ("v-ok" if ch_tot >= 0 else "v-warn"))
    status_tile(s4, "Coverage", "–" if cov != cov else f"{cov:.0%}", "of planned locations counted", "v-ok" if cov == cov and cov >= 0.9 else "v-warn")
    status_tile(s5, "Drone activity", "Measured" if R["measured"] else "Partly measured" if R["partly_measured"] else "Estimated",
                "from flight logs" if R["measured"] else "flight hours from locations scanned", "v-ok" if R["measured"] else "v-warn")
    st.write("")
    rows_ = []
    for k in E.TOPICS:
        v = T[k]
        if pd.isna(v["avoided"]):
            stt, cls = "Needs a country value", "v-warn"
        else:
            stt, cls = ("✓ Lower", "v-ok") if v["avoided"] > 0 else ("✗ Higher", "v-bad")
        c = change(v["avoided"], R_PREV["total"][k]["avoided"] if R_PREV else None)
        ctxt = "–" if c is None else f'<span class="{"v-ok" if c >= 0 else "v-warn"}">{"▲" if c >= 0 else "▼"} {abs(c):.0%}</span>'
        rows_.append(f'<tr><td><span class="v-dot" style="background:{TOPIC_COL[k]}"></span>{k}</td><td class="r">{co2(v["ref"])}</td><td class="r">{co2(v["drone"])}</td>'
                     f'<td class="r"><b>{co2(v["avoided"])}</b></td><td class="{cls}">{stt}</td><td class="r">{ctxt}</td><td>{E.TOPIC_BASIS[k]}</td></tr>')
    box = panel(f"Status by topic · {period.lower()}", f"Change = CO₂e avoided compared with {PREV_TXT}", EST_TAG)
    box.markdown('<table class="v-tbl"><tr><th>Topic</th><th class="r">Forklift reference</th><th class="r">With drones</th><th class="r">Avoided</th><th>Status</th>'
                 f'<th class="r">vs {PREV_TXT}</th><th>Drone data used</th></tr>' + "".join(rows_) + "</table>", unsafe_allow_html=True)
    st.write("")

    section(f"What the drones did · {period.lower()}")
    cov = DD["n_locations_scanned"] / DD["n_locations_planned"] if DD["n_locations_planned"] else float("nan")
    kpis([("Locations counted", num(DD["n_locations_scanned"]), f"{cov:.0%} of {num(DD['n_locations_planned'])} planned · no people, no forklift" if cov == cov else "no people, no forklift"),
          ("New issues found", num(DD["issues_new"]), f"{num(DD['n_issues'])} incl. repeats · {num(DD['potential_new'])} new potential issues"),
          ("Lost or misplaced pallets flagged", num(DD["empty_new"] + DD["ne_bc_new"]), f"empty location {num(DD['empty_new'])} · found where none expected {num(DD['ne_bc_new'])}"),
          ("Drone flight hours", num(DD["flight_hours"], 1), f"{num(T['Manufacturing']['drones'])} drones · {num(DD['dark_hours'], 1)} h in the dark")], DRN_TAG)
    st.write("")
    section(f"Impact vs the forklift reference case · {period.lower()}")
    tot = T["Total"]
    good = tot["reduction"] > 0
    miss = f' Not included: {", ".join(tot["missing"])} (no published {site_country} factor loaded; add one in Client values).' if tot["missing"] else ""
    st.markdown(f'<div class="v-verdict{"" if good else " no"}"><b>{"Yes" if good else "No"}.</b> At <b>{site}</b>, drone-based inventory had a '
                f'<b>{abs(tot["reduction"]):.0%} {"lower" if good else "higher"}</b> carbon footprint than the forklift reference case in the {period.lower()}: '
                f'{co2(tot["drone"])} instead of {co2(tot["ref"])} CO₂e (drones\' own electricity and build carbon included).{miss}</div>', unsafe_allow_html=True)
    kpis([("Forklift reference case", co2(tot["ref"]), "CO₂e without drones"),
          ("With drones", co2(tot["drone"]), "CO₂e incl. the drones' own footprint"),
          ("CO₂e avoided", co2(tot["avoided"]), "reference − drones"),
          ("Footprint reduction", f'{tot["reduction"]:.0%}', "vs the forklift reference case")], EST_TAG)
    st.write("")
    box = panel(f"All topics together: CO₂e avoided by topic ({GRAN_NOTE[gran]}, kg)",
                "Stacked bars = avoided per topic (below zero = drones add CO₂e) · line = net total avoided" + (" · Labour includes lighting" if lighting else ""), EST_TAG)
    fig = go.Figure()
    for k in E.TOPICS:
        fig.add_bar(x=TR.bin, y=TR[f"{k}|avoided"], name=k, marker_color=TOPIC_COL[k])
    fig.add_scatter(x=TR.bin, y=TR.avoided, name="Net total", mode="lines+markers", line=dict(color="#F1F4F7", width=2), marker=dict(size=5))
    show(box, style(fig, 380, barmode="relative", ytitle="kg CO₂e"))
    section(f"CO₂e going down with drones, topic by topic ({GRAN_NOTE[gran]}, kg)")
    st.markdown('<div class="v-row" style="text-align:center"><span class="v-dot" style="background:#EF8D22"></span>Manual work (forklift reference)'
                '&nbsp;&nbsp;&nbsp;<span class="v-dot" style="background:#8ED8BF"></span>With drones · shaded gap = CO₂e avoided</div>', unsafe_allow_html=True)
    cols = st.columns(len(E.TOPICS))
    for c_, k in zip(cols, E.TOPICS):
        ref, drn = TR[f"{k}|ref"], TR[f"{k}|drone"]
        red = red_txt(ref, drn)
        with c_:
            box = panel(f'<span class="v-dot" style="background:{TOPIC_COL[k]}"></span>{k}',
                        "needs a country value" if red is None else f'<b>{pct(red)} {"lower" if red >= 0 else "higher"}</b> with drones')
            if red is not None:
                f_ = down_fig(ref, drn, 210, legend=False, small=True); f_.update_xaxes(nticks=4); show(box, f_)
    a, b = st.columns(2)
    with a:
        down_panel("Total", 320)
    with b:
        box = panel(f"Cumulative CO₂e avoided ({GRAN_NOTE[gran]}, kg)", tag=EST_TAG)
        fig = go.Figure(go.Scatter(x=TR.bin, y=TR.avoided.cumsum(), mode="lines+markers" if gran != "Day" else "lines", fill="tozeroy",
                                   line=dict(color=TEAL, width=2), fillcolor="rgba(142,216,191,0.18)", name="Avoided"))
        show(box, style(fig, 320, legend=False))
    a, b = st.columns(2)
    with a:
        box = panel(f"Forklift reference vs drones, by topic · {period.lower()} (kg CO₂e)", "Each emission is counted in one topic only", EST_TAG)
        tp = [k for k in E.TOPICS if not pd.isna(T[k]["ref"])]
        fig = go.Figure()
        fig.add_bar(y=tp, x=[T[k]["ref"] for k in tp], name="Forklift reference", orientation="h", marker_color=FORK,
                    text=[co2(T[k]["ref"]) for k in tp], textposition="outside", cliponaxis=False)
        fig.add_bar(y=tp, x=[T[k]["drone"] for k in tp], name="With drones", orientation="h", marker_color=DRONE,
                    text=[co2(T[k]["drone"]) for k in tp], textposition="outside", cliponaxis=False)
        fig.update_yaxes(autorange="reversed"); fig.update_xaxes(range=[0, max(T[k]["ref"] for k in tp) * 1.25]); fig.update_traces(textfont=dict(size=10))
        show(box, style(fig, 330, barmode="group"))
    with b:
        box = panel(f"CO₂e avoided by topic · {period.lower()}", "Share of the total difference", EST_TAG)
        av = {k: max(T[k]["avoided"], 0) for k in E.TOPICS if not pd.isna(T[k]["avoided"])}
        fig = go.Figure(go.Pie(labels=list(av), values=list(av.values()), hole=0.55, marker=dict(colors=[TOPIC_COL[k] for k in av], line=dict(color=PANEL, width=2)),
                               textinfo="percent", sort=False, hovertemplate="%{label}: %{value:,.0f} kg<extra></extra>"))
        fig.update_layout(annotations=[dict(text=f"{co2(tot['avoided'])}<br><span style='font-size:11px'>avoided</span>", showarrow=False, font=dict(size=18, color=TEXT))])
        show(box, style(fig, 330))
    section("Warehouse status (Verity drone data)")
    a, b = st.columns(2)
    with a:
        box = panel(f"Locations: scanned, unreachable, out of time ({GRAN_NOTE[gran]})", "Inconclusive locations give no benefit and add to the drone footprint per useful scan", DRN_TAG)
        fig = go.Figure()
        for c_, n_, col in (("scanned", "n_locations_scanned", ORANGE), ("unreachable", "n_unreachable", PURPLE), ("out_of_time", "n_out_of_time", RED)):
            fig.add_bar(x=TR.bin, y=TR[c_], name=n_, marker_color=col)
        show(box, style(fig, 320, barmode="stack"))
    with b:
        box = panel(f"Inventory issues found by type ({GRAN_NOTE[gran]})", tag=DRN_TAG)
        fig = go.Figure()
        for k, col in (("mismatch", ORANGE), ("empty", BLUE), ("ne_bc", PURPLE), ("ne_nobc", TEAL)):
            fig.add_bar(x=TR.bin, y=TR[k], name=E.TYPE_LABEL[k], marker_color=col)
        show(box, style(fig, 320, barmode="stack"))

# ================================================================== energy
with tabs[1]:
    e = T["Energy"]
    section(f"Energy · forklift electricity avoided vs the drones' own electricity · {period.lower()}")
    kpis([("Locations counted by drones", num(DD["n_locations_scanned"]), "each one a forklift count avoided"),
          ("Issues found", num(DD["n_issues"]), "each one a forklift search avoided"),
          ("Drone flight hours", num(DD["flight_hours"], 1), "measured" if R["measured"] else "estimated from locations scanned"),
          ("Coverage", f"{cov:.0%}" if cov == cov else "–", "of planned locations counted")], DRN_TAG)
    st.write("")
    kpis([("Electricity avoided (net)", f'{num(e["net_kwh"])} kWh', "forklift counting + search − drones"),
          ("CO₂e avoided", co2(e["avoided"]), f"{site_country} grid: {grid_txt}"),
          ("Drones' own electricity", f'{num(e["drone_kwh"], 1)} kWh', f'flight hours × {P["drone_kwh"]} kWh/h'),
          ("Forklift hours avoided", f'{num(e["count_h"] + e["search_h"], 1)} h', f'at {P["truck_kwh"]} kWh per forklift hour')], EST_TAG)
    st.markdown('<div class="v-foot">Lighting is shown under Labour · automation (drones work with the lights off), so it is not counted twice.</div>', unsafe_allow_html=True)
    st.write("")
    down_panel("Energy")
    st.write("")
    a, b = st.columns([1.4, 1])
    with a:
        box = panel(f"Electricity: forklift reference vs drones ({GRAN_NOTE[gran]}, kWh)", tag=EST_TAG)
        fig = go.Figure()
        fig.add_bar(x=TR.bin, y=TR.energy_count_kwh, name="Forklift: counting", marker_color=ORANGE, offsetgroup="f")
        fig.add_bar(x=TR.bin, y=TR.energy_search_kwh, name="Forklift: searching for errors", marker_color="#F6B36B", offsetgroup="f", base=TR.energy_count_kwh)
        fig.add_bar(x=TR.bin, y=TR.energy_drone_kwh, name="Drones", marker_color=DRONE, offsetgroup="d")
        show(box, style(fig, 340, barmode="group"))
    with b:
        box = panel("Electricity per 1,000 locations counted (kWh)", "Bars to scale", EST_TAG)
        per_f = (e["count_kwh"] + e["search_kwh"]) / max(DD["n_locations_scanned"], 1) * 1000
        per_d = e["drone_kwh"] / max(DD["n_locations_scanned"], 1) * 1000
        fig = go.Figure(go.Bar(x=["Forklift reference", "Drones"], y=[per_f, per_d], marker_color=[FORK, DRONE], text=[f"{per_f:,.1f}", f"{per_d:,.2f}"], textposition="outside", cliponaxis=False))
        show(box, style(fig, 340, legend=False, ytitle="kWh"))

# ================================================================== labour
with tabs[2]:
    l = T["Labour"]
    section(f"Labour · automation vs productivity, and commuting · {period.lower()}")
    kpis([("Locations counted by drones", num(DD["n_locations_scanned"]), "no people, no forklift"),
          ("Hours the drones worked in the dark", num(DD["dark_hours"], 1), f'flight domain unlocked, site closed · {num(DD["flight_hours"], 1)} h in the air' + ("" if R["measured"] else " · estimated")),
          ("Drone counting speed", f'{num(DD["n_locations_scanned"] / DD["flight_hours"] if DD["flight_hours"] else float("nan"))} /h',
           f'vs {P["speed"]:.0f} per hour by hand' + ("" if R["measured"] else " · estimated (Carugate ratio)")),
          ("Issues found", num(DD["n_issues"]), "each one a manual search avoided")], DRN_TAG)
    st.write("")
    a, b, c = st.columns(3)
    with a:
        box = panel("1 · Automation: the work runs with the lights off",
                    "Drones fly while the site is closed and dark. A manual count at those hours would need the warehouse lights on.", EST_TAG)
        box.markdown(f'<div class="v-row">Lighting avoided</div><div class="v-kpi"><div class="v">{num(l["light_kwh"])} kWh</div>'
                     f'<div class="s">{num(DD["dark_hours"], 1)} dark hours × {P["light_kw"]:g} kW × {P["light_share"]:.0%} of lights</div></div>'
                     f'<div class="v-row">CO₂e of that lighting</div><div class="v-kpi"><div class="v">{co2(l["light_co2"])}</div>'
                     f'<div class="s">{"counted in the totals" if lighting else "scenario · switch on in Controls to count it"}</div></div>', unsafe_allow_html=True)
    with b:
        box = panel("2 · Productivity: manual hours freed", "Counting and searching hours that people no longer spend on a forklift", EST_TAG)
        box.markdown(f'<div class="v-row">Manual hours removed</div><div class="v-kpi"><div class="v">{num(l["removed_h"], 1)} h</div>'
                     f'<div class="s">{l["removed_h"] / l["manual_h"]:.0%} of the manual work · {num(l["left_h"], 1)} h still needed for checks</div></div>'
                     f'<div class="v-row">Full-time equivalents</div><div class="v-kpi"><div class="v">{num(l["fte"], 2)} FTE</div>'
                     f'<div class="s">at this pace, {P["fte_h"]:,.0f} h per FTE per year</div></div>', unsafe_allow_html=True)
    with c:
        box = panel("3 · Commuting: fewer trips to site", "Only Labour counts commuting (each emission is counted once)", EST_TAG)
        box.markdown(f'<div class="v-row">Commuting trips avoided</div><div class="v-kpi"><div class="v">{num(l["trips"] - l["trips_w"], 1)}</div>'
                     f'<div class="s">one trip per {P["shift_h"]:g}-hour shift of manual work</div></div>'
                     f'<div class="v-row">Commuting CO₂e avoided</div><div class="v-kpi"><div class="v">{co2(l["commute_avoided"])}</div>'
                     f'<div class="s">{"country commuting factors: " + site_country if not pd.isna(l["commute_avoided"]) else "add " + site_country + " commuting factors in Client values"}</div></div>', unsafe_allow_html=True)
    st.write("")
    down_panel("Labour")
    a, b = st.columns(2)
    with a:
        box = panel(f"Automation: lighting avoided ({GRAN_NOTE[gran]}, kWh)", "Dark hours flown by the drones × lighting power", EST_TAG)
        fig = go.Figure()
        fig.add_bar(x=TR.bin, y=TR.light_kwh, name="Lighting avoided (kWh)", marker_color="#F6B36B")
        fig.add_scatter(x=TR.bin, y=TR.dark_hours, name="Dark hours flown", line=dict(color=BLUE, width=2), yaxis="y2")
        fig.update_layout(yaxis2=dict(overlaying="y", side="right", showgrid=False, title="hours", tickfont=dict(size=10)))
        style(fig, 320, ytitle="kWh"); fig.update_layout(yaxis2=dict(title="hours", rangemode="tozero")); show(box, fig)
    with b:
        box = panel(f"Productivity: manual hours removed vs still needed ({GRAN_NOTE[gran]})", tag=EST_TAG)
        fig = go.Figure()
        fig.add_bar(x=TR.bin, y=TR.labour_removed_h, name="Removed by drones", marker_color=BLUE)
        fig.add_bar(x=TR.bin, y=TR.labour_left_h, name="Still needed (checks)", marker_color=ORANGE)
        show(box, style(fig, 320, barmode="stack", ytitle="hours"))
    box = panel(f"Commuting CO₂e avoided ({GRAN_NOTE[gran]}, kg)", tag=EST_TAG)
    fig = go.Figure(go.Bar(x=TR.bin, y=TR.commute_avoided, marker_color=BLUE, name="Commuting avoided"))
    show(box, style(fig, 260, legend=False, ytitle="kg CO₂e"))

# ================================================================== waste
with tabs[3]:
    w = T["Waste"]
    section(f"Waste · lost or misplaced pallets found before they are written off · {period.lower()}")
    st.markdown(f'<div class="v-verdict">In this warehouse ({site}), in the {period.lower()}, the drones flagged <b>{num(DD["empty_new"] + DD["ne_bc_new"])} lost or misplaced pallets</b> '
                f'(new empty locations + pallets found where none was expected). Found early, about <b>{num(w["saved"], 1)} pallets ({num(w["tonnes"], 2)} t of goods)</b> '
                f'are kept out of waste, avoiding <b>{co2(w["avoided"])} CO₂e</b> from new goods and express replacement trips.</div>', unsafe_allow_html=True)
    kpis([("Empty location (new)", num(DD["empty_new"]), "WMS expects a pallet, none found"),
          ("Non-empty with barcode (new)", num(DD["ne_bc_new"]), "pallet found where none expected"),
          ("Found within 24 h of a move", num(DD["moved_main"]), "main-driver issues in the moved-pallet check"),
          ("Secondary issues (new)", num(DD["mismatch_new"] + DD["ne_nobc_new"] + DD["potential_new"]), "mismatch · no barcode · potential")], DRN_TAG)
    st.write("")
    kpis([("Write-offs avoided", f'{num(w["saved"], 1)} pallets', f'{num(w["wo"], 1)} → {num(w["wo_with"], 1)} written off'),
          ("Goods kept out of waste", f'{num(w["tonnes"], 2)} t', f'at {P["pallet_kg"]:.0f} kg per pallet (to verify)'),
          ("CO₂e avoided", co2(w["avoided"]), "new goods + express replacement trips"),
          ("of which express trips", co2(w["trips_saved"]), f'{P["trip_km"]:.0f} km × {P["truck_km"]} kg/km')], EST_TAG)
    st.write("")
    down_panel("Waste")
    a, b = st.columns(2)
    with a:
        box = panel(f"Benefit per issue type · {period.lower()} (kg CO₂e avoided)", "Issues found × share that would end as a write-off × impact of one write-off", EST_TAG)
        lab = ["Empty location (main)", "Non-empty, barcode (main)", "Same pallet seen twice", "Barcode mismatch (secondary)", "Non-empty, no barcode (secondary)", "Potential issue (secondary)"]
        val = [w["by_type"]["empty"], w["by_type"]["ne_bc"], w["by_type"]["pairs"], w["by_type"]["mismatch"], w["by_type"]["ne_nobc"], w["by_type"]["potential"]]
        fig = go.Figure(go.Bar(y=lab, x=val, orientation="h", marker_color=[PURPLE, PURPLE, GREY, ORANGE, ORANGE, ORANGE],
                               text=[f"{v:,.0f}" for v in val], textposition=["outside" if v >= 0 else "inside" for v in val], cliponaxis=False))
        fig.update_yaxes(autorange="reversed"); fig.update_xaxes(range=[min(0, min(val)) * 1.3, max(max(val), 1) * 1.25])
        show(box, style(fig, 340, legend=False))
        box.markdown(f'<div class="v-foot">Secondary types count only if their write-off share is set above 0% (now {P["sec_share"]:.0%}) in Client values.</div>', unsafe_allow_html=True)
    with b:
        box = panel(f"Written-off pallets: forklift reference vs drones ({GRAN_NOTE[gran]})", tag=EST_TAG)
        show(box, style(pair_bars(go.Figure(), TR.bin, TR.waste_wo, TR.waste_wo_with, "Without drones", "With drones"), 340, barmode="group", ytitle="pallets"))
    if True:
        box = panel(f"Pallets kept out of waste ({GRAN_NOTE[gran]})", "Bars = pallets saved · line = cumulative tonnes of goods", EST_TAG)
        fig = go.Figure()
        fig.add_bar(x=TR.bin, y=TR.waste_saved, name="Pallets saved", marker_color=PURPLE)
        fig.add_scatter(x=TR.bin, y=TR.waste_tonnes.cumsum(), name="Cumulative tonnes", line=dict(color=TEAL, width=2), yaxis="y2")
        fig.update_layout(yaxis2=dict(overlaying="y", side="right", showgrid=False, title="t", tickfont=dict(size=10)))
        style(fig, 300, ytitle="pallets"); fig.update_layout(yaxis2=dict(title="tonnes", rangemode="tozero")); show(box, fig)
    box = panel(f"New issues and issue rate per scanned location ({GRAN_NOTE[gran]})", "Main Waste drivers: empty location and non-empty (barcode)", DRN_TAG)
    fig = go.Figure()
    fig.add_bar(x=TR.bin, y=TR.empty_new + TR.ne_bc_new, name="New main-driver issues", marker_color=PURPLE, yaxis="y")
    fig.add_bar(x=TR.bin, y=TR.mismatch_new + TR.ne_nobc_new, name="New secondary issues", marker_color=BLUE, yaxis="y")
    fig.add_scatter(x=TR.bin, y=TR.issue_rate, name="Issue rate (total)", line=dict(color=ORANGE, width=2), yaxis="y2")
    fig.update_layout(yaxis2=dict(overlaying="y", side="right", tickformat=".1%", showgrid=False))
    show(box, style(fig, 300, barmode="stack"))

# ================================================================== partial deliveries
with tabs[4]:
    pdv = T["Partial deliveries"]
    section(f"Partial deliveries · fewer oversold orders shipped in two parts · {period.lower()}")
    kpis([("Phantom stock found (new)", num(DD["empty_new"]), "empty location: the WMS shows a pallet that is not there"),
          ("Total new issues", num(DD["issues_new"]), f'phantom stock = {DD["empty_new"] / DD["issues_new"]:.0%} of them' if DD["issues_new"] else ""),
          ("Found within 24 h of a move", num(DD["moved_main"]), "corrected before an order is promised"),
          ("Locations counted", num(DD["n_locations_scanned"]), "records checked")], DRN_TAG)
    st.write("")
    kpis([("Oversells avoided", num(pdv["oversells"] - pdv["oversells_w"], 1), f'{P["os_cut"]:.0%} fewer with drones (Univ. of Florence 2025)'),
          ("Second deliveries avoided", num(pdv["deliveries_saved"], 1), "upper limit: every oversell shipped later"),
          ("CO₂e avoided", co2(pdv["avoided"]), f'{P["parcel"]} kg CO₂e per parcel (Oliver Wyman 2023)'),
          ("Best technology", co2(pdv["best"]), f'{P["parcel_best"]} kg per parcel (lower bound)')], EST_TAG)
    st.write("")
    down_panel("Partial deliveries")
    box = panel(f"Oversold orders: forklift reference vs drones ({GRAN_NOTE[gran]})", tag=EST_TAG)
    show(box, style(pair_bars(go.Figure(), TR.bin, TR.partial_os, TR.partial_os_w, "Without drones", "With drones"), 330, barmode="group", ytitle="orders"))

# ================================================================== manufacturing
with tabs[5]:
    m = T["Manufacturing"]
    section(f"Manufacturing · build carbon of drones vs the forklift capacity they replace · {period.lower()}")
    kpis([("Drones in service", num(m["drones"]), "flight logs" if R["measured_drones"] else "estimated from flight hours"),
          ("Drone flight hours", num(DD["flight_hours"], 1), "work the drones did"),
          ("Locations per drone", num(DD["n_locations_scanned"] / m["drones"] if m["drones"] else float("nan")), period.lower()),
          ("Issues found", num(DD["n_issues"]), "searches a forklift would have done")], DRN_TAG)
    st.write("")
    kpis([("Forklift capacity replaced", f'{num(m["forklifts"], 2)} forklifts', f'{num(m["fork_hours"], 1)} forklift hours, at this pace for a year'),
          ("Build CO₂e avoided (net)", co2(m["avoided"]), f"forklift share − drones, {period.lower()}"),
          ("Drone build carbon", co2(m["drone"]), f'{P["drone_emb"]} kg per drone over {P["drone_life"]:.0f} years'),
          ("Forklift build carbon", co2(m["ref"]), f'{P["fork_emb"]:,.0f} kg per forklift over {P["fork_life"]:.0f} years')], EST_TAG)
    st.write("")
    down_panel("Manufacturing", 320)

# ================================================================== facility comparison
with tabs[6]:
    section(f"All {client} facilities · {period.lower()}")
    rows = []
    for s_ in sorted(ISS[ISS.client == client].site.unique()):
        cty = ISS.loc[ISS.site == s_, "country"].iloc[0]
        p_ = E.params(cty, st.session_state.ov)
        e_ = E.site_end(D, s_)
        pt_ = tuple(sorted(p_.items()))
        r_ = model_avg_week(s_, e_, pt_, lighting) if period == AVG_WEEK else model(s_, e_ - PERIODS[period], e_, pt_, lighting)
        if r_ is None: continue
        t_ = r_["total"]
        rows.append({"Facility": s_, "Country": cty, "Latest report": e_, "Locations scanned": r_["drone_data"]["n_locations_scanned"],
                     "New issues": r_["drone_data"]["issues_new"], "Forklift reference (kg)": t_["Total"]["ref"], "With drones (kg)": t_["Total"]["drone"],
                     "Avoided (kg)": t_["Total"]["avoided"], "Reduction": t_["Total"]["reduction"], **{f"{k} (kg)": t_[k]["avoided"] for k in E.TOPICS},
                     "Not included": ", ".join(t_["Total"]["missing"]),
                     "Drone activity": "measured" if r_["measured"] else "partly measured" if r_["partly_measured"] else "estimated"})
    cmp_ = pd.DataFrame(rows).sort_values("Avoided (kg)", ascending=False)
    a, b = st.columns(2)
    with a:
        box = panel(f"CO₂e avoided by facility and topic · {period.lower()} (kg)", tag=EST_TAG)
        fig = go.Figure()
        for k in E.TOPICS:
            fig.add_bar(y=cmp_.Facility, x=cmp_[f"{k} (kg)"].fillna(0), name=k, orientation="h", marker_color=TOPIC_COL[k])
        fig.update_yaxes(autorange="reversed")
        show(box, style(fig, 520, barmode="stack"))
    with b:
        box = panel(f"Locations counted by drones · {period.lower()}", tag=DRN_TAG)
        c_ = cmp_.sort_values("Locations scanned", ascending=False)
        fig = go.Figure(go.Bar(y=c_.Facility, x=c_["Locations scanned"], orientation="h", marker_color=BLUE, text=[f"{v:,.0f}" for v in c_["Locations scanned"]], textposition="outside", cliponaxis=False))
        fig.update_yaxes(autorange="reversed"); fig.update_xaxes(range=[0, c_["Locations scanned"].max() * 1.18])
        show(box, style(fig, 520, legend=False))
    st.dataframe(cmp_, hide_index=True, width="stretch",
                 column_config={"Reduction": st.column_config.NumberColumn(format="percent"), "Latest report": st.column_config.DatetimeColumn(format="DD MMM YYYY HH:mm"),
                                **{c: st.column_config.NumberColumn(format="%.0f") for c in cmp_.columns if c.endswith("(kg)") or c in ("Locations scanned", "New issues")}})
    st.markdown('<div class="v-foot">Each facility uses its own latest report and its country\'s factors. Flight and lock logs are loaded for Carugate only in this demo; elsewhere flight hours, drones and dark hours are estimated from locations scanned. '
                'Swiss sites: Labour commuting is not included until a Swiss commuting factor is entered.</div>', unsafe_allow_html=True)

# ================================================================== method
with tabs[7]:
    section("Method, data and assumptions")
    a, b = st.columns(2)
    with a:
        box = panel("Built on Verity drone data")
        box.markdown("""
Every result starts from what the drones measure **each day**; a published factor is used only to turn it into CO₂e.

| From drone data (measured) | Used for |
|---|---|
| Locations planned / scanned / unreachable / out of time | counting work replaced, coverage |
| Issues by type, new vs repeated | searches avoided, write-offs (Waste), phantom stock (Partial deliveries) |
| Issues found in the daily moved-pallet check | how fast problems are caught |
| Flight hours, drones, dark hours (flight + lock logs) | drones' own electricity and build carbon, lighting avoided (Labour · automation) |

**Reference case:** the same locations counted by hand with a forklift. **Lighting** is shown in Labour · automation; its CO₂e is a scenario (off by default).
**No client data:** no WMS, labour, forklift, electricity or transport records.
""")
        box = panel("Each emission is counted once")
        box.dataframe(pd.DataFrame([("Forklift and drone electricity (kWh)", "Energy"), ("Lighting a manual night count would need (scenario)", "Labour · automation"), ("Commuting", "Labour"), ("Goods written off + express replacement trips", "Waste"),
                                    ("Second deliveries to customers", "Partial deliveries"), ("Building drones and forklifts", "Manufacturing")],
                                   columns=["Emission", "Counted in"]), hide_index=True, width="stretch")
        box = panel("Country factors", "Verity runs sites in several countries: grid and commuting factors are chosen by the facility's country")
        cf = []
        for cty, fs in E.COUNTRY.items():
            for k in E.COUNTRY_KEYS:
                v, src = fs[k]
                cf.append({"Country": cty, "Factor": E.DEFAULTS[k].label, "Value": "–" if v is None else (f"{v * 100:.0f}%" if E.DEFAULTS[k].pct else f"{v:g} {E.DEFAULTS[k].unit}"),
                           "Source": src, "Status": "To verify" if v is None else "Literature"})
        box.dataframe(pd.DataFrame(cf), hide_index=True, width="stretch")
        box.markdown('<div class="v-foot">A missing factor is never guessed: the topic is shown in drone units (kWh, hours) until a value is entered in Client values.</div>', unsafe_allow_html=True)
        box = panel("MVP → production")
        box.markdown("In this demo the tables come from a Verity export. In production the client connects its AWS account "
                     "(the same tables Verity's dashboards already use), new reports arrive every day, and this page reads them directly; the model does not change.")
    with b:
        box = panel("Values used for this facility", "Status: Literature = published value · Scenario = modelling choice · To verify = no published value yet")
        tab = pd.DataFrame([{"Topic": a_.topic, "Assumption": a_.label,
                             "Value used": "–" if P[k] is None else (f"{P[k] * 100:,.1f}%" if a_.pct else f"{P[k]:,.4g} {a_.unit}"),
                             "Source": (E.COUNTRY.get(site_country, {}).get(k, (None, "No published value loaded"))[1] if a_.topic == "Country" else a_.source),
                             "Status": "To verify" if P[k] is None else a_.status, "Client value": "yes" if k in st.session_state.ov else ""} for k, a_ in E.DEFAULTS.items()])
        box.dataframe(tab, hide_index=True, width="stretch", height=900)
