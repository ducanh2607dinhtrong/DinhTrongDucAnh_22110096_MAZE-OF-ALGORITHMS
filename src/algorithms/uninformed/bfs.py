"""Breadth-first search implementation."""

from __future__ import annotations

from collections import deque
from typing import List, Set

from core import Node, Problem

from ._common import format_result


def breadth_first_search(problem: Problem, *, trace: bool = False):
    start = Node(problem.initial_state(), None, None, 0.0, 0)
    queue = deque([start])
    seen: Set = {start.state}
    expanded = 0
    order: List = []
    while queue:
        node = queue.popleft()
        expanded += 1
        order.append(node.state)
        if problem.is_goal(node.state):
            return format_result(trace, node, expanded, order)
        for child in node.expand(problem):
            if child.state not in seen:
                seen.add(child.state)
                queue.append(child)
    return format_result(trace, None, expanded, order)


bfs = breadth_first_search

__all__ = ["breadth_first_search", "bfs"]
