"""A* search implementation."""

from __future__ import annotations

from heapq import heappush, heappop
from typing import List

from core import Node, Problem

from ..uninformed._common import format_result


def a_star_search(problem: Problem, *, trace: bool = False):
    start = Node(problem.initial_state(), None, None, 0.0, 0)
    heap: List = []
    counter = 0
    h0 = problem.heuristic(start.state)
    heappush(heap, (h0, counter, start))
    counter += 1
    best_f = {start.state: h0}
    best_g = {start.state: 0.0}
    expanded = 0
    order: List = []
    while heap:
        f, _, node = heappop(heap)
        g = best_g.get(node.state, float("inf"))
        if node.path_cost > g:
            continue
        expanded += 1
        order.append(node.state)
        if problem.is_goal(node.state):
            return format_result(trace, node, expanded, order)
        for child in node.expand(problem):
            ng = node.path_cost + problem.step_cost(node.state, child.action, child.state)
            nh = problem.heuristic(child.state)
            nf = ng + nh
            if nf < best_f.get(child.state, float("inf")):
                best_f[child.state] = nf
                best_g[child.state] = ng
                heappush(heap, (nf, counter, child))
                counter += 1
    return format_result(trace, None, expanded, order)


a_star = a_star_search
astar = a_star_search

__all__ = ["a_star_search", "a_star", "astar"]
