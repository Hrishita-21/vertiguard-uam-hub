from core.models import RecoveryCase
from data.demo_data import demo_flights, regulation_documents
from engine.hazards import find_conflicts
from engine.routing import astar
from recovery.assistant import RecoveryAssistant


def test_demo_flights_include_a_buffer_breach():
    conflicts = find_conflicts(demo_flights())
    assert conflicts
    assert conflicts[0].horizontal_m <= 500
    assert conflicts[0].vertical_m <= 100


def test_astar_avoids_blocked_cell():
    path = astar((1, 1), (5, 5), {(3, 3)})
    assert (3, 3) not in path
    assert path[0] == (1, 1)
    assert path[-1] == (5, 5)


def test_recovery_requires_delay_threshold():
    assistant = RecoveryAssistant(regulation_documents())
    eligible = assistant.recommend(RecoveryCase("RC-1", "VG-104", 46, 3, "IND-04", "Airspace hold", True))
    ineligible = assistant.recommend(RecoveryCase("RC-2", "VG-208", 18, 2, "IND-07", "Weather slowdown", False))
    assert eligible["eligible"] is True
    assert ineligible["eligible"] is False
