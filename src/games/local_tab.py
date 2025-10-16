import random
import tkinter as tk
from tkinter import ttk, messagebox

from problems import nqueens_conflicts, nqueens_neighbors
from algorithms import hill_climbing_trace, simulated_annealing_trace


class LocalTab(ttk.Frame):
    BOARD_SIZE = 8

    def __init__(self, master):
        super().__init__(master)
        left = ttk.Frame(self)
        left.pack(side='left', fill='both', expand=True, padx=8, pady=8)
        right = ttk.Frame(self, width=260)
        right.pack(side='right', fill='y', padx=8, pady=8)

        self.canvas = tk.Canvas(left, width=480, height=480, bg='#111', highlightthickness=0)
        self.canvas.pack()
        self.canvas.bind('<Button-1>', self.on_canvas_click)

        self.size = self.BOARD_SIZE
        self.cell = 480 // self.size
        self.locked_row = 0
        self.locked_col = 0
        self.solution = []
        self.player_state = [None] * self.size
        self.ai_state = [None] * self.size
        self.ai_try_cell = None
        self.ai_steps = []
        self.ai_index = 0
        self.ai_job = None
        self.ai_running = False
        self.show_ai_overlay = tk.BooleanVar(value=False)
        self.conflict_rows = set()
        self.ai_algo_var = tk.StringVar(value='Backtracking DFS')
        self.ai_algo = 'backtracking'
        self.ai_result_summary = None
        self.ai_final_conflicts = 0
        self.ai_success = False

        ttk.Label(right, text='N-Queens Challenge', style='Header.TLabel').pack(anchor='w', pady=(0, 8))
        ttk.Label(right, text='Hãy đặt 7 quân còn lại sao cho không quân nào tấn công nhau.', wraplength=220).pack(anchor='w')

        ttk.Button(right, text='New Puzzle', command=self.new_puzzle, style='Accent.TButton').pack(fill='x', pady=(8, 2))
        ttk.Button(right, text='Clear Board', command=self.clear_board).pack(fill='x', pady=2)
        ttk.Button(right, text='Check Placement', command=self.check_player_solution).pack(fill='x', pady=2)
        self.solve_button = ttk.Button(right, text='Watch AI Solve', command=self.start_ai_solve)
        self.solve_button.pack(fill='x', pady=(2, 6))
        self.overlay_check = ttk.Checkbutton(right, text='Hiển thị lời giải AI', variable=self.show_ai_overlay, command=self.on_toggle_ai_overlay, state='disabled')
        self.overlay_check.pack(anchor='w')
        algo_choice = ttk.Frame(right)
        algo_choice.pack(fill='x', pady=(6, 6))
        ttk.Label(algo_choice, text='AI Algorithm').pack(anchor='w')
        self.ai_algo_combo = ttk.Combobox(
            algo_choice,
            textvariable=self.ai_algo_var,
            values=['Backtracking DFS', 'Hill Climbing', 'Simulated Annealing'],
            state='readonly',
        )
        self.ai_algo_combo.pack(fill='x', pady=(2, 4))
        self.ai_algo_combo.current(0)

        self.stats = ttk.Label(right, text='', style='Stat.TLabel')
        self.stats.pack(anchor='w', pady=(8, 4))
        self.feedback_label = ttk.Label(right, text='', wraplength=220)
        self.feedback_label.pack(anchor='w')

        self.new_puzzle()

    def new_puzzle(self):
        self.stop_ai_animation()
        self.solution = self.generate_solution()
        self.locked_row = random.randrange(self.size)
        self.locked_col = self.solution[self.locked_row]
        self.player_state = [None] * self.size
        self.player_state[self.locked_row] = self.locked_col
        self.ai_state = [None] * self.size
        self.ai_state[self.locked_row] = self.locked_col
        self.ai_try_cell = None
        self.ai_steps = []
        self.ai_index = 0
        self.ai_result_summary = None
        self.ai_final_conflicts = 0
        self.ai_success = False
        self.show_ai_overlay.set(False)
        self.overlay_check.configure(state='disabled')
        self.conflict_rows.clear()
        self.feedback_label.config(text='Đặt các quân còn lại rồi nhấn Check hoặc xem AI giải.')
        self.update_stats()
        self.draw_board()

    def clear_board(self):
        if self.ai_running:
            return
        self.player_state = [None] * self.size
        self.player_state[self.locked_row] = self.locked_col
        self.conflict_rows.clear()
        self.update_stats()
        self.draw_board()

    def on_canvas_click(self, event):
        if self.ai_running:
            return
        cell = self.pixel_to_cell(event.x, event.y)
        if cell is None:
            return
        row, col = cell
        if row == self.locked_row:
            return
        current = self.player_state[row]
        self.player_state[row] = None if current == col else col
        self.conflict_rows.clear()
        self.update_stats()
        self.draw_board()

    def pixel_to_cell(self, px, py):
        if not (0 <= px < self.size * self.cell and 0 <= py < self.size * self.cell):
            return None
        col = px // self.cell
        row = py // self.cell
        return int(row), int(col)

    def draw_board(self):
        self.canvas.delete('all')
        for r in range(self.size):
            for c in range(self.size):
                x0 = c * self.cell
                y0 = r * self.cell
                fill = '#1f2937' if (r + c) % 2 == 0 else '#111827'
                self.canvas.create_rectangle(x0, y0, x0 + self.cell, y0 + self.cell, fill=fill, outline='#0f172a')
        for row, col in enumerate(self.player_state):
            if col is None:
                continue
            color = '#fbbf24' if row == self.locked_row else ('#ef4444' if row in self.conflict_rows else '#22c55e')
            self.draw_queen(row, col, color, outline='')
        show_ai = self.show_ai_overlay.get() or self.ai_running
        if show_ai:
            for row, col in enumerate(self.ai_state):
                if col is None:
                    continue
                outline = '#38bdf8' if row == self.locked_row else '#60a5fa'
                self.draw_queen(row, col, fill='', outline=outline, width=3)
            if self.ai_try_cell is not None:
                r, c = self.ai_try_cell
                x0 = c * self.cell + 6
                y0 = r * self.cell + 6
                x1 = (c + 1) * self.cell - 6
                y1 = (r + 1) * self.cell - 6
                self.canvas.create_rectangle(x0, y0, x1, y1, outline='#f97316', width=3, dash=(6, 4))

    def draw_queen(self, row, col, fill, outline='', width=0):
        cx = col * self.cell + self.cell // 2
        cy = row * self.cell + self.cell // 2
        radius = max(8, self.cell // 2 - 6)
        # Keep a subtle backdrop to preserve color cues, then overlay the queen glyph.
        if fill:
            self.canvas.create_oval(cx - radius, cy - radius, cx + radius, cy + radius, fill=fill, outline='')
        if outline:
            self.canvas.create_oval(cx - radius, cy - radius, cx + radius, cy + radius, outline=outline, width=width or 3)
        font_size = max(18, self.cell // 2 + 4)
        glyph_color = '#0f172a' if fill else (outline if outline else '#f8fafc')
        self.canvas.create_text(cx, cy, text='♛', fill=glyph_color, font=('Segoe UI Symbol', font_size, 'bold'))

    def update_stats(self):
        placed = sum(1 for c in self.player_state if c is not None)
        self.stats.config(text=f'Queens placed {placed}/{self.size} • Hàng khóa: {self.locked_row + 1}')

    def check_player_solution(self):
        if self.ai_running:
            return
        missing = [r for r, c in enumerate(self.player_state) if c is None]
        if missing:
            self.feedback_label.config(text=f'Còn {len(missing)} hàng chưa đặt quân.')
            return
        state = self.player_state[:]
        conflicts = nqueens_conflicts(state)
        self.conflict_rows.clear()
        if conflicts:
            for i in range(self.size):
                for j in range(i + 1, self.size):
                    if state[i] is None or state[j] is None:
                        continue
                    if state[i] == state[j] or abs(state[i] - state[j]) == abs(i - j):
                        self.conflict_rows.add(i)
                        self.conflict_rows.add(j)
            self.feedback_label.config(text=f'Có {conflicts} xung đột. Ô đỏ cần điều chỉnh.')
            self.draw_board()
            return
        self.feedback_label.config(text='Bạn đã giải được bài toán!')
        self.show_ai_overlay.set(True)
        self.overlay_check.configure(state='normal')
        self.draw_board()

    def on_toggle_ai_overlay(self):
        self.draw_board()

    def start_ai_solve(self):
        if self.ai_running:
            return
        self.stop_ai_animation()
        self.ai_result_summary = None
        self.ai_try_cell = None
        self.ai_steps = []
        self.ai_index = 0
        self.ai_state = [None] * self.size
        self.ai_success = False

        algo_map = {
            'Backtracking DFS': 'backtracking',
            'Hill Climbing': 'hill_climbing',
            'Simulated Annealing': 'simulated_annealing',
        }
        self.ai_algo = algo_map.get(self.ai_algo_var.get(), 'backtracking')

        if self.ai_algo == 'backtracking':
            self.ai_state[self.locked_row] = self.locked_col
            self.ai_steps = list(self.generate_ai_trace())
            if not self.ai_steps:
                self.feedback_label.config(text='AI không tìm được lời giải.')
                return
            self.ai_running = True
            self.show_ai_overlay.set(True)
            self.solve_button.configure(state='disabled')
            self.overlay_check.configure(state='disabled')
            self.feedback_label.config(text='AI (Backtracking) đang suy nghĩ...')
            self.draw_board()
            self._advance_ai_animation()
            return

        try:
            if self.ai_algo == 'hill_climbing':
                frames, success, final_conflicts, summary = self._prepare_hill_climbing_run()
            else:
                frames, success, final_conflicts, summary = self._prepare_simulated_annealing_run()
        except Exception as exc:
            messagebox.showerror('Local Search', f'Không thể chạy thuật toán: {exc}')
            return

        if not frames:
            self.feedback_label.config(text='Không thể tạo trace cho thuật toán này.')
            return

        self.ai_steps = frames
        self.ai_success = success
        self.ai_final_conflicts = final_conflicts
        self.ai_result_summary = summary
        self.ai_running = True
        self.show_ai_overlay.set(True)
        self.solve_button.configure(state='disabled')
        self.overlay_check.configure(state='disabled')
        self.feedback_label.config(text=frames[0].get('message', 'AI đang chạy...'))
        self.draw_board()
        self._advance_ai_animation()

    def _advance_ai_animation(self):
        if self.ai_algo != 'backtracking':
            if self.ai_index >= len(self.ai_steps):
                self.finish_ai_animation(success=self.ai_success)
                return
            frame = self.ai_steps[self.ai_index]
            self.ai_index += 1
            self._apply_ai_frame(frame)
            delay = frame.get('delay', 320)
            self.ai_job = self.after(delay, self._advance_ai_animation)
            return

        if self.ai_index >= len(self.ai_steps):
            self.finish_ai_animation(success=False)
            return
        step = self.ai_steps[self.ai_index]
        self.ai_index += 1
        code = step[0]
        if code in ('try', 'reject'):
            _, row, col = step
            self.ai_try_cell = (row, col)
        elif code in ('place', 'lock'):
            _, row, col = step
            self.ai_state[row] = col
            self.ai_try_cell = None
        elif code == 'remove':
            _, row, col = step
            self.ai_state[row] = None
            self.ai_try_cell = (row, col)
        elif code == 'done':
            self.ai_state = step[1][:]
            self.ai_try_cell = None
            self.ai_success = True
            self.ai_final_conflicts = 0
            self.ai_result_summary = 'AI (Backtracking) đã hoàn tất lời giải.'
            self.finish_ai_animation(success=True)
            return
        elif code == 'fail':
            self.ai_result_summary = 'AI (Backtracking) không tìm được lời giải.'
            self.finish_ai_animation(success=False)
            return
        self.draw_board()
        delay = 200 if code in ('try', 'reject') else 120
        self.ai_job = self.after(delay, self._advance_ai_animation)

    def _apply_ai_frame(self, frame):
        state = frame.get('state')
        if state is not None:
            self.ai_state = state[:]
        highlight = frame.get('highlight')
        self.ai_try_cell = highlight
        if 'message' in frame:
            self.feedback_label.config(text=frame['message'])
        self.draw_board()

    def finish_ai_animation(self, success: bool):
        self.stop_ai_animation()
        self.solve_button.configure(state='normal')
        self.overlay_check.configure(state='normal')
        self.ai_try_cell = None
        if self.ai_result_summary:
            self.feedback_label.config(text=self.ai_result_summary)
        else:
            if success:
                self.feedback_label.config(text='AI đã hoàn tất lời giải. Dùng overlay để so sánh.')
            else:
                self.feedback_label.config(text='AI không tìm được lời giải (trường hợp hiếm).')
        self.draw_board()

    def stop_ai_animation(self):
        if self.ai_job is not None:
            self.after_cancel(self.ai_job)
            self.ai_job = None
        self.ai_running = False
        self.ai_try_cell = None

    def generate_solution(self):
        cols = list(range(self.size))
        while True:
            random.shuffle(cols)
            if nqueens_conflicts(cols) == 0:
                return cols[:]

    def generate_ai_trace(self):
        size = self.size
        state = [None] * size
        state[self.locked_row] = self.locked_col

        def safe(row, col):
            for r in range(size):
                c = state[r]
                if c is None or r == row:
                    continue
                if c == col or abs(c - col) == abs(r - row):
                    return False
            return True

        def solve(row):
            if row == size:
                yield ('done', state[:])
                return True
            if row == self.locked_row:
                yield ('lock', row, self.locked_col)
                return (yield from solve(row + 1))
            order = list(range(size))
            random.shuffle(order)
            target = self.solution[row]
            if target in order:
                order.remove(target)
                order.insert(0, target)
            for col in order:
                yield ('try', row, col)
                if safe(row, col):
                    state[row] = col
                    yield ('place', row, col)
                    if (yield from solve(row + 1)):
                        return True
                    yield ('remove', row, col)
                    state[row] = None
                else:
                    yield ('reject', row, col)
            return False

        def runner():
            solved = yield from solve(0)
            if not solved:
                yield ('fail', None, None)

        return runner()

    def _prepare_hill_climbing_run(self):
        attempt_limit = 8
        frames = []
        best_state = None
        best_conflicts = float('inf')
        summary = ''
        success = False
        final_conflicts = 0

        for attempt in range(1, attempt_limit + 1):
            initial_state = self._build_local_initial_state()
            initial_conflicts = nqueens_conflicts(initial_state)
            frames.append(
                {
                    'state': initial_state[:],
                    'message': f'Hill Climbing – Thử {attempt}: bắt đầu với E={initial_conflicts}',
                    'delay': 360,
                }
            )
            result_state, trace = hill_climbing_trace(
                initial_state[:],
                self._locked_neighbors,
                nqueens_conflicts,
            )
            for idx, step in enumerate(trace, start=1):
                frames.append(
                    {
                        'state': step['state'][:],
                        'message': (
                            f'Thử {attempt} – Bước {idx}: E={step["score"]} '
                            f'→ tốt nhất {step["best_score"]}'
                        ),
                        'delay': 280,
                    }
                )
                if step['improved'] and step['next_state'] != step['state']:
                    highlight = self._diff_cell(step['state'], step['next_state'])
                    frames.append(
                        {
                            'state': step['next_state'][:],
                            'message': f'Chấp nhận cải thiện (E={step["best_score"]})',
                            'highlight': highlight,
                            'delay': 280,
                        }
                    )
            result_state = result_state[:]
            conflicts = nqueens_conflicts(result_state)
            if conflicts < best_conflicts:
                best_conflicts = conflicts
                best_state = result_state[:]
            frames.append(
                {
                    'state': result_state[:],
                    'message': f'Thử {attempt} kết thúc: E={conflicts}',
                    'delay': 360,
                }
            )
            if conflicts == 0:
                success = True
                final_conflicts = 0
                summary = f'Hill Climbing tìm thấy lời giải ở lần thử {attempt}.'
                break
            if attempt < attempt_limit:
                frames.append(
                    {
                        'state': result_state[:],
                        'message': 'Mắc kẹt tại cực trị cục bộ – thử lại với khởi tạo khác.',
                        'delay': 320,
                    }
                )

        if not success:
            final_conflicts = best_conflicts if best_state is not None else conflicts
            final_state = best_state if best_state is not None else initial_state
            summary = (
                f'Hill Climbing dừng sau {attempt_limit} lần thử (E tốt nhất = {final_conflicts}).'
            )
            frames.append(
                {
                    'state': final_state[:],
                    'message': summary,
                    'delay': 400,
                }
            )
        else:
            final_state = best_state if best_state is not None else result_state
            if frames[-1]['state'] != final_state:
                frames.append(
                    {
                        'state': final_state[:],
                        'message': 'Hoàn tất: E=0',
                        'delay': 380,
                    }
                )

        return frames, success, final_conflicts, summary

    def _prepare_simulated_annealing_run(self):
        attempt_limit = 5
        frames = []
        best_state = None
        best_conflicts = float('inf')
        summary = ''
        success = False
        final_conflicts = 0
        total_steps = 0
        reason_mapping = {
            'temperature': 'hết nhiệt độ',
            'no_neighbors': 'hết hàng xóm',
            'max_steps': 'đạt giới hạn bước',
            None: 'đang chạy',
        }

        def schedule(step: int) -> float:
            return 1.2 * (0.97 ** step)

        for attempt in range(1, attempt_limit + 1):
            initial_state = self._build_local_initial_state()
            initial_conflicts = nqueens_conflicts(initial_state)
            frames.append(
                {
                    'state': initial_state[:],
                    'message': f'Simulated Annealing – Thử {attempt}: E={initial_conflicts}',
                    'delay': 200,
                }
            )
            result_state, trace = simulated_annealing_trace(
                initial_state[:],
                self._locked_neighbors,
                nqueens_conflicts,
                schedule,
                max_steps=5000,
            )
            steps_count = len(trace)
            total_steps += steps_count
            result_state = result_state[:]
            conflicts = nqueens_conflicts(result_state)
            if conflicts < best_conflicts:
                best_conflicts = conflicts
                best_state = result_state[:]
            last_reason = trace[-1].get('stopping_reason') if trace else None
            reason_text = reason_mapping.get(last_reason, 'dừng')
            frames.append(
                {
                    'state': result_state[:],
                    'message': (
                        f'Thử {attempt} kết thúc: E={conflicts}, bước={steps_count} '
                        f'({reason_text})'
                    ),
                    'delay': 220,
                }
            )
            if conflicts == 0:
                success = True
                final_conflicts = 0
                summary = (
                    f'Simulated Annealing thành công ở lần thử {attempt} '
                    f'(tổng {total_steps} bước).'
                )
                break
            if attempt < attempt_limit:
                frames.append(
                    {
                        'state': result_state[:],
                        'message': 'Chưa đạt E=0 – khởi tạo lại để thử tiếp.',
                        'delay': 200,
                    }
                )

        if not success:
            final_conflicts = best_conflicts if best_state is not None else conflicts
            final_state = best_state if best_state is not None else initial_state
            summary = (
                f'Simulated Annealing dừng sau {attempt_limit} lần thử '
                f'(E tốt nhất = {final_conflicts}, tổng {total_steps} bước).'
            )
            frames.append(
                {
                    'state': final_state[:],
                    'message': summary,
                    'delay': 400,
                }
            )
        else:
            final_state = best_state if best_state is not None else result_state
            frames.append(
                {
                    'state': final_state[:],
                    'message': summary,
                    'delay': 320,
                }
            )

        return frames, success, final_conflicts, summary

    def _locked_neighbors(self, state):
        for neighbor in nqueens_neighbors(state):
            if neighbor[self.locked_row] == self.locked_col:
                yield neighbor

    def _build_local_initial_state(self):
        state = [random.randrange(self.size) for _ in range(self.size)]
        state[self.locked_row] = self.locked_col
        return state

    @staticmethod
    def _diff_cell(before, after):
        for idx, (a, b) in enumerate(zip(before, after)):
            if a != b:
                return idx, b
        return None
