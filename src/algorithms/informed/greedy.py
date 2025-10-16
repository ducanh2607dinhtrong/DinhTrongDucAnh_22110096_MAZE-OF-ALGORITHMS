"""Greedy best-first search."""

from __future__ import annotations

from heapq import heappush, heappop
from typing import List

from core import Node, Problem

from ..uninformed._common import format_result


def greedy_best_first_search(problem: Problem, *, trace: bool = False):
    start = Node(problem.initial_state(), None, None, 0.0, 0)
    heap: List = []
    counter = 0
    heappush(heap, (problem.heuristic(start.state), counter, start))
    counter += 1
    seen = set()
    expanded = 0
    order: List = []
    while heap:
        _, _, node = heappop(heap)
        if node.state in seen:
            continue
        seen.add(node.state)
        expanded += 1
        order.append(node.state)
        if problem.is_goal(node.state):
            return format_result(trace, node, expanded, order)
        for child in node.expand(problem):
            if child.state not in seen:
                heappush(heap, (problem.heuristic(child.state), counter, child))
                counter += 1
    return format_result(trace, None, expanded, order)


greedy = greedy_best_first_search

__all__ = ["greedy_best_first_search", "greedy"]
