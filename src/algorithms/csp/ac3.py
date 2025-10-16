"""AC-3 constraint propagation."""

from __future__ import annotations

from collections import deque

from .types import Domain, Graph


def ac3(domains: Domain, graph: Graph) -> Domain:
    queue = deque((x, y) for x in graph for y in graph[x])
    domains = {k: list(v) for k, v in domains.items()}

    def revise(x: str, y: str) -> bool:
        removed = False
        new_domain = []
        for value_x in domains[x]:
            if any(value_x != value_y for value_y in domains[y]):
                new_domain.append(value_x)
            else:
                removed = True
        domains[x] = new_domain
        return removed

    while queue:
        x, y = queue.popleft()
        if revise(x, y):
            if not domains[x]:
                return domains
            for z in graph:
                if x in graph[z] and z != y:
                    queue.append((z, x))
    return domains


__all__ = ["ac3"]
