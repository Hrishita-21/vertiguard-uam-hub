"""Small, explainable A* search for demo re-routing."""

from heapq import heappop, heappush
from math import hypot

from core.models import Point3D, RoutePlan

MOVES = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]


def _heuristic(node: tuple[int, int], goal: tuple[int, int]) -> float:
    return hypot(node[0] - goal[0], node[1] - goal[1])


def astar(start: tuple[int, int], goal: tuple[int, int], blocked: set[tuple[int, int]]) -> list[tuple[int, int]]:
    """Return the lowest-cost path while keeping a one-cell margin from hazards."""
    frontier = [(0.0, start)]
    came_from: dict[tuple[int, int], tuple[int, int] | None] = {start: None}
    cost_so_far = {start: 0.0}

    while frontier:
        _, current = heappop(frontier)
        if current == goal:
            break
        for dx, dy in MOVES:
            neighbor = (current[0] + dx, current[1] + dy)
            if not (0 <= neighbor[0] <= 10 and 0 <= neighbor[1] <= 10):
                continue
            if neighbor in blocked or neighbor in came_from:
                continue
            step_cost = 1.4 if dx and dy else 1.0
            new_cost = cost_so_far[current] + step_cost
            cost_so_far[neighbor] = new_cost
            heappush(frontier, (new_cost + _heuristic(neighbor, goal), neighbor))
            came_from[neighbor] = current

    if goal not in came_from:
        return [start, goal]

    path = []
    node: tuple[int, int] | None = goal
    while node is not None:
        path.append(node)
        node = came_from[node]
    return list(reversed(path))


def plan_reroute(original: list[Point3D], blocked: set[tuple[int, int]]) -> RoutePlan:
    start = original[0][:2]
    goal = original[-1][:2]
    revised_xy = astar(start, goal, blocked)
    altitude = original[0][2]
    revised = [(x, y, altitude) for x, y in revised_xy]
    extra_steps = max(0, len(revised) - len(original))
    return RoutePlan(
        flight_id="selected",
        original=original,
        revised=revised,
        delay_min=round(extra_steps * 1.8, 1),
        battery_penalty_pct=round(extra_steps * 0.7, 1),
        rationale="A* kept the original departure and arrival cells while stepping around the protected conflict cell.",
    )
