"""Backtracking search for CSPs."""

from __future__ import annotations

from typing import List, Optional

from .types import Assignment, Domain, Graph


def csp_backtracking(variables: List[str], domains: Domain, graph: Graph) -> Optional[Assignment]:
    def consistent(var: str, value: int, assignment: Assignment) -> bool:
        for neighbor in graph[var]:
            if neighbor in assignment and assignment[neighbor] == value:
                return False
        return True

    def select_unassigned(assignment: Assignment) -> str:
        unassigned = [v for v in variables if v not in assignment]
        return min(unassigned, key=lambda v: len(domains[v]))

    def backtrack(assignment: Assignment) -> Optional[Assignment]:
        if len(assignment) == len(variables):
            return assignment
        var = select_unassigned(assignment)
        for value in domains[var]:
            if consistent(var, value, assignment):
                assignment[var] = value
                result = backtrack(assignment)
                if result is not None:
                    return result
                del assignment[var]
        return None

    return backtrack({})


__all__ = ["csp_backtracking"]
