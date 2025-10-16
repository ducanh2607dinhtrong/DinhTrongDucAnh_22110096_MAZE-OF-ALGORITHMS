"""Search algorithms for complex environments."""

from __future__ import annotations

from .recursive_and_or import recursive_and_or_search
from .belief_bfs import belief_state_breadth_first_search, belief_bfs

# Backward compatibility alias
and_or_search = recursive_and_or_search

__all__ = [
    "recursive_and_or_search",
    "and_or_search",
    "belief_state_breadth_first_search",
    "belief_bfs",
]
