"""Alpha-beta pruning for two-player games."""

from __future__ import annotations

from typing import Dict, List

from .helpers import actions, terminal, winner


def _alphabeta(board: List[str], player: str, alpha: int, beta: int, counter: Dict[str, int] | None = None) -> int:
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
    value = -2
    moves = actions(board)
    for idx, move in enumerate(moves):
        next_board = board[:]
        next_board[move] = player
        score = -_alphabeta(next_board, opponent, -beta, -alpha, counter)
        if score > value:
            value = score
        if score > alpha:
            alpha = score
        if alpha >= beta:
            if counter is not None:
                counter["cutoffs"] += len(moves) - (idx + 1)
            break
    return value


def alphabeta(board: List[str], player: str, alpha: int = -2, beta: int = 2) -> int:
    return _alphabeta(board, player, alpha, beta)


def alphabeta_trace(board: List[str], player: str) -> tuple[int, int, int]:
    counter = {"expanded": 0, "cutoffs": 0}
    score = _alphabeta(board, player, -2, 2, counter)
    return score, counter["expanded"], counter["cutoffs"]


def alphabeta_analyze(board: List[str], player: str) -> List[Dict[str, int]]:
    if terminal(board):
        return []
    opponent = 'O' if player == 'X' else 'X'
    analysis: List[Dict[str, int]] = []
    moves = actions(board)
    for move in moves:
        next_board = board[:]
        next_board[move] = player
        counter = {"expanded": 0, "cutoffs": 0}
        score = -_alphabeta(next_board, opponent, -2, 2, counter)
        analysis.append({
            "move": move,
            "score": score,
            "expanded": counter["expanded"],
            "cutoffs": counter["cutoffs"],
        })
    return analysis


def best_move_alphabeta(board: List[str], player: str) -> int:
    best_score, best_action = -2, -1
    for info in alphabeta_analyze(board, player):
        if info["score"] > best_score:
            best_score = info["score"]
            best_action = info["move"]
    return best_action


__all__ = [
    "alphabeta",
    "best_move_alphabeta",
    "alphabeta_trace",
    "alphabeta_analyze",
]
