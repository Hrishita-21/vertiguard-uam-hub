"""Simple domain objects for the VertiGuard demo."""

from dataclasses import dataclass
from typing import List, Tuple

Point3D = Tuple[int, int, int]


@dataclass
class Flight:
    flight_id: str
    vehicle: str
    origin: str
    destination: str
    status: str
    battery_pct: int
    eta_minutes: int
    path: List[Point3D]
    passenger_count: int
    route_name: str


@dataclass
class Conflict:
    flight_a: str
    flight_b: str
    horizontal_m: float
    vertical_m: float
    encounter_minute: int
    severity: str
    point: Tuple[float, float, float]


@dataclass
class RoutePlan:
    flight_id: str
    original: List[Point3D]
    revised: List[Point3D]
    delay_min: float
    battery_penalty_pct: float
    rationale: str


@dataclass
class RecoveryCase:
    case_id: str
    flight_id: str
    delay_min: int
    passengers: int
    destination: str
    disruption: str
    sla_eligible: bool
