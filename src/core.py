
from dataclasses import dataclass
from typing import Any, Iterable, List, Tuple, Optional

class Problem:
    def initial_state(self) -> Any: raise NotImplementedError
    def is_goal(self, state: Any) -> bool: raise NotImplementedError
    def actions(self, state: Any) -> Iterable[Any]: raise NotImplementedError
    def result(self, state: Any, action: Any) -> Any: raise NotImplementedError
    def step_cost(self, state: Any, action: Any, next_state: Any) -> float: return 1.0
    def heuristic(self, state: Any) -> float: return 0.0

@dataclass(frozen=True)
class Node:
    state: Any
    parent: Optional['Node']
    action: Optional[Any]
    path_cost: float
    depth: int = 0
    def expand(self, problem: Problem) -> Iterable['Node']:
        for a in problem.actions(self.state):
            ns = problem.result(self.state, a)
            yield Node(ns, self, a, self.path_cost + problem.step_cost(self.state, a, ns), self.depth + 1)
    def path(self) -> List['Node']:
        p, n = [], self
        while n: p.append(n); n = n.parent
        return list(reversed(p))

Vec = Tuple[int,int]
DIRS4: List[Vec] = [(1,0),(-1,0),(0,1),(0,-1)]

class Grid:
    def __init__(self, lines: List[str]):
        self.h = len(lines)
        self.w = len(lines[0]) if self.h else 0
        self.cells = [list(r) for r in lines]
        self.start = None
        self.goal = None
        self.recompute_specials()
        if self.start is None or self.goal is None:
            raise ValueError("Grid must contain both 'S' (start) and 'G' (goal) cells.")
    def _find(self, ch: str) -> Vec:
        for y in range(self.h):
            for x in range(self.w):
                if self.cells[y][x] == ch:
                    return (x,y)
        raise ValueError(f"Char {ch} not found.")
    def _find_optional(self, ch: str) -> Optional[Vec]:
        for y in range(self.h):
            for x in range(self.w):
                if self.cells[y][x] == ch:
                    return (x, y)
        return None
    def recompute_specials(self) -> None:
        self.start = self._find_optional('S')
        self.goal = self._find_optional('G')
    def in_bounds(self, p: Vec) -> bool:
        x,y=p; return 0<=x<self.w and 0<=y<self.h
    def passable(self, p: Vec) -> bool:
        x,y=p; return self.cells[y][x] != '#'
    def neighbors4(self, p: Vec):
        for dx,dy in DIRS4:
            np=(p[0]+dx,p[1]+dy)
            if self.in_bounds(np) and self.passable(np):
                yield np
    def set_cell(self, x: int, y: int, ch: str) -> None:
        self.cells[y][x] = ch
        self.recompute_specials()
    def clone(self) -> 'Grid':
        return Grid([''.join(row) for row in self.cells])
    def to_lines(self) -> List[str]:
        return [''.join(row) for row in self.cells]
