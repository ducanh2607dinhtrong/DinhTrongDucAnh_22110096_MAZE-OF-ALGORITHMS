
from typing import Iterable, Tuple, List, Dict, Optional, Set
from core import Problem, Grid, Vec
from algorithms.csp import (
    Graph,
    Assignment,
    Domain,
    csp_backtracking,
    ac3,
)

# ---------- Maze ----------
class MazeProblem(Problem):
    def __init__(self, grid: Grid):
        self.grid = grid
    def initial_state(self) -> Vec: return self.grid.start
    def is_goal(self, state: Vec) -> bool: return state == self.grid.goal
    def actions(self, state: Vec) -> Iterable[Vec]: return self.grid.neighbors4(state)
    def result(self, state: Vec, action: Vec) -> Vec: return action
    def step_cost(self, state: Vec, action: Vec, next_state: Vec) -> float:
        return 1.0 if self.grid.cells[next_state[1]][next_state[0]] != '~' else 3.0
    def heuristic(self, state: Vec) -> float:
        gx,gy=self.grid.goal; x,y=state; return abs(gx-x)+abs(gy-y)

def load_grid_from_file(path: str) -> Grid:
    with open(path,'r',encoding='utf-8') as f:
        lines=[ln.rstrip('\n') for ln in f if ln.strip()]
    return Grid(lines)

# ---------- N-Queens for Local Search ----------
# State: list col[i] for row i
def nqueens_conflicts(state: List[int]) -> int:
    n=len(state); c=0
    for i in range(n):
        for j in range(i+1,n):
            if state[i]==state[j] or abs(state[i]-state[j])==abs(i-j):
                c+=1
    return c

def nqueens_neighbors(state: List[int]):
    n=len(state)
    for r in range(n):
        for c in range(n):
            if c!=state[r]:
                s=state[:]; s[r]=c; yield s

# ---------- AND-OR toy problem ----------
class AndOrToy:
    goal='G'
    graph = {
        'A': {'go': [['B','C']]},
        'B': {'toG': [['G']]},
        'C': {'toG': [['G']]},
        'G': {}
    }
    def is_goal(self, s): return s==self.goal
    def successors(self, s):
        acts=self.graph.get(s, {})
        for a, results in acts.items():
            yield a, [r for r in results[0]]

# ---------- POM tiny grid (belief BFS) ----------
class POMTiny:
    W=3; H=3
    walls={(0,0),(2,0),(0,2),(2,2)}
    goal=(1,2)
    def neighbors(self, p):
        for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
            np=(p[0]+dx, p[1]+dy)
            if 0<=np[0]<self.W and 0<=np[1]<self.H and np not in self.walls:
                yield np
