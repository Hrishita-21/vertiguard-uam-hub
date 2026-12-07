"""VertiGuard — Enterprise Command & Control Fleet Management Hub for UAM."""

from __future__ import annotations

import streamlit as st
import plotly.graph_objects as go

from core.models import Flight
from data.demo_data import demo_flights, flights_frame, recovery_cases, regulation_documents
from engine.hazards import HORIZONTAL_BUFFER_M, VERTICAL_BUFFER_M, find_conflicts, health_summary
from engine.routing import plan_reroute
from recovery.assistant import RecoveryAssistant

st.set_page_config(
    page_title="VertiGuard | UAM Command Hub",
    page_icon="◉",
    layout="wide",
    initial_sidebar_state="expanded",
)


# -----------------------------
# Visual system
# -----------------------------

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');

:root {
  --ink: #edf5ff;
  --muted: #a5b8ce;
  --dim: #6f89a5;
  --line: rgba(190, 220, 255, 0.14);
  --panel: rgba(20, 36, 58, 0.84);
  --panel-2: rgba(11, 24, 42, 0.90);
  --blue: #4d8dff;
  --blue-bright: #79b5ff;
  --sky: #a9c9ee;
  --cream: #eef6ff;
  --green: #72d3ad;
  --amber: #edb25c;
}

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: radial-gradient(circle at 78% 8%, rgba(39, 95, 181, .28), transparent 30%), #08111f; color: var(--ink); }
.block-container { max-width: 1500px; padding: 2.2rem 3.3rem 4rem; }
[data-testid="stSidebar"] { background: linear-gradient(180deg, #0c1a2d 0%, #08111f 100%); border-right: 1px solid var(--line); }
[data-testid="stSidebar"] > div:first-child { padding: 2rem 1.25rem; }

.brand { display:flex; align-items:center; gap: 11px; margin: 0 0 2.4rem 0; }
.brand-mark { position:relative; width:34px; height:34px; border:1px solid rgba(183,220,255,.55); border-radius:11px; background:linear-gradient(145deg,#17427a,#0b1c31); box-shadow: 0 0 22px rgba(77,141,255,.25); }
.brand-mark:before { content:''; position:absolute; left:8px; top:16px; width:19px; height:1px; transform:rotate(-35deg); background:var(--blue-bright); }
.brand-mark:after { content:''; position:absolute; right:6px; top:8px; width:5px; height:5px; border-radius:50%; background:var(--cream); box-shadow:0 0 11px var(--blue-bright); }
.brand-name { font: 700 13px 'DM Sans',sans-serif; letter-spacing:.18em; color:var(--cream); }
.brand-sub { font: 10px 'DM Mono',monospace; color:var(--dim); letter-spacing:.1em; margin-top:3px; }

.eyebrow { color:var(--blue-bright); font:500 10px 'DM Mono',monospace; letter-spacing:.22em; text-transform:uppercase; }
.hero { display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:2rem; padding-bottom:1.5rem; border-bottom:1px solid var(--line); background-image: repeating-linear-gradient(135deg, transparent 0px, transparent 30px, rgba(255,255,255,.018) 31px, transparent 32px); }
.hero h1 { font:700 clamp(2.1rem, 4vw, 4rem) 'Playfair Display', Georgia, serif; letter-spacing:-.035em; line-height:1.02; margin:.55rem 0 .7rem; color:var(--cream); }
.hero p { color:var(--muted); max-width:680px; margin:0; font-size:15px; line-height:1.6; }
.live-badge { display:flex; align-items:center; gap:8px; padding:8px 12px; border:1px solid rgba(114,211,173,.34); color:#a8e9cf; border-radius:999px; font:500 10px 'DM Mono',monospace; letter-spacing:.1em; background:rgba(34,98,76,.15); }
.live-dot { width:7px; height:7px; background:var(--green); border-radius:50%; box-shadow:0 0 0 0 rgba(114,211,173,.5); animation:pulse 2.2s infinite; }
@keyframes pulse { 0% { box-shadow:0 0 0 0 rgba(114,211,173,.4); } 70% { box-shadow:0 0 0 7px rgba(114,211,173,0); } 100% { box-shadow:0 0 0 0 rgba(114,211,173,0); } }

.section-title { display:flex; align-items:baseline; justify-content:space-between; margin:2rem 0 .8rem; }
.section-title h2 { color:var(--cream); font-size:19px; letter-spacing:-.01em; margin:0; }
.section-title span { color:var(--dim); font:400 10px 'DM Mono',monospace; letter-spacing:.12em; text-transform:uppercase; }

.metric { min-height:125px; padding:17px 18px; border:1px solid var(--line); border-radius:15px; background:linear-gradient(145deg, rgba(25,51,82,.78), rgba(13,27,45,.8)); position:relative; overflow:hidden; }
.metric:after { content:''; position:absolute; right:-24px; top:-24px; width:90px; height:90px; border:1px solid rgba(77,141,255,.2); border-radius:50%; }
.metric-label { color:var(--muted); font:500 10px 'DM Mono',monospace; letter-spacing:.13em; text-transform:uppercase; }
.metric-value { color:var(--cream); font-size:31px; font-weight:600; letter-spacing:-.04em; margin-top:10px; }
.metric-note { color:var(--sky); font-size:11px; margin-top:2px; }
.metric-danger .metric-value { color:var(--blue-bright); }

.panel { background:var(--panel); border:1px solid var(--line); border-radius:17px; padding:18px; box-shadow: 0 18px 48px rgba(0,0,0,.12); }
.panel-dark { background:var(--panel-2); }
.panel-head { display:flex; justify-content:space-between; align-items:center; gap:12px; border-bottom:1px solid var(--line); padding-bottom:13px; margin-bottom:11px; }
.panel-head h3 { margin:0; font-size:14px; color:var(--cream); letter-spacing:.01em; }
.mono { font-family:'DM Mono',monospace; }
.small { color:var(--muted); font-size:12px; line-height:1.55; }

.signal { display:inline-flex; align-items:center; gap:6px; border:1px solid var(--line); border-radius:999px; padding:4px 8px; font:500 9px 'DM Mono',monospace; letter-spacing:.1em; }
.signal i { width:5px; height:5px; border-radius:50%; background:var(--sky); display:block; }
.signal-blue { color:#b9d9ff; border-color:rgba(77,141,255,.48); background:rgba(77,141,255,.14); } .signal-blue i { background:var(--blue-bright); }
.signal-green { color:#a8e9cf; border-color:rgba(114,211,173,.35); background:rgba(114,211,173,.08); } .signal-green i { background:var(--green); }
.signal-amber { color:#f6d297; border-color:rgba(237,178,92,.38); background:rgba(237,178,92,.08); } .signal-amber i { background:var(--amber); }

.alert-row { padding:12px 0; border-bottom:1px solid var(--line); }
.alert-row:last-child { border-bottom:0; }
.alert-top { display:flex; justify-content:space-between; align-items:center; margin-bottom:6px; }
.alert-name { color:var(--cream); font-weight:600; font-size:13px; }
.alert-copy { color:var(--muted); font-size:11px; line-height:1.45; }

.kicker { color:var(--dim); font:500 10px 'DM Mono',monospace; letter-spacing:.13em; text-transform:uppercase; }
.callout { border-left:2px solid var(--blue); padding:10px 12px; color:var(--muted); background:rgba(77,141,255,.09); font-size:12px; line-height:1.55; }
.source-card { background:rgba(255,255,255,.025); border:1px solid var(--line); border-radius:11px; padding:12px; margin-top:9px; }
.source-id { color:var(--blue-bright); font:500 10px 'DM Mono',monospace; letter-spacing:.08em; }
.source-title { color:var(--cream); font-size:12px; font-weight:600; margin:3px 0; }

.stButton > button { border-radius:10px; border:1px solid rgba(77,141,255,.68); color:var(--cream); background:linear-gradient(135deg,#245da8,#163767); font-weight:600; transition:all .2s ease; }
.stButton > button:hover { border-color:var(--blue-bright); box-shadow:0 0 18px rgba(77,141,255,.25); transform:translateY(-1px); }
.stSelectbox label, .stTextInput label, .stRadio label, .stSlider label { color:var(--muted) !important; font-size:12px !important; }
[data-baseweb="select"] > div { background-color:#11243d; border-color:var(--line); }
.stDataFrame { border:1px solid var(--line); border-radius:12px; overflow:hidden; }
[data-testid="stSidebarNav"] { display:none; }
footer { visibility:hidden; }
hr { border-color:var(--line); }
</style>
""",
    unsafe_allow_html=True,
)


@st.cache_data
def load_fixtures():
    flights = demo_flights()
    cases = recovery_cases()
    regulations = regulation_documents()
    return flights, cases, regulations


@st.cache_resource
def load_assistant():
    return RecoveryAssistant(regulation_documents())


flights, cases, regulations = load_fixtures()
conflicts = find_conflicts(flights)
health = health_summary(flights, conflicts)
assistant = load_assistant()

if "applied_routes" not in st.session_state:
    st.session_state.applied_routes = {}


def chip(label: str, tone: str = "green") -> str:
    return f'<span class="signal signal-{tone}"><i></i>{label}</span>'


def page_header(title: str, subtitle: str, kicker: str = "VERTIGUARD / OPS 04D"):
    st.markdown(
        f'''<div class="hero"><div><div class="eyebrow">{kicker}</div><h1>{title}</h1><p>{subtitle}</p></div><div class="live-badge"><span class="live-dot"></span> TELEMETRY ONLINE</div></div>''',
        unsafe_allow_html=True,
    )


def section(title: str, note: str = ""):
    st.markdown(f'<div class="section-title"><h2>{title}</h2><span>{note}</span></div>', unsafe_allow_html=True)


def metric(label: str, value: str, note: str, danger: bool = False):
    cls = "metric metric-danger" if danger else "metric"
    st.markdown(f'<div class="{cls}"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>', unsafe_allow_html=True)


def plot_layout(height: int = 450):
    return dict(
        height=height,
        margin=dict(l=0, r=0, t=8, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans", color="#a5b8ce"),
        legend=dict(bgcolor="rgba(8,17,31,.78)", bordercolor="rgba(190,220,255,.14)", borderwidth=1, font=dict(size=10)),
    )


def airspace_figure(selected_id: str | None = None, reroute: list[tuple[int, int, int]] | None = None):
    fig = go.Figure()
    colors = {"CONFLICT": "#79b5ff", "WATCH": "#edb25c", "LOW BATTERY": "#8faed1", "ON COURSE": "#72d3ad"}
    for flight in flights:
        path = st.session_state.applied_routes.get(flight.flight_id, flight.path) if reroute is None else (reroute if flight.flight_id == selected_id else flight.path)
        fig.add_trace(go.Scatter3d(
            x=[point[0] for point in path], y=[point[1] for point in path], z=[point[2] for point in path],
            mode="lines+markers", name=flight.flight_id,
            line=dict(color=colors.get(flight.status, "#a9c9ee"), width=6 if flight.flight_id == selected_id else 3),
            marker=dict(size=4, color=colors.get(flight.status, "#a9c9ee")),
            hovertemplate=f"<b>{flight.flight_id}</b><br>x %{{x}} · y %{{y}} · alt %{{z}}m<extra>{flight.status}</extra>",
            opacity=1 if flight.flight_id == selected_id else .75,
        ))
    for conflict in conflicts:
        fig.add_trace(go.Scatter3d(
            x=[conflict.point[0]], y=[conflict.point[1]], z=[conflict.point[2]],
            mode="markers", name="Conflict zone" if conflict == conflicts[0] else None,
            showlegend=conflict == conflicts[0],
            marker=dict(size=12, color="#79b5ff", symbol="diamond", line=dict(color="#dcecff", width=1)),
            hovertemplate=f"<b>{conflict.flight_a} × {conflict.flight_b}</b><br>{conflict.horizontal_m}m horizontal · {conflict.vertical_m}m vertical<extra>{conflict.severity}</extra>",
        ))
    fig.update_layout(
        **plot_layout(470),
        scene=dict(
            bgcolor="rgba(0,0,0,0)",
            xaxis=dict(title="East / grid", showbackground=False, gridcolor="rgba(255,255,255,.08)", zerolinecolor="rgba(255,255,255,.1)"),
            yaxis=dict(title="North / grid", showbackground=False, gridcolor="rgba(255,255,255,.08)", zerolinecolor="rgba(255,255,255,.1)"),
            zaxis=dict(title="Altitude (m)", showbackground=False, gridcolor="rgba(255,255,255,.08)", zerolinecolor="rgba(255,255,255,.1)"),
            camera=dict(eye=dict(x=1.55, y=1.45, z=1.05)),
        ),
        title=dict(text="4D airspace · horizontal grid units = 250 m", x=.02, y=.98, font=dict(size=11, color="#a5b8ce")),
    )
    return fig


def route_figure(plan):
    fig = go.Figure()
    for points, name, color, dash in [(plan.original, "Original route", "#587394", "dot"), (plan.revised, "A* revised route", "#79b5ff", "solid")]:
        fig.add_trace(go.Scatter(x=[p[0] for p in points], y=[p[1] for p in points], mode="lines+markers", name=name, line=dict(color=color, width=4, dash=dash), marker=dict(size=8, color=color)))
    for conflict in conflicts:
        fig.add_trace(go.Scatter(x=[conflict.point[0]], y=[conflict.point[1]], mode="markers", name="Protected zone", marker=dict(size=19, color="rgba(77,141,255,.20)", line=dict(color="#79b5ff", width=2)), showlegend=conflict == conflicts[0]))
    fig.update_layout(**plot_layout(350), xaxis=dict(title="East / grid", range=[-1, 11], gridcolor="rgba(255,255,255,.08)"), yaxis=dict(title="North / grid", range=[-1, 11], gridcolor="rgba(255,255,255,.08)", scaleanchor="x", scaleratio=1), title=dict(text="Route decision · conflict-aware path search", x=.02, y=.98, font=dict(size=11, color="#a5b8ce")))
    return fig


# -----------------------------
# Sidebar navigation
# -----------------------------

with st.sidebar:
    st.markdown('<div class="brand"><div class="brand-mark"></div><div><div class="brand-name">VERTIGUARD</div><div class="brand-sub">OPS / COMMAND HUB</div></div></div>', unsafe_allow_html=True)
    st.markdown('<div class="kicker" style="margin-bottom:10px;">Workspace</div>', unsafe_allow_html=True)
    page = st.radio("Navigate", ["Command center", "Flight operations", "Recovery lab", "Architecture"], label_visibility="collapsed")
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="kicker">Airspace posture</div>', unsafe_allow_html=True)
    st.markdown(f'<div style="margin:11px 0 5px;">{chip("PROTECTED ZONE ACTIVE", "blue")}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="small">{health["active"]} active vehicles · {health["conflicts"]} conflict zones · buffers locked at {HORIZONTAL_BUFFER_M}m / {VERTICAL_BUFFER_M}m</div>', unsafe_allow_html=True)
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown('<div class="kicker">Data mode</div>', unsafe_allow_html=True)
    st.markdown(f'<div style="margin-top:10px;">{chip("DEMO DATA", "amber")}</div>', unsafe_allow_html=True)
    st.caption("Telemetry is simulated for demonstration. No live aircraft, passenger, or dispatch action is connected.")


# -----------------------------
# Pages
# -----------------------------

if page == "Command center":
    page_header("Safety margins, before schedules.", "A calm operating layer for dense urban skies — see the fleet, understand the risk, and attach a reason to every decision.")
    cols = st.columns(4)
    with cols[0]: metric("Active fleet", f"{health['active']:02d} / 14", "demo vehicles in sector")
    with cols[1]: metric("Safety events", f"{health['conflicts']:02d}", "buffer breach requires review", danger=True)
    with cols[2]: metric("Fleet battery", f"{health['avg_battery']}%", "weighted live average")
    with cols[3]: metric("On course", f"{health['on_course']}%", "within planned corridor")

    section("Airspace at a glance", "3D / TELEMETRY VIEW")
    left, right = st.columns([1.65, .72], gap="large")
    with left:
        st.markdown('<div class="panel panel-dark">', unsafe_allow_html=True)
        st.plotly_chart(airspace_figure(), use_container_width=True, config={"displayModeBar": False})
        st.markdown(f'<div class="callout"><b>Physics-informed watch:</b> the blue diamond marks a pairwise separation breach. The engine checks same-time waypoints with a {HORIZONTAL_BUFFER_M}m horizontal and {VERTICAL_BUFFER_M}m vertical buffer.</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown('<div class="panel-head"><h3>Alert feed</h3><span class="signal signal-blue"><i></i>REVIEW</span></div>', unsafe_allow_html=True)
        for conflict in conflicts:
            st.markdown(f'<div class="alert-row"><div class="alert-top"><span class="alert-name">{conflict.flight_a} × {conflict.flight_b}</span>{chip(conflict.severity, "blue")}</div><div class="alert-copy">{conflict.horizontal_m}m horizontal · {conflict.vertical_m}m vertical<br>Projected encounter T+{conflict.encounter_minute:02d} min</div></div>', unsafe_allow_html=True)
        st.markdown('<br>', unsafe_allow_html=True)
        st.markdown('<div class="kicker">Next best action</div><div class="small" style="margin-top:8px;">Open Flight operations to compare a protected A* route before the dispatcher applies the demo decision.</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    section("Operational pulse", "LAST 15 MINUTES")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f'<div class="panel"><div class="kicker">Dispatch health</div><div style="font-size:24px;color:var(--green);margin:9px 0 3px;">98.4%</div><div class="small">Telemetry ingest · nominal</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="panel"><div class="kicker">Average delay</div><div style="font-size:24px;color:var(--cream);margin:9px 0 3px;">+6.8 min</div><div class="small">Across active demo routes</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="panel"><div class="kicker">Recovery queue</div><div style="font-size:24px;color:var(--amber);margin:9px 0 3px;">03 cases</div><div class="small">Two cases currently SLA-eligible</div></div>', unsafe_allow_html=True)

elif page == "Flight operations":
    page_header("Reroute with the reason attached.", "Select a flight, see the conflict-aware path, and surface the operational trade-off before a dispatcher applies a simulated reroute.", "VERTIGUARD / FLIGHT OPS")
    selected_id = st.selectbox("Flight under review", [f.flight_id for f in flights], index=0)
    selected = next(f for f in flights if f.flight_id == selected_id)
    related = [c for c in conflicts if selected_id in (c.flight_a, c.flight_b)]
    blocked = {(round(c.point[0]), round(c.point[1])) for c in related}
    plan = plan_reroute(selected.path, blocked)
    plan.flight_id = selected_id

    c1, c2, c3, c4 = st.columns(4)
    with c1: metric("Selected vehicle", selected.vehicle, selected.status)
    with c2: metric("Battery", f"{selected.battery_pct}%", f"{selected.passenger_count} passengers")
    with c3: metric("Current ETA", f"T+{selected.eta_minutes}m", selected.destination)
    with c4: metric("A* impact", f"+{plan.delay_min}m", f"battery +{plan.battery_penalty_pct}%", danger=plan.delay_min > 0)

    section("Decision comparison", "BEFORE / AFTER")
    left, right = st.columns([1.35, .85], gap="large")
    with left:
        st.markdown('<div class="panel panel-dark">', unsafe_allow_html=True)
        st.plotly_chart(route_figure(plan), use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)
    with right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown('<div class="panel-head"><h3>Route recommendation</h3>' + chip("SIMULATED", "amber") + '</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="callout">{plan.rationale}</div><br>', unsafe_allow_html=True)
        st.markdown(f'<div class="kicker">Decision fields</div><div class="small" style="margin-top:9px;line-height:2;">Delay estimate <b style="color:var(--cream);float:right;">+{plan.delay_min} min</b><br>Battery penalty <b style="color:var(--cream);float:right;">+{plan.battery_penalty_pct}%</b><br>Protected cells <b style="color:var(--blue-bright);float:right;">{len(blocked):02d}</b></div>', unsafe_allow_html=True)
        st.markdown('<br>', unsafe_allow_html=True)
        if st.button(f"Apply demo reroute · {selected_id}", use_container_width=True):
            st.session_state.applied_routes[selected_id] = plan.revised
            st.success("Demo route applied locally. No live dispatch command was sent.")
        st.markdown('<div class="small" style="margin-top:10px;">The action updates this browser session only and is intentionally not connected to an aircraft system.</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    section("Fleet workspace", "PANDAS / DEMO DATA")
    df = flights_frame(flights)
    search = st.text_input("Search fleet", placeholder="Try VG-104, conflict, or North Loop")
    if search:
        mask = df.astype(str).apply(lambda column: column.str.contains(search, case=False, na=False)).any(axis=1)
        df = df[mask]
    st.dataframe(df, use_container_width=True, hide_index=True, column_config={"Battery": st.column_config.ProgressColumn("Battery", min_value=0, max_value=100, format="%d%%")})

elif page == "Recovery lab":
    page_header("Recovery, grounded in policy.", "A small agentic workflow: retrieve the relevant aviation rule, explain the decision, and prepare a targeted passenger-care action — all marked simulated.", "VERTIGUARD / RECOVERY LAB")
    case_id = st.selectbox("Disruption case", [case.case_id for case in cases])
    case = next(item for item in cases if item.case_id == case_id)
    result = assistant.recommend(case)

    c1, c2, c3 = st.columns(3)
    with c1: metric("Delay", f"{case.delay_min}m", case.disruption, danger=case.delay_min >= 30)
    with c2: metric("Passenger group", f"{case.passengers:02d}", f"destination {case.destination}")
    with c3: metric("SLA posture", "ELIGIBLE" if result["eligible"] else "MONITOR", result["index_status"], danger=result["eligible"])

    left, right = st.columns([1, 1], gap="large")
    with left:
        section("Recommendation", "AGENT OUTPUT")
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown(f'<div class="panel-head"><h3>Passenger care packet</h3>{chip("SIMULATED", "amber")}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="kicker">Policy conclusion</div><div style="font-size:20px;color:var(--cream);margin:7px 0 15px;">{result["compensation"]}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="small">Ground transport action</div><div style="font-size:16px;color:var(--sky);margin:4px 0 13px;">{result["voucher"]}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="callout"><b>Next step:</b> {result["action"]}. This demo prepares an action summary; it does not issue a voucher or contact a passenger.</div>', unsafe_allow_html=True)
        st.markdown('<br>', unsafe_allow_html=True)
        if st.button("Prepare simulated recovery packet", use_container_width=True):
            st.success(f"Packet {case.case_id} prepared locally for operator review.")
        st.markdown('</div>', unsafe_allow_html=True)
    with right:
        section("Retrieved evidence", "LANGCHAIN / FAISS")
        st.markdown(f'<div class="small">Query: <span style="color:var(--sky);">{case.disruption.lower()} · {case.delay_min} minutes · ground transport · passenger care</span></div>', unsafe_allow_html=True)
        for source in result["sources"]:
            st.markdown(f'<div class="source-card"><div class="source-id">{source["id"]}</div><div class="source-title">{source["title"]}</div><div class="small">{source["text"]}</div></div>', unsafe_allow_html=True)

elif page == "Architecture":
    page_header("The system, made explainable.", "A compact architecture you can walk through in an interview: deterministic fixtures in, safety signal out, with every module owning one clear decision.", "VERTIGUARD / SYSTEM NOTES")
    section("Stack signal", "NO HIDDEN SERVICES")
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    stack_cols = st.columns(8)
    for col, label in zip(stack_cols, ["Python", "Streamlit", "SciPy", "A*", "Plotly", "Pandas", "LangChain", "FAISS"]):
        with col:
            st.markdown(f'<div style="text-align:center;padding:10px 3px;border-right:1px solid var(--line);"><div style="color:var(--sky);font:500 12px DM Mono,monospace;">{label}</div></div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    section("Decision pipeline", "FROM TELEMETRY TO ACTION")
    modules = [
        ("01", "Demo telemetry", "`data/demo_data.py` keeps a tiny, deterministic fixture set so the interviewer can reproduce every screen without credentials or live aircraft.", "Pandas"),
        ("02", "Safety engine", f"`engine/hazards.py` compares same-time waypoints with SciPy. A conflict is raised when horizontal separation is ≤ {HORIZONTAL_BUFFER_M}m and vertical separation is ≤ {VERTICAL_BUFFER_M}m.", "SciPy"),
        ("03", "Reroute solver", "`engine/routing.py` uses a compact A* search over an 11 × 11 grid, avoids protected cells, and reports the extra path cost as delay and battery penalty.", "A*"),
        ("04", "Recovery assistant", "`recovery/assistant.py` wraps regulation text as LangChain Documents and indexes compact vectors in FAISS, then maps the retrieved policy to a simulated care packet.", "LangChain + FAISS"),
    ]
    for number, title, copy, badge in modules:
        st.markdown(f'<div class="panel" style="margin:0 0 10px;display:flex;gap:18px;align-items:flex-start;"><div style="font:500 11px DM Mono,monospace;color:var(--blue-bright);padding-top:3px;">{number}</div><div style="flex:1;"><div style="display:flex;justify-content:space-between;gap:20px;"><h3 style="margin:0;color:var(--cream);font-size:15px;">{title}</h3>{chip(badge, "green")}</div><div class="small" style="margin-top:6px;">{copy}</div></div></div>', unsafe_allow_html=True)

    st.markdown('<div class="callout" style="margin-top:25px;"><b>Interview framing:</b> the demo favors transparent decisions over production-scale infrastructure. The same boundaries are where a real version would plug in live telemetry, a persistent policy store, authentication, and an approved dispatch API.</div>', unsafe_allow_html=True)
