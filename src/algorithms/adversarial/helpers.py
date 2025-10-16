"""Common helpers for adversarial search on Tic-Tac-Toe."""

from __future__ import annotations

from typing import List, Optional


def actions(board: List[str]) -> List[int]:
    return [index for index, cell in enumerate(board) if cell == ' ']


def winner(board: List[str]) -> Optional[str]:
    wins = (
        (0, 1, 2),
        (3, 4, 5),
        (6, 7, 8),
        (0, 3, 6),
        (1, 4, 7),
        (2, 5, 8),
        (0, 4, 8),
        (2, 4, 6),
    )
    for a, b, c in wins:
        if board[a] != ' ' and board[a] == board[b] == board[c]:
            return board[a]
    return None


def terminal(board: List[str]) -> bool:
    return winner(board) is not None or all(cell != ' ' for cell in board)


__all__ = ["actions", "winner", "terminal"]
