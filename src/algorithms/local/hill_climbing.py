"""Hill climbing search."""

from __future__ import annotations

from typing import Callable, Iterable, List, Tuple, Dict


def hill_climbing_trace(initial: List[int], neighbors_fn: Callable[[List[int]], Iterable[List[int]]], score_fn: Callable[[List[int]], float]) -> Tuple[List[int], List[Dict[str, object]]]:
    steps: List[Dict[str, object]] = []
    current = initial[:]
    while True:
        cur_score = score_fn(current)
        best = current
        best_score = cur_score
        improved = False
        for neighbor in neighbors_fn(current):
            score = score_fn(neighbor)
            if score < best_score:
                best = neighbor
                best_score = score
                improved = True
        steps.append(
            {
                "state": current[:],
                "score": cur_score,
                "best_score": best_score,
                "improved": improved,
                "next_state": best[:],
            }
        )
        if not improved:
            return current, steps
        current = best
__all__ = ["hill_climbing_trace"]
