import tkinter as tk
from collections import deque
from tkinter import ttk
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from problems import AndOrToy, POMTiny


class ComplexTab(ttk.Frame):
    ANDOR_DELAY_MS = 600
    POM_DELAY_MS = 650

    def __init__(self, master):
        super().__init__(master)
        left = ttk.Frame(self)
        left.pack(side='left', fill='both', expand=True, padx=8, pady=8)
        right = ttk.Frame(self, width=280)
        right.pack(side='right', fill='y', padx=8, pady=8)

        self.canvas = tk.Canvas(left, width=580, height=440, bg='#111', highlightthickness=0)
        self.canvas.pack(fill='both', expand=True)

        ttk.Label(right, text='Complex Environments', style='Header.TLabel').pack(anchor='w', pady=(0, 8))
        ttk.Button(right, text='AND-OR Search (toy)', command=self.run_andor, style='Accent.TButton').pack(fill='x', pady=(4, 2))
        ttk.Button(right, text='Belief-state BFS (POM)', command=self.run_pom).pack(fill='x', pady=(4, 2))

        self.stats = ttk.Label(right, text='Ready', style='Stat.TLabel')
        self.stats.pack(anchor='w', pady=8)

        log_frame = ttk.LabelFrame(right, text='Algorithm Log')
        log_frame.pack(fill='both', expand=True, pady=(0, 8))
        self.log_box = tk.Text(
            log_frame,
            height=14,
            wrap='word',
            state='disabled',
            bg='#0f172a',
            fg='#e2e8f0',
            font=('Consolas', 9),
            relief='flat',
        )
        scroll = ttk.Scrollbar(log_frame, command=self.log_box.yview)
        self.log_box.configure(yscrollcommand=scroll.set)
        self.log_box.pack(side='left', fill='both', expand=True)
        scroll.pack(side='right', fill='y')

        self.current_mode: Optional[str] = None

        # AND-OR animation state
        self.andor_steps: List[Dict[str, Any]] = []
        self.andor_plan_states: Set[str] = set()
        self.andor_step_index = 0
        self.andor_highlight: Optional[str] = None
        self.andor_success: Set[str] = set()
        self.andor_failure: Set[str] = set()
        self.andor_plan: Optional[Any] = None
        self.andor_after_id: Optional[str] = None

        # POM animation state
        self.pom_env: Optional[POMTiny] = None
        self.pom_frames: List[Set[Tuple[int, int]]] = []
        self.pom_plan: Optional[List[str]] = None
        self.pom_frame_index = 0
        self.pom_after_id: Optional[str] = None

    # ----- Utility helpers -------------------------------------------------
    def clear_log(self) -> None:
        self.log_box.configure(state='normal')
        self.log_box.delete('1.0', 'end')
        self.log_box.configure(state='disabled')

    def append_log(self, message: str) -> None:
        self.log_box.configure(state='normal')
        self.log_box.insert('end', message + '\n')
        self.log_box.see('end')
        self.log_box.configure(state='disabled')

    def stop_animations(self) -> None:
        if self.andor_after_id is not None:
            self.after_cancel(self.andor_after_id)
            self.andor_after_id = None
        if self.pom_after_id is not None:
            self.after_cancel(self.pom_after_id)
            self.pom_after_id = None

    # ----- AND-OR search ---------------------------------------------------
    def run_andor(self) -> None:
        self.stop_animations()
        toy = AndOrToy()
        plan, steps, plan_states = self.solve_andor_with_trace(toy, 'A')

        self.current_mode = 'andor'
        self.andor_steps = steps
        self.andor_plan_states = plan_states
        self.andor_step_index = 0
        self.andor_highlight = None
        self.andor_success = set()
        self.andor_failure = set()
        self.andor_plan = plan

        self.clear_log()
        self.draw_andor(plan)

        if plan is None:
            self.stats.config(text='AND-OR: no guaranteed plan from A.')
        else:
            self.stats.config(text='AND-OR: plan found, playing trace...')

        if self.andor_steps:
            self.advance_andor_animation()

    def solve_andor_with_trace(self, problem: AndOrToy, start: str) -> Tuple[Optional[Any], List[Dict[str, Any]], Set[str]]:
        steps: List[Dict[str, Any]] = []

        def helper(state: str, path: Tuple[str, ...]) -> Optional[Any]:
            steps.append({'type': 'visit', 'state': state, 'message': f'Explore {state}.'})
            if problem.is_goal(state):
                steps.append({'type': 'goal', 'state': state, 'message': f'{state} is goal.'})
                return 'Goal'
            if state in path:
                steps.append({'type': 'cycle', 'state': state, 'message': f'Loop detected at {state}, backtrack.'})
                return None
            for action, results in problem.successors(state):
                pretty = ', '.join(results)
                steps.append({'type': 'action_try', 'state': state, 'action': action, 'message': f'Try action {action} -> {pretty}.'})
                subplans: List[Any] = []
                feasible = True
                for result in results:
                    steps.append({'type': 'branch', 'state': result, 'parent': state, 'message': f'  evaluate outcome {result}.'})
                    plan = helper(result, path + (state,))
                    if plan is None:
                        steps.append({'type': 'outcome_fail', 'state': result, 'message': f'  {result} fails to reach goal.'})
                        feasible = False
                        break
                    subplans.append(plan)
                    steps.append({'type': 'outcome_success', 'state': result, 'message': f'  {result} succeeds.'})
                if feasible:
                    steps.append({'type': 'action_success', 'state': state, 'action': action, 'message': f'Action {action} guarantees success.'})
                    return (action, subplans)
                steps.append({'type': 'action_fail', 'state': state, 'action': action, 'message': f'Action {action} fails.'})
            steps.append({'type': 'dead_end', 'state': state, 'message': f'{state} has no winning action.'})
            return None

        plan = helper(start, tuple())
        plan_states: Set[str] = set()
        if plan is not None:
            self.collect_plan_states(problem, start, plan, plan_states)
        return plan, steps, plan_states

    def collect_plan_states(self, problem: AndOrToy, state: str, plan: Any, acc: Set[str]) -> None:
        acc.add(state)
        if isinstance(plan, tuple):
            action, children = plan
            outcomes: Sequence[str] = []
            for act, results in problem.successors(state):
                if act == action:
                    outcomes = results
                    break
            for child_state, child_plan in zip(outcomes, children):
                if child_plan == 'Goal':
                    acc.add(child_state)
                else:
                    self.collect_plan_states(problem, child_state, child_plan, acc)

    def advance_andor_animation(self) -> None:
        if self.andor_step_index >= len(self.andor_steps):
            self.andor_after_id = None
            self.andor_highlight = None
            self.draw_andor(self.andor_plan)
            return

        step = self.andor_steps[self.andor_step_index]
        message = step.get('message')
        if isinstance(message, str):
            self.append_log(message)

        step_type = step.get('type')
        state = step.get('state')
        if isinstance(state, str):
            if step_type in {'visit', 'branch'}:
                self.andor_highlight = state
            if step_type in {'goal', 'outcome_success', 'action_success'}:
                self.andor_success.add(state)
            if step_type in {'dead_end', 'cycle', 'outcome_fail', 'action_fail'}:
                self.andor_failure.add(state)

        self.draw_andor(self.andor_plan)

        self.andor_step_index += 1
        self.andor_after_id = self.after(self.ANDOR_DELAY_MS, self.advance_andor_animation)

    def draw_andor(self, plan: Optional[Any]) -> None:
        self.canvas.delete('all')
        nodes = {
            'A': (290, 60),
            'B': (180, 180),
            'C': (400, 180),
            'G1': (180, 300),
            'G2': (400, 300),
        }

        def state_fill(label: str) -> str:
            state = label if label not in {'G1', 'G2'} else 'G'
            if state in self.andor_success:
                return '#34d399'
            if state in self.andor_failure:
                return '#f87171'
            if state == self.andor_highlight:
                return '#facc15'
            if state in self.andor_plan_states:
                return '#2563eb'
            return '#1f2937'

        def draw_node(label: str, text: str) -> None:
            x, y = nodes[label]
            self.canvas.create_oval(x - 28, y - 28, x + 28, y + 28, fill=state_fill(label), outline='#0f172a', width=2)
            color = '#0f172a' if state_fill(label) in {'#facc15', '#34d399'} else 'white'
            self.canvas.create_text(x, y, text=text, fill=color, font=('Segoe UI', 14, 'bold'))

        self.canvas.create_line(*nodes['A'], *nodes['B'], fill='#334155', width=3)
        self.canvas.create_line(*nodes['A'], *nodes['C'], fill='#334155', width=3)
        self.canvas.create_line(*nodes['B'], *nodes['G1'], fill='#334155', width=3)
        self.canvas.create_line(*nodes['C'], *nodes['G2'], fill='#334155', width=3)
        self.canvas.create_text(230, 120, text='go', fill='#93c5fd', font=('Segoe UI', 11, 'italic'))
        self.canvas.create_text(350, 120, text='go', fill='#93c5fd', font=('Segoe UI', 11, 'italic'))
        self.canvas.create_text(210, 240, text='toG', fill='#93c5fd', font=('Segoe UI', 11, 'italic'))
        self.canvas.create_text(420, 240, text='toG', fill='#93c5fd', font=('Segoe UI', 11, 'italic'))

        draw_node('A', 'A')
        draw_node('B', 'B')
        draw_node('C', 'C')
        draw_node('G1', 'G')
        draw_node('G2', 'G')

        plan_text = f'Plan: {plan}' if plan is not None else 'Plan: None'
        self.canvas.create_text(290, 390, text=plan_text, fill='#e2e8f0', font=('Consolas', 11))

    # ----- Belief-state BFS -----------------------------------------------
    def run_pom(self) -> None:
        self.stop_animations()
        env = POMTiny()
        starts = {(1, 0), (1, 1)}

        def is_goal_belief(belief: Set[Tuple[int, int]]) -> bool:
            return len(belief) == 1 and next(iter(belief)) == env.goal

        def expand_belief(belief: Set[Tuple[int, int]]) -> List[Tuple[str, Set[Tuple[int, int]]]]:
            outcomes: List[Tuple[str, Set[Tuple[int, int]]]] = []
            moves: Dict[str, Tuple[int, int]] = {'R': (1, 0), 'L': (-1, 0), 'D': (0, 1), 'U': (0, -1)}
            for action, (dx, dy) in moves.items():
                next_belief: Set[Tuple[int, int]] = set()
                for sx, sy in belief:
                    nx, ny = sx + dx, sy + dy
                    if 0 <= nx < env.W and 0 <= ny < env.H and (nx, ny) not in env.walls:
                        next_belief.add((nx, ny))
                    else:
                        next_belief.add((sx, sy))
                outcomes.append((action, next_belief))
            return outcomes

        plan, frames, log_lines = self.solve_pom_with_trace(starts, is_goal_belief, expand_belief)

        self.current_mode = 'pom'
        self.pom_env = env
        self.pom_plan = plan
        self.pom_frames = frames
        self.pom_frame_index = 0

        self.clear_log()
        for line in log_lines:
            self.append_log(line)

        if plan is None:
            self.stats.config(text='Belief BFS: no action sequence reaches goal.')
        else:
            self.stats.config(text=f'Belief BFS: plan of {len(plan)} actions, playing trace...')

        current_belief = frames[0] if frames else set()
        self.draw_pom(current_belief, step_index=0)

        if plan:
            self.pom_frame_index = 1
            self.pom_after_id = self.after(self.POM_DELAY_MS, self.advance_pom_animation)

    def solve_pom_with_trace(
        self,
        start_belief: Set[Tuple[int, int]],
        is_goal_belief,
        expand_belief,
    ) -> Tuple[Optional[List[str]], List[Set[Tuple[int, int]]], List[str]]:
        start = frozenset(start_belief)
        frontier = deque([start])
        parents: Dict[frozenset, Tuple[Optional[frozenset], Optional[str]]] = {start: (None, None)}
        visited: Set[frozenset] = {start}
        expanded = 0
        max_frontier = 1

        while frontier:
            belief = frontier.popleft()
            expanded += 1
            concrete = set(belief)
            if is_goal_belief(concrete):
                actions: List[str] = []
                frames: List[Set[Tuple[int, int]]] = []
                cursor: Optional[frozenset] = belief
                while cursor is not None:
                    frames.append(set(cursor))
                    prev, action = parents[cursor]
                    if action is not None:
                        actions.append(action)
                    cursor = prev
                frames.reverse()
                actions.reverse()
                lines = [f'Start belief {self.format_belief(frames[0])}.']
                for idx, (action, frame) in enumerate(zip(actions, frames[1:]), start=1):
                    lines.append(f'Step {idx}: {action} -> {self.format_belief(frame)}')
                lines.append(f'Expanded {expanded} beliefs, queue max {max_frontier}.')
                lines.append(f'Finished after {len(actions)} actions.')
                return actions, frames, lines
            for action, next_belief in expand_belief(concrete):
                key = frozenset(next_belief)
                if key not in visited:
                    visited.add(key)
                    parents[key] = (belief, action)
                    frontier.append(key)
            max_frontier = max(max_frontier, len(frontier))

        frames = [set(start_belief)]
        lines = [
            f'Start belief {self.format_belief(frames[0])}.',
            f'Expanded {expanded} beliefs without reaching goal.',
        ]
        return None, frames, lines

    def advance_pom_animation(self) -> None:
        if self.pom_plan is None or not self.pom_env:
            return
        if self.pom_frame_index >= len(self.pom_frames):
            self.pom_after_id = None
            return
        belief = self.pom_frames[self.pom_frame_index]
        self.draw_pom(belief, step_index=self.pom_frame_index)
        self.pom_frame_index += 1
        if self.pom_frame_index < len(self.pom_frames):
            self.pom_after_id = self.after(self.POM_DELAY_MS, self.advance_pom_animation)
        else:
            self.pom_after_id = None

    def draw_pom(self, belief: Set[Tuple[int, int]], step_index: int) -> None:
        self.canvas.delete('all')
        if not self.pom_env:
            return
        env = self.pom_env
        cell = 110
        ox, oy = 120, 40
        for y in range(env.H):
            for x in range(env.W):
                x0, y0 = ox + x * cell, oy + y * cell
                x1, y1 = x0 + cell, y0 + cell
                fill = '#1f2937'
                if (x, y) in env.walls:
                    fill = '#0f172a'
                if (x, y) == env.goal:
                    fill = '#f59e0b'
                self.canvas.create_rectangle(x0, y0, x1, y1, fill=fill, outline='#334155', width=3)
        for (x, y) in belief:
            cx = ox + x * cell + cell // 2
            cy = oy + y * cell + cell // 2
            self.canvas.create_oval(cx - 18, cy - 18, cx + 18, cy + 18, fill='#38bdf8', outline='')
        plan_text = f'Plan: {self.pom_plan}' if self.pom_plan else 'Plan: None'
        if self.pom_plan:
            total = len(self.pom_plan)
            step_label = min(step_index, total)
            next_action = self.pom_plan[step_label] if step_label < total else 'Goal'
            progress = f'Step {step_label}/{total} | Next: {next_action}'
        else:
            progress = 'No feasible actions.'
        self.canvas.create_text(290, 390, text=plan_text, fill='#e2e8f0', font=('Consolas', 11))
        self.canvas.create_text(290, 410, text=progress, fill='#cbd5f5', font=('Segoe UI', 10, 'italic'))

    @staticmethod
    def format_belief(belief: Sequence[Tuple[int, int]]) -> str:
        ordered = sorted(belief)
        inside = ', '.join(f'({x},{y})' for x, y in ordered)
        return '{' + inside + '}'
