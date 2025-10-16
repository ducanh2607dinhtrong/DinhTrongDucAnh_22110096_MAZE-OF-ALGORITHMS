"""Shared helpers for uninformed search algorithms."""

from __future__ import annotations

from typing import List, Optional, Tuple

Result = Tuple[Optional[object], int, List[object]]


def format_result(trace: bool, goal, expanded: int, order: List[object]):
    """Return a consistent tuple shape for optional search traces."""
    return (goal, expanded, order) if trace else (goal, expanded)
