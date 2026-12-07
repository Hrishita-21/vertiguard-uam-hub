# VertiGuard implementation plan

## Product scope

VertiGuard is an interview-ready UAM command-and-control demo: a single Streamlit application that turns clearly labeled demo fleet data into a live operations view, 4D separation alerts, explainable A* rerouting, and a policy-grounded disruption recovery lab.

The requested stack stays intact: Python, Streamlit, SciPy, A* Algorithm, LangChain, FAISS, Plotly, and Pandas. Backend modules are intentionally short and readable, with one main responsibility per file and comments only where they help an interviewer follow the algorithm.

## Architecture

- `app.py`: Streamlit shell, layout, navigation, metrics, plots, and interaction state.
- `data/demo_data.py`: small deterministic fixture set for flights, waypoints, regulations, and disruption cases. Every UI surface labels it as demo data.
- `core/models.py`: plain dataclasses for flights, conflicts, route plans, and recovery cases.
- `engine/hazards.py`: SciPy-powered pairwise 3D distance checks using the 500 m horizontal and 100 m vertical buffers.
- `engine/routing.py`: compact, explainable A* grid search that avoids conflict cells and returns waypoints plus delay/battery estimates.
- `recovery/assistant.py`: LangChain `Document` objects plus a FAISS index when available, with a deterministic lexical fallback so the demo remains runnable in a fresh environment.
- `tests/`: focused tests for hazard thresholds, A* route output, and recovery eligibility.
- `public/manus-routes.json`: route manifest for the managed preview.

## Design direction

### Design movement

**Editorial command-center minimalism**: the visual discipline of a premium aviation operations room, softened with magazine-like typography, generous negative space, and restrained glass surfaces.

### Core principles

1. **Scan before reading** — safety status and active risk sit in the first viewport, using strong number hierarchy and clear severity chips.
2. **Precision with calm** — deep navy-blue surfaces create authority while icy-blue panels and quiet borders preserve approachability.
3. **Explain every decision** — routes, safety thresholds, retrieval sources, and simulated actions are visible instead of hidden behind opaque automation.
4. **Motion means meaning** — pulse and transitions are reserved for live/risk states, not decoration.

### Color philosophy

The palette uses near-black midnight blue for depth, electric azure for action, mist blue for secondary emphasis, and cool ice for readable surfaces. Blue is not used as generic decoration everywhere: saturated azure means active safety attention, while muted sky and ice carry normal information. The signature brand color is **Azure Signal `#4D8DFF`**.

### Layout paradigm

A left navigation rail anchors the experience like a dispatch console. The main canvas uses an asymmetric split: a wide operational stage for the airspace visual and a narrow watchlist rail for alert density. Lower sections become horizontal workbenches for fleet, route comparison, and recovery actions rather than a generic centered card grid.

### Signature elements

- A thin **flight-path hairline** motif: fine diagonal rules and dotted route traces appear behind plots and section headers.
- **Signal chips**: compact uppercase labels with a small status dot, used for LIVE, WATCH, BLOCKED, and SIMULATED states.
- **Midnight glass panels**: deep translucent navy surfaces with one bright azure edge highlight, used sparingly for command actions and the brand mark.

### Interaction philosophy

Every control should answer “what changes if I touch this?” The flight selector updates the route comparison, reroute action explains its effect before applying it, and recovery recommendations always show the policy excerpt plus the simulated downstream action.

### Animation

Use 180–260 ms ease-out transitions for tabs, buttons, and hover borders. The LIVE indicator uses a subtle two-step pulse; alert rows may glow once on refresh but never loop aggressively. Plotly animations are avoided so data remains legible in an interview walkthrough.

### Typography

Use `Inter`/system sans for metrics and controls, with a serif editorial accent (`Georgia`) for the VertiGuard wordmark and large section eyebrow. H1 is compact and high-contrast; numeric metrics are tabular and oversized; body copy stays short, 13–15 px, with generous line height.

### Brand essence

**One-line positioning:** A calm, explainable flight-operations layer for dense urban skies.

**Personality:** precise, composed, protective.

**Brand voice:** direct, operational, quietly confident. Example lines: “Safety margins, before schedules.” and “Reroute with the reason attached.”

### Wordmark and logo

The mark is a small orbit-ring monogram: a rounded square containing a diagonal route line and a single signal dot. The wordmark pairs uppercase `VERTIGUARD` with a tiny `OPS / 04D` annotation to suggest a real operations product without imitating a generic dashboard logo.

## Serving and packaging

The app listens on `0.0.0.0:$PORT` with port 3000 by default. The Dockerfile installs `requirements.txt` and starts Streamlit. No database is required: the fixture data is deterministic and local, which keeps the interview demo easy to run and explain.
