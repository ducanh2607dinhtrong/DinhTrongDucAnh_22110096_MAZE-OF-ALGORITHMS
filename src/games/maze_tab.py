import os
import random
import time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from core import Grid
from problems import MazeProblem, load_grid_from_file
from algorithms import bfs, ucs, greedy, astar

ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assets')


class MazeTab(ttk.Frame):
    BRUSH_MAP = {
        'Wall': '#',
        'Road': '.',
        'Water': '~',
        'Start': 'S',
        'Goal': 'G',
    }
    CELL_PALETTE = {
        '#': '#111827',
        '.': '#9ca3af',
        '~': '#60a5fa',
        'S': '#34d399',
        'G': '#f59e0b',
    }

    def __init__(self, master):
        super().__init__(master)
        left = ttk.Frame(self)
        left.pack(side='left', fill='both', expand=True, padx=8, pady=8)
        right = ttk.Frame(self, width=260)
        right.pack(side='right', fill='y', padx=8, pady=8)
        self.canvas = tk.Canvas(left, width=540, height=540, bg='#111', highlightthickness=0)
        self.canvas.pack(fill='both', expand=True)
        self.canvas.bind('<Button-1>', self.on_canvas_press)
        self.canvas.bind('<B1-Motion>', self.on_canvas_drag)
        self.canvas.bind('<ButtonRelease-1>', self.on_canvas_release)

        self.grid_obj = None
        self.cell = 20
        self.origin_x = 0
        self.origin_y = 0
        self.dragging = False
        self.drag_brush = None
        self.last_drag_cell = None
        self.animation_job = None
        self.animation_sequence = []
        self.animation_index = 0
        self.is_animating = False
        self.creative_backup = None
        self.quest_completed = set()
        self.active_mission_index = 0
        self.path_points = []

        self.mode_var = tk.StringVar(value='creative')
        self.brush_var = tk.StringVar(value='Wall')
        self.algo_var = tk.StringVar(value='A*')
        self.quest_combo_var = tk.StringVar()
        self.width_var = tk.IntVar(value=20)
        self.height_var = tk.IntVar(value=20)
        self.density_var = tk.DoubleVar(value=0.25)

        self.all_algorithms = ['BFS', 'UCS', 'Greedy', 'A*']
        self.current_algo_options = list(self.all_algorithms)

        self.quest_missions = [
            {'name': 'Detour Drill', 'file': 'quest1.txt', 'best': 'BFS', 'hint': 'Đường ngắn phải vòng xuống rồi lên, greedy dễ bị lừa.', 'optimal_cost': None, 'reference_expanded': None, 'allowed_algorithms': ['BFS', 'Greedy']},
            {'name': 'Flooded Forks', 'file': 'quest2.txt', 'best': 'UCS', 'hint': 'Nước sâu buộc bạn cân nhắc tổng chi phí.', 'optimal_cost': None, 'reference_expanded': None, 'allowed_algorithms': ['UCS', 'BFS']},
            {'name': 'Laser Pointer', 'file': 'quest3.txt', 'best': 'Greedy', 'hint': 'Mục tiêu gần ngay trước mặt, heuristic hoạt động cực tốt.', 'optimal_cost': None, 'reference_expanded': None, 'allowed_algorithms': ['Greedy', 'A*']},
            {'name': 'Toxic Delta', 'file': 'quest4.txt', 'best': 'A*', 'hint': 'Vừa có nước vừa có tường, cần kết hợp heuristic với chi phí.', 'optimal_cost': None, 'reference_expanded': None, 'allowed_algorithms': ['A*', 'UCS']},
        ]
        self.quest_titles = [f"{i+1}. {mission['name']}" for i, mission in enumerate(self.quest_missions)]
        if self.quest_titles:
            self.quest_combo_var.set(self.quest_titles[0])

        ttk.Label(right, text='Maze Pathfinding Lab', style='Header.TLabel').pack(anchor='w', pady=(0, 8))
        mode_frame = ttk.LabelFrame(right, text='Mode')
        mode_frame.pack(fill='x')
        ttk.Radiobutton(mode_frame, text='Creative Sandbox', variable=self.mode_var, value='creative', command=self.on_mode_change).pack(anchor='w')
        ttk.Radiobutton(mode_frame, text='Quest Journey', variable=self.mode_var, value='quest', command=self.on_mode_change).pack(anchor='w')

        algo_frame = ttk.Frame(right)
        algo_frame.pack(fill='x', pady=(8, 0))
        ttk.Label(algo_frame, text='Algorithm').pack(anchor='w')
        self.algo_combo = ttk.Combobox(
            algo_frame,
            textvariable=self.algo_var,
            values=self.all_algorithms,
            state='readonly',
            width=18,
        )
        self.algo_combo.pack(fill='x', pady=(0, 4))
        self.set_algorithm_options(self.all_algorithms, preferred=self.algo_var.get())

        ttk.Button(right, text='Run Simulation', command=self.run_algo, style='Accent.TButton').pack(fill='x', pady=(2, 2))

        self.stats = ttk.Label(right, text='Ready', style='Stat.TLabel')
        self.stats.pack(anchor='w', pady=(6, 4))

        self.creative_tools = ttk.LabelFrame(right, text='Creative Tools')
        self.creative_tools.pack(fill='x', pady=(6, 0))
        size_frame = ttk.Frame(self.creative_tools)
        size_frame.pack(fill='x', pady=2)
        ttk.Label(size_frame, text='Width').grid(row=0, column=0, sticky='w')
        ttk.Spinbox(size_frame, from_=8, to=40, textvariable=self.width_var, width=5).grid(row=0, column=1, padx=(4, 8))
        ttk.Label(size_frame, text='Height').grid(row=0, column=2, sticky='w')
        ttk.Spinbox(size_frame, from_=8, to=40, textvariable=self.height_var, width=5).grid(row=0, column=3, padx=(4, 0))
        ttk.Button(self.creative_tools, text='New Grid', command=self.new_creative_grid).pack(fill='x', pady=2)
        ttk.Button(self.creative_tools, text='Open Maze...', command=self.load_maze).pack(fill='x', pady=2)
        density_frame = ttk.Frame(self.creative_tools)
        density_frame.pack(fill='x', pady=2)
        ttk.Label(density_frame, text='Random Walls').grid(row=0, column=0, sticky='w')
        ttk.Scale(density_frame, from_=0.0, to=0.6, variable=self.density_var, orient='horizontal').grid(row=0, column=1, sticky='we', padx=6)
        density_frame.columnconfigure(1, weight=1)
        ttk.Button(self.creative_tools, text='Random Fill', command=self.randomize_maze).pack(fill='x', pady=2)
        brush_frame = ttk.LabelFrame(self.creative_tools, text='Brush')
        brush_frame.pack(fill='x', pady=(4, 2))
        for name in ['Wall', 'Road', 'Water', 'Start', 'Goal']:
            ttk.Radiobutton(brush_frame, text=name, variable=self.brush_var, value=name).pack(anchor='w')

        self.quest_tools = ttk.LabelFrame(right, text='Quest Missions')
        self.quest_combo = ttk.Combobox(self.quest_tools, state='readonly', values=self.quest_titles, textvariable=self.quest_combo_var, width=23)
        self.quest_combo.pack(fill='x', pady=(2, 2))
        self.quest_combo.bind('<<ComboboxSelected>>', self.on_select_mission)
        ttk.Button(self.quest_tools, text='Restart Mission', command=self.reload_current_mission).pack(fill='x', pady=2)
        self.quest_hint_label = ttk.Label(self.quest_tools, text='', wraplength=220, style='Stat.TLabel')
        self.quest_hint_label.pack(anchor='w', pady=(4, 2))
        total_missions = len(self.quest_missions)
        self.quest_score_label = ttk.Label(self.quest_tools, text=f'Score: 0/{total_missions}', style='Stat.TLabel')
        self.quest_score_label.pack(anchor='w')
        self.quest_feedback_label = ttk.Label(self.quest_tools, text='Chọn một nhiệm vụ và dự đoán thuật toán tối ưu.', wraplength=220)
        self.quest_feedback_label.pack(anchor='w', pady=(4, 0))

        # Decorative avatar removed for a minimalist look.

        self.on_mode_change()
        self.new_creative_grid()

    def on_mode_change(self):
        self.stop_animation()
        mode = self.mode_var.get()
        if mode == 'creative':
            if self.quest_tools.winfo_ismapped():
                self.quest_tools.pack_forget()
            if not self.creative_tools.winfo_ismapped():
                self.creative_tools.pack(fill='x', pady=(6, 0))
            self.set_algorithm_options(self.all_algorithms, preferred=self.algo_var.get())
            if self.creative_backup is not None:
                self.grid_obj = self.creative_backup.clone()
                self.creative_backup = None
            if self.grid_obj is None:
                self.new_creative_grid()
            else:
                self.sync_size_controls()
                self.draw_grid()
        else:
            if self.creative_tools.winfo_ismapped():
                self.creative_tools.pack_forget()
            if not self.quest_tools.winfo_ismapped():
                self.quest_tools.pack(fill='x', pady=(6, 0))
            if self.grid_obj is not None:
                self.creative_backup = self.grid_obj.clone()
            if self.quest_titles:
                self.quest_combo.current(self.active_mission_index)
            self.load_mission(self.active_mission_index)

    def sync_size_controls(self):
        if not self.grid_obj:
            return
        self.width_var.set(self.grid_obj.w)
        self.height_var.set(self.grid_obj.h)

    def new_creative_grid(self):
        w = max(8, min(40, int(self.width_var.get())))
        h = max(8, min(40, int(self.height_var.get())))
        rows = [['.' for _ in range(w)] for _ in range(h)]
        sx = 1 if w > 2 else 0
        sy = 1 if h > 2 else 0
        gx = w - 2 if w > 2 else w - 1
        gy = h - 2 if h > 2 else h - 1
        rows[sy][sx] = 'S'
        rows[gy][gx] = 'G'
        lines = [''.join(row) for row in rows]
        self.set_grid(Grid(lines))
        self.stats.config(text=f'Creative grid {w}×{h} ready.')

    def load_maze(self):
        if self.mode_var.get() != 'creative':
            messagebox.showinfo('Maze', 'Chỉ có thể mở tệp ở chế độ Creative.')
            return
        path = filedialog.askopenfilename(filetypes=[('Text', '*.txt')], initialdir=ASSETS_DIR)
        if not path:
            return
        try:
            grid = load_grid_from_file(path)
        except Exception as exc:
            messagebox.showerror('Maze', f'Không thể mở tệp: {exc}')
            return
        self.set_grid(grid)
        self.sync_size_controls()
        self.stats.config(text=f'Loaded maze: {os.path.basename(path)}')

    def set_grid(self, grid: Grid):
        allowed = set(self.CELL_PALETTE.keys())
        allowed.update({'S', 'G', '~'})
        for y in range(grid.h):
            for x in range(grid.w):
                ch = grid.cells[y][x]
                if ch not in allowed:
                    grid.cells[y][x] = '.'
        grid.recompute_specials()
        self.grid_obj = grid
        self.stop_animation()
        self.draw_grid()

    def draw_grid(self):
        self.canvas.delete('all')
        if not self.grid_obj:
            return
        g = self.grid_obj
        if g.w == 0 or g.h == 0:
            return
        self.cell = max(6, min(540 // g.w, 540 // g.h))
        width = self.cell * g.w
        height = self.cell * g.h
        self.origin_x = (540 - width) // 2
        self.origin_y = (540 - height) // 2
        for y in range(g.h):
            for x in range(g.w):
                x0, y0, x1, y1 = self.cell_to_pixels(x, y)
                ch = g.cells[y][x]
                color = self.CELL_PALETTE.get(ch, '#1f2937')
                self.canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline='#0f172a')
        self.canvas.delete('overlay')

    def randomize_maze(self):
        if not self.grid_obj:
            return
        density = max(0.0, min(0.9, float(self.density_var.get())))
        g = self.grid_obj
        for y in range(g.h):
            for x in range(g.w):
                if (x, y) == g.start or (x, y) == g.goal:
                    continue
                r = random.random()
                if r < density:
                    g.set_cell(x, y, '#')
                elif r < density + density * 0.25:
                    g.set_cell(x, y, '~')
                else:
                    g.set_cell(x, y, '.')
        self.draw_grid()

    def on_canvas_press(self, event):
        if self.mode_var.get() != 'creative' or not self.grid_obj or self.is_animating:
            return
        cell = self.canvas_to_cell(event.x, event.y)
        if cell is None:
            return
        self.dragging = True
        self.drag_brush = self.brush_var.get()
        self.last_drag_cell = cell
        self.apply_brush(cell[0], cell[1], self.drag_brush)

    def on_canvas_drag(self, event):
        if not self.dragging or not self.grid_obj or self.is_animating:
            return
        cell = self.canvas_to_cell(event.x, event.y)
        if cell is None or cell == self.last_drag_cell:
            return
        self.last_drag_cell = cell
        self.apply_brush(cell[0], cell[1], self.drag_brush)

    def on_canvas_release(self, _event):
        self.dragging = False
        self.drag_brush = None
        self.last_drag_cell = None

    def apply_brush(self, x: int, y: int, brush_name: str):
        if not self.grid_obj:
            return
        if brush_name not in self.BRUSH_MAP:
            return
        current = self.grid_obj.cells[y][x]
        target = self.BRUSH_MAP[brush_name]
        if brush_name == 'Start':
            if self.grid_obj.start and self.grid_obj.start != (x, y):
                sx, sy = self.grid_obj.start
                self.grid_obj.set_cell(sx, sy, '.')
            self.grid_obj.set_cell(x, y, 'S')
        elif brush_name == 'Goal':
            if self.grid_obj.goal and self.grid_obj.goal != (x, y):
                gx, gy = self.grid_obj.goal
                self.grid_obj.set_cell(gx, gy, '.')
            self.grid_obj.set_cell(x, y, 'G')
        else:
            if current == target:
                return
            self.grid_obj.set_cell(x, y, target)
        self.draw_grid()

    def canvas_to_cell(self, px: int, py: int):
        if not self.grid_obj:
            return None
        if px < self.origin_x or py < self.origin_y:
            return None
        x = (px - self.origin_x) // self.cell
        y = (py - self.origin_y) // self.cell
        if 0 <= x < self.grid_obj.w and 0 <= y < self.grid_obj.h:
            return int(x), int(y)
        return None

    def cell_to_pixels(self, x: int, y: int):
        x0 = self.origin_x + x * self.cell
        y0 = self.origin_y + y * self.cell
        x1 = x0 + self.cell
        y1 = y0 + self.cell
        return x0, y0, x1, y1

    def cell_center(self, x: int, y: int):
        x0, y0, x1, y1 = self.cell_to_pixels(x, y)
        return (x0 + x1) / 2, (y0 + y1) / 2

    def set_algorithm_options(self, options, *, preferred=None):
        """Update the algorithm dropdown to reflect mode-specific options."""
        if not options:
            allowed = list(self.all_algorithms)
        else:
            allowed = list(options)
        self.current_algo_options = allowed
        self.algo_combo['values'] = allowed
        current = self.algo_var.get()
        if current not in allowed:
            target = preferred if preferred in allowed else allowed[0]
            self.algo_var.set(target)
        selected = self.algo_var.get()
        try:
            index = allowed.index(selected)
        except ValueError:
            index = 0
        self.algo_combo.current(index)

    def run_algo(self):
        if not self.grid_obj:
            messagebox.showwarning('Maze', 'Hãy tạo hoặc mở một mê cung trước.')
            return
        if self.is_animating:
            self.stop_animation()
        self.grid_obj.recompute_specials()
        if self.grid_obj.start is None or self.grid_obj.goal is None:
            messagebox.showwarning('Maze', 'Mê cung cần cả điểm S và G.')
            return
        algo = self.algo_var.get()
        if algo not in self.current_algo_options:
            messagebox.showerror('Maze', 'Thuật toán không khả dụng cho nhiệm vụ này.')
            return
        mission = None
        if self.mode_var.get() == 'quest' and self.quest_missions:
            mission = self.quest_missions[self.active_mission_index]
        problem = MazeProblem(self.grid_obj.clone())
        goal, expanded, order, duration = self.run_search(problem, algo, trace=True)
        if not goal:
            self.stats.config(text=f'{algo}: không tìm được đường (expanded={expanded})')
            self.canvas.delete('overlay')
            if mission:
                self.quest_feedback_label.config(text='Thuật toán chưa tìm được lời giải. Thử thuật toán khác nhé!')
            return
        path = [node.state for node in goal.path()]
        self.stats.config(text=f'{algo}: cost={goal.path_cost:.0f}, expanded={expanded}, time={duration:.2f} ms')
        self.play_animation(order, path)
        if mission:
            self.evaluate_quest(mission, algo, goal, expanded)

    def run_search(self, problem: MazeProblem, algo: str, *, trace: bool):
        solvers = {'BFS': bfs, 'UCS': ucs, 'Greedy': greedy, 'A*': astar}
        fn = solvers[algo]
        t0 = time.time()
        if trace:
            goal, expanded, order = fn(problem, trace=True)
        else:
            goal, expanded = fn(problem)
            order = []
        duration = (time.time() - t0) * 1000.0
        return goal, expanded, order, duration

    def play_animation(self, order, path):
        if not self.grid_obj:
            return
        self.stop_animation()
        self.draw_grid()
        visited = []
        seen = set()
        for state in order:
            if state in seen:
                continue
            seen.add(state)
            visited.append(('visit', state))
        path_steps = [('path', state) for state in path]
        self.animation_sequence = visited + path_steps
        self.animation_index = 0
        self.is_animating = True
        self.path_points = []
        self.canvas.delete('pathline')
        self._play_next_animation_step()

    def _play_next_animation_step(self):
        if self.animation_index >= len(self.animation_sequence):
            self.animation_job = None
            self.is_animating = False
            return
        action, cell = self.animation_sequence[self.animation_index]
        self.animation_index += 1
        if action == 'visit':
            self.paint_overlay(cell, '#d1fae5', 'visit', outline='#34d399')
            delay = 18
        else:
            self.add_path_point(cell)
            delay = 45
        self.animation_job = self.after(delay, self._play_next_animation_step)

    def paint_overlay(self, cell, color: str, tag: str, outline: str = ''):
        if not self.grid_obj:
            return
        if cell == self.grid_obj.start or cell == self.grid_obj.goal:
            return
        x0, y0, x1, y1 = self.cell_to_pixels(cell[0], cell[1])
        self.canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline=outline, width=2 if outline else 0, tags=('overlay', tag))
        self.canvas.tag_raise('overlay')

    def add_path_point(self, cell):
        if not self.grid_obj:
            return
        cx, cy = self.cell_center(cell[0], cell[1])
        self.path_points.append((cx, cy))
        if len(self.path_points) == 1:
            self.canvas.create_oval(cx - 2, cy - 2, cx + 2, cy + 2, fill='#facc15', outline='', tags=('overlay', 'pathline'))
        else:
            x0, y0 = self.path_points[-2]
            x1, y1 = self.path_points[-1]
            width = max(2, self.cell // 5)
            self.canvas.create_line(x0, y0, x1, y1, fill='#facc15', width=width, capstyle=tk.ROUND, tags=('overlay', 'pathline'))
        self.canvas.tag_raise('pathline')

    def stop_animation(self):
        if self.animation_job is not None:
            self.after_cancel(self.animation_job)
            self.animation_job = None
        self.animation_sequence = []
        self.animation_index = 0
        self.is_animating = False
        self.canvas.delete('overlay')

    def evaluate_quest(self, mission: dict, algo: str, goal_node, expanded_count: int):
        idx = self.active_mission_index
        best = mission['best']
        if mission['optimal_cost'] is None:
            ref_goal, ref_expanded, _, _ = self.run_search(MazeProblem(self.grid_obj.clone()), best, trace=False)
            if ref_goal:
                mission['optimal_cost'] = ref_goal.path_cost
                mission['reference_expanded'] = ref_expanded
        if algo == best and (mission['optimal_cost'] is None or abs(goal_node.path_cost - mission['optimal_cost']) < 1e-6):
            if idx not in self.quest_completed:
                self.quest_completed.add(idx)
            self.quest_feedback_label.config(text=f'Tuyệt! {best} là lựa chọn tối ưu ở mê cung này.')
        else:
            ref_cost = mission.get('optimal_cost')
            ref_expanded = mission.get('reference_expanded')
            if algo == best:
                if ref_cost is not None and abs(goal_node.path_cost - ref_cost) > 1e-6:
                    msg = f'{best} vẫn có thể tối ưu hơn (cost hiện tại {goal_node.path_cost:.0f}, mục tiêu {ref_cost:.0f}).'
                else:
                    msg = f'{best} là ứng viên tốt. Quan sát mô phỏng để hiểu rõ hơn.'
            else:
                if ref_cost is not None and abs(goal_node.path_cost - ref_cost) < 1e-6 and ref_expanded is not None:
                    msg = f'{algo} cần {expanded_count} nút, trong khi {best} chỉ cần {ref_expanded}. Thử đổi thuật toán nhé!'
                elif ref_cost is not None:
                    msg = f'{algo} đạt cost={goal_node.path_cost:.0f}, nhưng {best} chỉ cần {ref_cost:.0f}. Thử lại nhé!'
                else:
                    msg = f'{algo} chưa tối ưu. Gợi ý: cân nhắc {best}.'
            self.quest_feedback_label.config(text=msg)
        self.update_quest_score()

    def update_quest_score(self):
        total = len(self.quest_missions)
        score = len(self.quest_completed)
        self.quest_score_label.config(text=f'Score: {score}/{total}')

    def load_mission(self, index: int):
        if not (0 <= index < len(self.quest_missions)):
            return
        mission = self.quest_missions[index]
        self.active_mission_index = index
        self.set_algorithm_options(mission.get('allowed_algorithms'), preferred=mission.get('best'))
        path = os.path.join(ASSETS_DIR, mission['file'])
        if not os.path.exists(path):
            self.quest_feedback_label.config(text='Tệp mê cung của nhiệm vụ chưa được tạo.')
            return
        try:
            grid = load_grid_from_file(path)
        except Exception as exc:
            self.quest_feedback_label.config(text=f'Không thể tải nhiệm vụ: {exc}')
            return
        self.set_grid(grid)
        self.quest_hint_label.config(text=f"Hint: {mission['hint']}")
        self.quest_feedback_label.config(text='Dự đoán thuật toán tối ưu và nhấn Run để xem mô phỏng.')

    def reload_current_mission(self):
        self.load_mission(self.active_mission_index)

    def on_select_mission(self, _event=None):
        idx = self.quest_combo.current()
        if idx == -1:
            return
        self.load_mission(idx)
