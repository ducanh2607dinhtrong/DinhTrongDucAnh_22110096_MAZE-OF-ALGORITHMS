"""Uniform-cost search implementation."""

from __future__ import annotations

from typing import List

from heapq import heappush, heappop

from core import Node, Problem

from ._common import format_result


def uniform_cost_search(problem: Problem, *, trace: bool = False):
    start = Node(problem.initial_state(), None, None, 0.0, 0)
    heap: List = []
    heappush(heap, (0.0, 0, start))
    expanded = 0
    counter = 1
    best_cost = {start.state: 0.0}
    order: List = []
    while heap:
        cost, _, node = heappop(heap)
        if cost > best_cost.get(node.state, float("inf")):
            continue
        expanded += 1
        order.append(node.state)
        if problem.is_goal(node.state):
            return format_result(trace, node, expanded, order)
        for child in node.expand(problem):
            g = child.path_cost
            if g < best_cost.get(child.state, float("inf")):
                best_cost[child.state] = g
                heappush(heap, (g, counter, child))
                counter += 1
    return format_result(trace, None, expanded, order)


ucs = uniform_cost_search

__all__ = ["uniform_cost_search", "ucs"]
