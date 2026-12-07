"""Deterministic demo fixtures. Nothing here represents live aircraft data."""

from typing import List

import pandas as pd

from core.models import Flight, RecoveryCase


def demo_flights() -> List[Flight]:
    return [
        Flight(
            "VG-104", "Aster M2", "IND-01", "IND-04", "CONFLICT", 64, 8,
            [(1, 1, 160), (3, 3, 160), (5, 5, 160), (7, 7, 160)], 3, "North Loop"
        ),
        Flight(
            "VG-208", "Kite X4", "IND-03", "IND-07", "WATCH", 71, 11,
            [(1, 7, 120), (3, 5, 120), (5, 3, 120), (7, 1, 120)], 2, "South Cross"
        ),
        Flight(
            "VG-312", "Aster M2", "IND-05", "IND-02", "ON COURSE", 88, 6,
            [(1, 2, 240), (3, 3, 240), (5, 4, 240), (7, 5, 240)], 4, "East Spine"
        ),
        Flight(
            "VG-417", "Lumen S1", "IND-08", "IND-06", "ON COURSE", 52, 15,
            [(8, 1, 180), (7, 3, 180), (6, 5, 180), (5, 7, 180)], 1, "Harbor Arc"
        ),
        Flight(
            "VG-509", "Kite X4", "IND-02", "IND-09", "LOW BATTERY", 29, 19,
            [(0, 5, 110), (2, 6, 110), (4, 7, 110), (6, 8, 110)], 2, "West Rise"
        ),
    ]


def flights_frame(flights: List[Flight]) -> pd.DataFrame:
    rows = []
    for flight in flights:
        rows.append(
            {
                "Flight": flight.flight_id,
                "Vehicle": flight.vehicle,
                "Route": flight.route_name,
                "Origin": flight.origin,
                "Destination": flight.destination,
                "Status": flight.status,
                "Battery": flight.battery_pct,
                "ETA (min)": flight.eta_minutes,
                "Passengers": flight.passenger_count,
            }
        )
    return pd.DataFrame(rows)


def recovery_cases() -> List[RecoveryCase]:
    return [
        RecoveryCase("RC-801", "VG-104", 46, 3, "IND-04", "Airspace hold", True),
        RecoveryCase("RC-802", "VG-208", 18, 2, "IND-07", "Weather slowdown", False),
        RecoveryCase("RC-803", "VG-509", 74, 2, "IND-09", "Battery swap delay", True),
    ]


def regulation_documents() -> list[dict[str, str]]:
    return [
        {
            "id": "OPS-14",
            "title": "Urban Air Mobility Passenger Care",
            "text": "When an operational disruption exceeds 30 minutes, the operator should offer a passenger care remedy. The remedy may be a fare credit or a ground transport voucher when the disruption affects the final-mile arrival.",
        },
        {
            "id": "OPS-22",
            "title": "Safety Hold and Re-dispatch",
            "text": "A safety hold takes precedence over schedule adherence. Dispatch may re-route the vehicle around the protected zone, record the delay cause, and release the new waypoint sequence after a safety review.",
        },
        {
            "id": "OPS-31",
            "title": "Ground Transport Churn Mitigation",
            "text": "For eligible disruptions, a targeted taxi voucher can be prepared for the affected passenger group. The voucher is a proposed action until an authorized operator confirms it.",
        },
    ]
