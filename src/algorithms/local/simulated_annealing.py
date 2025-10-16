"""Simulated annealing search."""

from __future__ import annotations

import math
import random
from typing import Callable, Dict, Iterable, List, Tuple


def simulated_annealing_trace(initial: List[int], neighbors_fn: Callable[[List[int]], Iterable[List[int]]], score_fn: Callable[[List[int]], float], schedule_fn: Callable[[int], float], max_steps: int = 10000) -> Tuple[List[int], List[Dict[str, object]]]:
    steps: List[Dict[str, object]] = []
    current = initial[:]
    time_step = 0
    while time_step < max_steps:
        temperature = schedule_fn(time_step)
        current_score = score_fn(current)
        if temperature <= 1e-6:
            steps.append(
                {
                    "state": current[:],
                    "score": current_score,
                    "temperature": temperature,
                    "candidate": current[:],
                    "candidate_score": current_score,
                    "delta": 0.0,
                    "accepted": False,
                    "acceptance_probability": 0.0,
                    "stopping_reason": "temperature",
                }
            )
            return current, steps
        neighbors = list(neighbors_fn(current))
        if not neighbors:
            steps.append(
                {
                    "state": current[:],
                    "score": current_score,
                    "temperature": temperature,
                    "candidate": current[:],
                    "candidate_score": current_score,
                    "delta": 0.0,
                    "accepted": False,
                    "acceptance_probability": 0.0,
                    "stopping_reason": "no_neighbors",
                }
            )
            return current, steps
        candidate = random.choice(neighbors)
        candidate_score = score_fn(candidate)
        delta = candidate_score - current_score
        acceptance_probability = 1.0 if delta < 0 else math.exp(-delta / max(temperature, 1e-12))
        accepted = delta < 0 or random.random() < acceptance_probability
        steps.append(
            {
                "state": current[:],
                "score": current_score,
                "temperature": temperature,
                "candidate": candidate[:],
                "candidate_score": candidate_score,
                "delta": delta,
                "accepted": accepted,
                "acceptance_probability": acceptance_probability,
            }
        )
        if accepted:
            current = candidate
        time_step += 1
    steps.append(
        {
            "state": current[:],
            "score": score_fn(current),
            "temperature": schedule_fn(time_step),
            "candidate": current[:],
            "candidate_score": score_fn(current),
            "delta": 0.0,
            "accepted": False,
            "acceptance_probability": 0.0,
            "stopping_reason": "max_steps",
        }
    )
    return current, steps
__all__ = ["simulated_annealing_trace"]
