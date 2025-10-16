"""Type aliases for CSP algorithms."""

from __future__ import annotations

from typing import Dict, List

Graph = Dict[str, List[str]]
Assignment = Dict[str, int]
Domain = Dict[str, List[int]]

__all__ = ["Graph", "Assignment", "Domain"]
