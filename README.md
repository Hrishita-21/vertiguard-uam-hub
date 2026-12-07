# VertiGuard — Enterprise Command & Control Fleet Management Hub for UAM

VertiGuard is a polished Streamlit demo for urban air-mobility operations. It models a small fleet, checks 3D separation buffers, proposes an A* reroute, and uses policy retrieval to prepare a simulated passenger-care packet.

> **Important:** all fleet, passenger, and regulation data in this repository is demo data. The buttons do not contact an aircraft, passenger, voucher provider, or dispatch system.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open `http://localhost:8501`. The managed preview uses port 3000 automatically.

## What to show in an interview

Start on **Command center** to explain the operational view. The blue diamond is a safety-buffer breach found by `engine/hazards.py`, not a manually drawn alert. Open **Flight operations** to select `VG-104` and compare the original path with the protected A* path; the right panel turns the additional path length into a delay and battery penalty. Open **Recovery lab** to show the policy excerpt, eligibility decision, and simulated voucher action. **Architecture** provides a compact walkthrough of every module.

## Backend map

| Module | Responsibility | Easy explanation |
| --- | --- | --- |
| `data/demo_data.py` | Deterministic fixtures | Keeps the demo reproducible without credentials or live telemetry. |
| `engine/hazards.py` | 3D safety check | SciPy measures horizontal distance; a simple vertical difference completes the 3D rule. |
| `engine/routing.py` | Rerouting | A* explores nearby grid cells, avoids protected cells, and returns the cheapest available path. |
| `recovery/assistant.py` | Policy retrieval | LangChain holds regulation documents; FAISS finds the closest matching policy text for the case. |
| `app.py` | UI and orchestration | Streamlit connects the decisions to the dashboards and clearly marks simulated actions. |

## Safety model

One grid unit represents 250 m. The hazard engine compares same-time waypoints and raises a conflict when horizontal separation is at most **500 m** and vertical separation is at most **100 m**. This keeps the model small enough to explain while preserving the core operational idea.

## Future production seams

A real deployment could replace `data/demo_data.py` with a telemetry adapter, persist route and recovery decisions, add authenticated operator roles, and connect the final action packet to an approved dispatch or passenger-care API. The demo intentionally keeps those boundaries visible instead of hiding them behind infrastructure.
