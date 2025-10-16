"""Recursive AND-OR tree search."""

from __future__ import annotations

from typing import Any, Optional, Tuple


def recursive_and_or_search(state: Any, problem, path: Tuple = ()) -> Optional[Any]:
    if problem.is_goal(state):
        return "Goal"
    if state in path:
        return None
    for action, results in problem.successors(state):
        plans = []
        feasible = True
        for result_state in results:
            plan = recursive_and_or_search(result_state, problem, path + (state,))
            if plan is None:
                feasible = False
                break
            plans.append(plan)
        if feasible:
            return (action, plans)
    return None


__all__ = ["recursive_and_or_search"]
