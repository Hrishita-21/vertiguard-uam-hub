"""Physics-informed safety checks for the demo airspace."""

from itertools import combinations
from typing import Iterable

import numpy as np
from scipy.spatial.distance import euclidean

from core.models import Conflict, Flight

HORIZONTAL_BUFFER_M = 500
VERTICAL_BUFFER_M = 100
GRID_UNIT_M = 250


def _horizontal_m(a: tuple[int, int, int], b: tuple[int, int, int]) -> float:
    return euclidean(np.array(a[:2]) * GRID_UNIT_M, np.array(b[:2]) * GRID_UNIT_M)


def find_conflicts(flights: Iterable[Flight]) -> list[Conflict]:
    """Compare same-time waypoints and keep one nearest breach per flight pair."""
    conflicts: list[Conflict] = []
    for flight_a, flight_b in combinations(flights, 2):
        pair_conflicts: list[Conflict] = []
        for minute, (point_a, point_b) in enumerate(zip(flight_a.path, flight_b.path), start=1):
            horizontal = _horizontal_m(point_a, point_b)
            vertical = abs(point_a[2] - point_b[2])
            if horizontal <= HORIZONTAL_BUFFER_M and vertical <= VERTICAL_BUFFER_M:
                severity = "CRITICAL" if horizontal < 300 and vertical < 60 else "HIGH"
                midpoint = (
                    (point_a[0] + point_b[0]) / 2,
                    (point_a[1] + point_b[1]) / 2,
                    (point_a[2] + point_b[2]) / 2,
                )
                pair_conflicts.append(
                    Conflict(
                        flight_a.flight_id,
                        flight_b.flight_id,
                        round(horizontal),
                        vertical,
                        minute,
                        severity,
                        midpoint,
                    )
                )
        if pair_conflicts:
            conflicts.append(min(pair_conflicts, key=lambda item: (item.horizontal_m, item.vertical_m)))
    return conflicts


def health_summary(flights: Iterable[Flight], conflicts: list[Conflict]) -> dict[str, float]:
    flights = list(flights)
    return {
        "fleet": len(flights),
        "active": sum(f.status != "LANDED" for f in flights),
        "avg_battery": round(sum(f.battery_pct for f in flights) / len(flights)),
        "conflicts": len(conflicts),
        "on_course": round(sum(f.status == "ON COURSE" for f in flights) / len(flights) * 100),
    }
