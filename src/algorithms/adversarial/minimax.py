"""Minimax algorithm for two-player games."""

from __future__ import annotations

from typing import Dict, List

from .helpers import actions, winner, terminal


def _minimax(board: List[str], player: str, counter: Dict[str, int] | None = None) -> int:
    if counter is not None:
        counter["expanded"] += 1
    opponent = 'O' if player == 'X' else 'X'
    winner_symbol = winner(board)
    if terminal(board):
        if winner_symbol == player:
            return 1
        if winner_symbol == opponent:
            return -1
        return 0
    best = -2
    for action in actions(board):
        next_board = board[:]
        next_board[action] = player
        score = -_minimax(next_board, opponent, counter)
        if score > best:
            best = score
    return best


def minimax(board: List[str], player: str) -> int:
    return _minimax(board, player)


def minimax_trace(board: List[str], player: str) -> tuple[int, int]:
    counter = {"expanded": 0}
    score = _minimax(board, player, counter)
    return score, counter["expanded"]


def minimax_analyze(board: List[str], player: str) -> List[Dict[str, int]]:
    if terminal(board):
        return []
    opponent = 'O' if player == 'X' else 'X'
    breakdown: List[Dict[str, int]] = []
    for move in actions(board):
        next_board = board[:]
        next_board[move] = player
        counter = {"expanded": 0}
        score = -_minimax(next_board, opponent, counter)
        breakdown.append({
            "move": move,
            "score": score,
            "expanded": counter["expanded"],
        })
    return breakdown


def best_move_minimax(board: List[str], player: str) -> int:
    best_score, best_action = -2, -1
    for info in minimax_analyze(board, player):
        if info["score"] > best_score:
            best_score = info["score"]
            best_action = info["move"]
    return best_action


__all__ = ["minimax", "best_move_minimax", "minimax_trace", "minimax_analyze"]
