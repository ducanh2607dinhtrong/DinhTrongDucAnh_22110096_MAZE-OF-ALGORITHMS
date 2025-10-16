"""Belief-state breadth-first search."""

from __future__ import annotations

from collections import deque
from typing import Any, Callable, Dict, Iterable, List, Optional, Set, Tuple


def belief_state_breadth_first_search(initial_belief: Iterable[Any], is_goal_belief: Callable[[Set[Any]], bool], expand_belief: Callable[[Set[Any]], Iterable[Tuple[Any, Set[Any]]]]) -> Optional[List[Any]]:
    start_belief = frozenset(initial_belief)
    frontier = deque([start_belief])
    parents: Dict[frozenset, Tuple[Optional[frozenset], Optional[Any]]] = {start_belief: (None, None)}
    visited: Set[frozenset] = {start_belief}
    while frontier:
        belief = frontier.popleft()
        concrete = set(belief)
        if is_goal_belief(concrete):
            actions: List[Any] = []
            cursor = belief
            while parents[cursor][0] is not None:
                prev, act = parents[cursor]
                actions.append(act)
                cursor = prev  # type: ignore[assignment]
            actions.reverse()
            return actions
        for action, next_belief in expand_belief(concrete):
            key = frozenset(next_belief)
            if key not in visited:
                visited.add(key)
                parents[key] = (belief, action)
                frontier.append(key)
    return None


belief_bfs = belief_state_breadth_first_search

__all__ = ["belief_state_breadth_first_search", "belief_bfs"]
