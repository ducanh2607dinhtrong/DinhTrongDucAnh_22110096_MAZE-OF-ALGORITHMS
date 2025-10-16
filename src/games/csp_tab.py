import random
import time
import tkinter as tk
from tkinter import ttk
from typing import Dict, List, Optional, Set, Tuple

from algorithms import csp_backtracking, ac3


class CSPTab(ttk.Frame):
    NODE_RADIUS = 28

    def __init__(self, master):
        super().__init__(master)
        self.canvas = tk.Canvas(
            self,
            width=540,
            height=420,
            bg='#111',
            highlightthickness=0,
            cursor='hand2',
        )
        self.canvas.pack(side='left', fill='both', expand=True, padx=8, pady=8)
        right = ttk.Frame(self, width=260)
        right.pack(side='right', fill='y', padx=8, pady=8)

        ttk.Label(right, text='CSP: Map Coloring Quest', style='Header.TLabel').pack(anchor='w', pady=(0, 8))

        control_frame = ttk.LabelFrame(right, text='Controls')
        control_frame.pack(fill='x', pady=(8, 0))
        self.new_button = ttk.Button(control_frame, text='New Challenge', command=self.start_new_challenge)
        self.new_button.pack(fill='x', pady=2)
        self.check_button = ttk.Button(control_frame, text='Check Coloring', command=self.check_coloring)
        self.check_button.pack(fill='x', pady=2)
        self.solve_button = ttk.Button(
            control_frame,
            text='Solve Automatically',
            command=self.solve_with_algorithms,
            style='Accent.TButton',
        )
        self.solve_button.pack(fill='x', pady=(6, 2))

        self.colors = {1: '#ef4444', 2: '#22c55e', 3: '#3b82f6', 4: '#f59e0b'}
        self.color_names = {1: 'Đỏ', 2: 'Lục', 3: 'Lam', 4: 'Vàng'}
        self.available_colors = list(sorted(self.colors.keys()))

        legend = ttk.LabelFrame(right, text='Palette')
        legend.pack(fill='x', pady=(8, 0))
        for idx in self.available_colors:
            row = ttk.Frame(legend)
            row.pack(anchor='w', pady=2, padx=2)
            swatch = tk.Canvas(row, width=16, height=16, highlightthickness=1, highlightbackground='#1f2937')
            swatch.create_rectangle(0, 0, 16, 16, fill=self.colors[idx], outline=self.colors[idx])
            swatch.pack(side='left', padx=(0, 6))
            ttk.Label(row, text=f'{idx}: {self.color_names[idx]}').pack(side='left')

        self.level_label = ttk.Label(right, text='Level: -', style='Stat.TLabel')
        self.level_label.pack(anchor='w', pady=(8, 4))
        self.stats = ttk.Label(right, text='Ready', style='Stat.TLabel')
        self.stats.pack(anchor='w', pady=(0, 8))

        log_frame = ttk.LabelFrame(right, text='AI Log')
        log_frame.pack(fill='both', expand=True, pady=(0, 8))
        self.log_box = tk.Text(
            log_frame,
            height=8,
            wrap='word',
            state='disabled',
            bg='#111',
            fg='#e2e8f0',
            relief='flat',
        )
        self.log_box.pack(fill='both', expand=True)
        self.levels = [
            {
                'name': 'Classic Seven',
                'nodes': {
                    'A': (120, 80), 'B': (240, 60), 'C': (360, 80),
                    'D': (100, 220), 'E': (240, 200), 'F': (380, 220),
                    'G': (240, 320),
                },
                'graph': {
                    'A': ['B', 'D', 'E'],
                    'B': ['A', 'C', 'E'],
                    'C': ['B', 'F', 'E'],
                    'D': ['A', 'E', 'G'],
                    'E': ['A', 'B', 'C', 'D', 'F', 'G'],
                    'F': ['C', 'E', 'G'],
                    'G': ['D', 'E', 'F'],
                },
                'preset': {
                    'A': 1,
                    'C': 3,
                },
            },
            {
                'name': 'River Bridges',
                'nodes': {
                    'P': (120, 110), 'Q': (240, 70), 'R': (360, 110),
                    'S': (110, 260), 'T': (240, 220), 'U': (370, 260),
                    'V': (240, 340),
                },
                'graph': {
                    'P': ['Q', 'S', 'T'],
                    'Q': ['P', 'R', 'T'],
                    'R': ['Q', 'U', 'T'],
                    'S': ['P', 'T', 'V'],
                    'T': ['P', 'Q', 'R', 'S', 'U', 'V'],
                    'U': ['R', 'T', 'V'],
                    'V': ['S', 'T', 'U'],
                },
                'preset': {
                    'P': 4,
                    'R': 2,
                    'V': 1,
                },
            },
            {
                'name': 'Windmill Isles',
                'nodes': {
                    'H': (270, 80), 'I': (140, 150), 'J': (400, 150),
                    'K': (90, 290), 'L': (240, 250), 'M': (400, 300),
                    'N': (240, 360),
                },
                'graph': {
                    'H': ['I', 'J', 'L'],
                    'I': ['H', 'K', 'L'],
                    'J': ['H', 'M', 'L'],
                    'K': ['I', 'L', 'N'],
                    'L': ['H', 'I', 'J', 'K', 'M', 'N'],
                    'M': ['J', 'L', 'N'],
                    'N': ['K', 'L', 'M'],
                },
                'preset': {
                    'L': 2,
                },
            },
            {
                'name': 'Capital Crossroads',
                'nodes': {
                    'A': (120, 60), 'B': (240, 40), 'C': (360, 60), 'D': (80, 180),
                    'E': (200, 160), 'F': (320, 160), 'G': (440, 180), 'H': (160, 300),
                    'I': (280, 300), 'J': (400, 300),
                },
                'graph': {
                    'A': ['B', 'D', 'E'],
                    'B': ['A', 'C', 'E'],
                    'C': ['B', 'F', 'G'],
                    'D': ['A', 'E', 'H'],
                    'E': ['A', 'B', 'D', 'F', 'H', 'I'],
                    'F': ['C', 'E', 'G', 'I', 'J'],
                    'G': ['C', 'F', 'J'],
                    'H': ['D', 'E', 'I'],
                    'I': ['E', 'F', 'H', 'J'],
                    'J': ['F', 'G', 'I'],
                },
                'preset': {
                    'A': 1,
                    'C': 4,
                    'G': 2,
                },
            },
            {
                'name': 'Aurora Frontier',
                'nodes': {
                    'K': (140, 70), 'L': (260, 60), 'M': (380, 90), 'N': (80, 200),
                    'O': (200, 200), 'P': (320, 200), 'Q': (440, 210), 'R': (120, 330),
                    'S': (240, 330), 'T': (360, 330), 'U': (480, 330),
                },
                'graph': {
                    'K': ['L', 'N', 'O'],
                    'L': ['K', 'M', 'O'],
                    'M': ['L', 'P', 'Q'],
                    'N': ['K', 'O', 'R'],
                    'O': ['K', 'L', 'N', 'P', 'R', 'S'],
                    'P': ['M', 'O', 'Q', 'S', 'T'],
                    'Q': ['M', 'P', 'T', 'U'],
                    'R': ['N', 'O', 'S'],
                    'S': ['O', 'P', 'R', 'T'],
                    'T': ['P', 'Q', 'S', 'U'],
                    'U': ['Q', 'T'],
                },
                'preset': {
                    'K': 3,
                    'Q': 1,
                    'R': 4,
                    'U': 2,
                },
            },
        ]

        self.current_level_index = 0
        self.nodes: Dict[str, Tuple[int, int]] = {}
        self.graph: Dict[str, List[str]] = {}
        self.challenge_assignment: Dict[str, Optional[int]] = {}
        self.locked_nodes: Set[str] = set()
        self.click_count = 0

        self.canvas.bind('<Button-1>', self.on_canvas_click)

        self.start_new_challenge(initial=True)

    # ----- Game flow -----
    def start_new_challenge(self, *, initial: bool = False):
        if initial:
            self.current_level_index = 0
        else:
            self.current_level_index = random.randrange(len(self.levels))
        level = self.levels[self.current_level_index]
        self.nodes = level['nodes']
        self.graph = level['graph']
        self.challenge_assignment = {node: None for node in self.nodes}
        preset = level.get('preset', {})
        self.locked_nodes = set(preset.keys())
        for node, color_idx in preset.items():
            self.challenge_assignment[node] = color_idx
        self.click_count = 0
        self.level_label.config(text=f"Level: {level['name']}")
        if self.locked_nodes:
            locked_list = ', '.join(sorted(self.locked_nodes))
            self.stats.config(text=f'Vùng cố định: {locked_list}. Click để đổi màu vùng còn lại.')
        else:
            self.stats.config(text='Click từng nút để đổi màu. Bấm Check để kiểm tra.')
        self.clear_log()
        self.draw_graph(self.challenge_assignment)

    def solve_with_algorithms(self):
        if not self.nodes:
            return
        domains: Dict[str, List[int]] = {}
        for node in self.nodes:
            current = self.challenge_assignment.get(node)
            if current is not None:
                domains[node] = [current]
            else:
                domains[node] = self.available_colors[:]
        self.clear_log()
        total_slots = sum(len(domain) for domain in domains.values())
        initial_singletons = {node for node, domain in domains.items() if len(domain) == 1}
        if self.locked_nodes:
            locked_info = ', '.join(f"{node}->{self.color_names[self.challenge_assignment[node]]}" for node in sorted(self.locked_nodes))
            self.append_log(f'AC-3 nhận sẵn các vùng cố định: {locked_info}.')
        self.append_log(f'AI bắt đầu: {len(self.nodes)} vùng, {total_slots} lựa chọn ban đầu.')
        t0 = time.perf_counter()
        reduced = ac3({k: v[:] for k, v in domains.items()}, self.graph)
        t1 = time.perf_counter()
        variables = list(self.nodes.keys())
        result = csp_backtracking(variables, reduced, self.graph)
        t2 = time.perf_counter()
        if result is None:
            self.stats.config(text='Thuật toán không tìm được cách tô hợp lệ.')
            self.append_log('AI không tìm được lời giải hợp lệ.')
            return
        self.challenge_assignment = result
        conflicts = self.compute_conflicts(result)
        self.draw_graph(result, conflicts=conflicts)
        forced_total = sum(1 for domain in reduced.values() if len(domain) == 1)
        remaining = sum(len(domain) for domain in reduced.values())
        pruned = total_slots - remaining
        newly_forced = [
            node for node, domain in reduced.items()
            if len(domain) == 1 and node not in initial_singletons
        ]
        forced_nodes = [
            f"{node}->{self.color_names[reduced[node][0]]}"
            for node in sorted(newly_forced)
        ]
        self.append_log(
            f'AC-3 cắt bỏ {pruned} lựa chọn, ép thêm {len(newly_forced)} vùng: '
            + (', '.join(forced_nodes) if forced_nodes else 'none')
        )
        used = len(set(result.values()))
        ordered_assignment = ' | '.join(
            f"{var}->{self.color_names[result[var]]}" for var in variables
        )
        self.append_log(f'Backtracking duyệt: {ordered_assignment}')
        self.append_log(f'Hoàn tất với {used} màu trong {(t2 - t0) * 1000:.1f} ms.')
        self.stats.config(
            text=(
                f'AC-3 rút gọn {forced_total} miền ({(t1 - t0) * 1000:.1f} ms) • '
                f'Backtracking tô {used} màu ({(t2 - t1) * 1000:.1f} ms)'
            )
        )

    def check_coloring(self):
        conflicts = self.compute_conflicts(self.challenge_assignment)
        missing = [node for node, color in self.challenge_assignment.items() if color is None]
        self.draw_graph(self.challenge_assignment, conflicts=conflicts)
        if conflicts:
            self.stats.config(text=f'{len(conflicts)} cạnh bị trùng màu. Các cạnh đỏ cần chỉnh lại!')
        elif missing:
            self.stats.config(text=f'Còn {len(missing)} vùng chưa có màu. Bạn đang tiến rất gần rồi!')
        else:
            self.stats.config(text=f'Tuyệt! Bạn hoàn thành sau {self.click_count} lượt đổi màu.')

    # ----- Drawing helpers -----
    def draw_graph(self, assignment=None, *, conflicts=None, highlight=None):
        assignment = assignment or {}
        conflict_edges = {tuple(sorted(edge)) for edge in (conflicts or set())}
        nodes_with_conflict = {node for edge in conflict_edges for node in edge}
        self.canvas.delete('all')
        for u, neighbors in self.graph.items():
            for v in neighbors:
                if u < v:
                    edge = tuple(sorted((u, v)))
                    x1, y1 = self.nodes[u]
                    x2, y2 = self.nodes[v]
                    is_conflict = edge in conflict_edges
                    self.canvas.create_line(
                        x1,
                        y1,
                        x2,
                        y2,
                        fill='#ef4444' if is_conflict else '#334155',
                        width=4 if is_conflict else 2,
                        capstyle='round',
                    )
        for node, (x, y) in self.nodes.items():
            color_idx = assignment.get(node)
            fill = '#1f2937' if color_idx is None else self.colors[color_idx]
            outline = '#0f172a'
            width = 2
            if node in nodes_with_conflict:
                outline = '#ef4444'
                width = 4
            if highlight == node:
                outline = '#facc15'
                width = 4
            self.canvas.create_oval(
                x - self.NODE_RADIUS,
                y - self.NODE_RADIUS,
                x + self.NODE_RADIUS,
                y + self.NODE_RADIUS,
                fill=fill,
                outline=outline,
                width=width,
            )
            self.canvas.create_text(x, y, text=node, fill='white', font=('Segoe UI', 12, 'bold'))

    def compute_conflicts(self, assignment):
        conflicts: Set[Tuple[str, str]] = set()
        for u, neighbors in self.graph.items():
            color_u = assignment.get(u)
            if color_u is None:
                continue
            for v in neighbors:
                color_v = assignment.get(v)
                if color_v is None:
                    continue
                if color_u == color_v:
                    conflicts.add(tuple(sorted((u, v))))
        return conflicts

    def clear_log(self):
        self.log_box.configure(state='normal')
        self.log_box.delete('1.0', 'end')
        self.log_box.configure(state='disabled')

    def append_log(self, message: str):
        self.log_box.configure(state='normal')
        self.log_box.insert('end', message + '\n')
        self.log_box.see('end')
        self.log_box.configure(state='disabled')

    # ----- Interaction -----
    def on_canvas_click(self, event):
        target = self.find_node_at(event.x, event.y)
        if not target:
            return
        if target in self.locked_nodes:
            self.stats.config(text=f'Vùng {target} đang bị khóa bởi nhiệm vụ.')
            return
        current = self.challenge_assignment.get(target)
        next_color = self.next_color(current)
        self.challenge_assignment[target] = next_color
        self.click_count += 1
        conflicts = self.compute_conflicts(self.challenge_assignment)
        self.draw_graph(self.challenge_assignment, conflicts=conflicts, highlight=target)
        if conflicts:
            self.stats.config(text=f'{len(conflicts)} cạnh đang đỏ. Điều chỉnh màu ở những vùng đó nhé!')
        else:
            missing = [node for node, color in self.challenge_assignment.items() if color is None]
            if missing:
                self.stats.config(text=f'Đang ổn! Còn {len(missing)} vùng chưa tô màu.')
            else:
                self.stats.config(text=f'Tuyệt vời! Bạn hoàn thành sau {self.click_count} lượt.')

    def find_node_at(self, px: int, py: int):
        radius_sq = self.NODE_RADIUS ** 2
        for node, (x, y) in self.nodes.items():
            if (px - x) ** 2 + (py - y) ** 2 <= radius_sq:
                return node
        return None

    def next_color(self, current):
        palette = [None] + self.available_colors
        try:
            idx = palette.index(current)
        except ValueError:
            idx = 0
        next_idx = (idx + 1) % len(palette)
        return palette[next_idx]