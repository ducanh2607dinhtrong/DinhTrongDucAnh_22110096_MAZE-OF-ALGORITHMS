"""Algorithms package aggregating search strategy implementations."""

from __future__ import annotations

from .uninformed import (
    breadth_first_search,
    uniform_cost_search,
    bfs,
    ucs,
)
from .informed import (
    greedy_best_first_search,
    a_star_search,
    greedy,
    astar,
    a_star,
)
from .local import (
    hill_climbing_trace,
    simulated_annealing_trace,
)
from .complex_env import (
    recursive_and_or_search,
    and_or_search,
    belief_state_breadth_first_search,
    belief_bfs,
)
from .csp import (
    Graph,
    Assignment,
    Domain,
    csp_backtracking,
    ac3,
)
from .adversarial import (
    minimax,
    alphabeta,
    best_move_minimax,
    best_move_alphabeta,
    actions as adversarial_actions,
    winner as adversarial_winner,
    terminal as adversarial_terminal,
)

__all__ = [
    # Uninformed
    "breadth_first_search",
    "uniform_cost_search",
    "bfs",
    "ucs",
    # Informed
    "greedy_best_first_search",
    "a_star_search",
    "greedy",
    "astar",
    "a_star",
    # Local search
    "hill_climbing_trace",
    "simulated_annealing_trace",
    # Complex environments
    "recursive_and_or_search",
    "and_or_search",
    "belief_state_breadth_first_search",
    "belief_bfs",
    # CSP
    "Graph",
    "Assignment",
    "Domain",
    "csp_backtracking",
    "ac3",
    # Adversarial
    "minimax",
    "alphabeta",
    "best_move_minimax",
    "best_move_alphabeta",
    "adversarial_actions",
    "adversarial_winner",
    "adversarial_terminal",
]
