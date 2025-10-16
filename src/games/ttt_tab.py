import tkinter as tk
from tkinter import ttk, messagebox

import algorithms.adversarial as TTT


class TTTTab(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        left = ttk.Frame(self)
        left.pack(side='left', fill='both', expand=True, padx=8, pady=8)
        right = ttk.Frame(self, width=220)
        right.pack(side='right', fill='y', padx=8, pady=8)
        self.canvas = tk.Canvas(left, width=360, height=360, bg='#111', highlightthickness=0)
        self.canvas.pack(padx=8, pady=8)
        self.canvas.bind('<Button-1>', self.on_click)

        self.board = [' '] * 9
        self.ai_after_id = None
        self.ai_pending_move = None
        ttk.Label(right, text='Tic-Tac-Toe', style='Header.TLabel').pack(anchor='w', pady=(0, 8))
        order_frame = ttk.LabelFrame(right, text='Turn Order')
        order_frame.pack(fill='x')
        self.first_player = tk.StringVar(value='human')
        ttk.Radiobutton(order_frame, text='Người đánh trước (O)', variable=self.first_player, value='human', command=self.on_change_first_player).pack(anchor='w')
        ttk.Radiobutton(order_frame, text='Máy đánh trước (X)', variable=self.first_player, value='ai', command=self.on_change_first_player).pack(anchor='w')
        ttk.Button(right, text='Reset', command=self.reset, style='Accent.TButton').pack(fill='x', pady=(8, 2))
        self.stats = ttk.Label(right, text='', style='Stat.TLabel')
        self.stats.pack(anchor='w', pady=8)
        strategy_frame = ttk.LabelFrame(right, text='AI Strategy')
        strategy_frame.pack(fill='both', expand=True, pady=(0, 8))
        ttk.Label(strategy_frame, text='Thuật toán').pack(anchor='w')
        self.strategy_var = tk.StringVar(value='Alpha-Beta')
        self.strategy_combo = ttk.Combobox(
            strategy_frame,
            state='readonly',
            textvariable=self.strategy_var,
            values=['Alpha-Beta', 'Minimax'],
            width=18,
        )
        self.strategy_combo.pack(fill='x', pady=(0, 4))
        self.strategy_combo.bind('<<ComboboxSelected>>', self.on_strategy_change)
        self.analysis_table = ttk.Treeview(
            strategy_frame,
            columns=('move', 'score', 'expanded', 'cutoffs'),
            show='headings',
            height=5,
        )
        self.analysis_table.heading('move', text='Nước đi')
        self.analysis_table.heading('score', text='Điểm')
        self.analysis_table.heading('expanded', text='Nút duyệt')
        self.analysis_table.heading('cutoffs', text='Cắt tỉa')
        self.analysis_table.column('move', width=70, anchor='center')
        self.analysis_table.column('score', width=60, anchor='center')
        self.analysis_table.column('expanded', width=80, anchor='center')
        self.analysis_table.column('cutoffs', width=70, anchor='center')
        self.analysis_table.tag_configure('best', background='#1d4ed8', foreground='white')
        self.analysis_table.tag_configure('neutral', background='#0f172a', foreground='#e2e8f0')
        self.analysis_table.pack(fill='both', expand=True)
        self.analysis_summary = ttk.Label(strategy_frame, text='Chờ cấu hình...', style='Stat.TLabel')
        self.analysis_summary.pack(anchor='w', pady=(4, 0))
        self.last_analysis = []
        self.last_best_move = None
        self.update_stats_label()
        self.draw()
        self.refresh_analysis()

    def draw(self):
        self.canvas.delete('all')
        for i in range(1,3):
            self.canvas.create_line(i*120, 0, i*120, 360, width=3, fill='#334155')
            self.canvas.create_line(0, i*120, 360, i*120, width=3, fill='#334155')
        for i,c in enumerate(self.board):
            x=(i%3)*120+60; y=(i//3)*120+60
            if c=='X':
                self.canvas.create_line(x-35,y-35,x+35,y+35,width=5,fill='#ef4444')
                self.canvas.create_line(x-35,y+35,x+35,y-35,width=5,fill='#ef4444')
            elif c=='O':
                self.canvas.create_oval(x-38,y-38,x+38,y+38,width=5,outline='#22c55e')

    def current_player(self) -> str:
        x_count = self.board.count('X')
        o_count = self.board.count('O')
        if x_count == o_count:
            return 'X' if self.first_player.get() == 'ai' else 'O'
        return 'O' if x_count > o_count else 'X'

    def format_move(self, move: int) -> str:
        row = move // 3 + 1
        col = move % 3 + 1
        return f'({row},{col})'

    def clear_analysis(self, message: str):
        for row_id in self.analysis_table.get_children():
            self.analysis_table.delete(row_id)
        self.analysis_summary.config(text=message)
        self.last_analysis = []
        self.last_best_move = None

    def render_analysis(self, analysis, highlight: int | None, headline: str):
        self.clear_analysis(headline)
        if not analysis:
            self.last_analysis = []
            self.last_best_move = None
            return
        for entry in analysis:
            move_label = self.format_move(entry["move"])
            score = entry["score"]
            expanded = entry["expanded"]
            cutoffs = entry.get("cutoffs")
            display_cutoffs = '-' if cutoffs is None else str(cutoffs)
            tag = 'best' if highlight is not None and entry["move"] == highlight else 'neutral'
            self.analysis_table.insert(
                '',
                'end',
                values=(move_label, f'{score:+d}', expanded, display_cutoffs),
                tags=(tag,),
            )
        total_nodes = sum(item["expanded"] for item in analysis)
        total_cutoffs = sum(item.get("cutoffs", 0) for item in analysis)
        algo = self.strategy_var.get()
        best_label = self.format_move(highlight) if highlight is not None else '?'
        summary = f'{algo}: {len(analysis)} nước đi • nút mở rộng {total_nodes}'
        if total_cutoffs:
            summary += f' • cắt tỉa {total_cutoffs}'
        summary += f' • chọn {best_label}'
        self.analysis_summary.config(text=summary)
        self.last_analysis = analysis
        self.last_best_move = highlight

    def compute_analysis(self):
        algo = self.strategy_var.get()
        if algo == 'Alpha-Beta':
            return TTT.alphabeta_analyze(self.board, 'X')
        return TTT.minimax_analyze(self.board, 'X')

    def refresh_analysis(self):
        if TTT.terminal(self.board):
            self.clear_analysis('Ván đấu đã kết thúc.')
            return None
        player = self.current_player()
        if player != 'X':
            if self.last_analysis:
                move_text = self.format_move(self.last_best_move) if self.last_best_move is not None else '?'
                algo = self.strategy_var.get()
                self.analysis_summary.config(text=f'Lượt bạn (O). AI ({algo}) vừa đi {move_text}. Tham khảo bảng trên nhé!')
                return self.last_analysis
            self.clear_analysis('Chờ nước đi của bạn (O).')
            return None
        analysis = self.compute_analysis()
        if not analysis:
            self.clear_analysis('Không còn nước đi hợp lệ cho AI.')
            return []
        best_move = max(analysis, key=lambda item: item["score"])["move"]
        self.render_analysis(analysis, best_move, f'AI ({self.strategy_var.get()}) đang phân tích...')
        return analysis

    def on_strategy_change(self, _event=None):
        if self.ai_after_id is not None:
            self.after_cancel(self.ai_after_id)
            self.ai_after_id = None
        self.ai_pending_move = None
        if not TTT.terminal(self.board) and self.current_player() == 'X':
            self.ai_move()
        else:
            self.refresh_analysis()

    def _commit_ai_move(self):
        move = self.ai_pending_move
        self.ai_pending_move = None
        self.ai_after_id = None
        if move is not None and 0 <= move < len(self.board) and self.board[move] == ' ':
            self.board[move] = 'X'
            self.draw()
        self.check_end()
        self.refresh_analysis()

    def reset(self):
        if self.ai_after_id is not None:
            self.after_cancel(self.ai_after_id)
            self.ai_after_id = None
        self.ai_pending_move = None
        self.board = [' '] * 9
        self.draw()
        self.update_stats_label()
        if self.first_player.get() == 'ai' and not TTT.terminal(self.board):
            self.ai_move()
        else:
            self.refresh_analysis()

    def ai_move(self):
        if self.ai_after_id is not None:
            self.after_cancel(self.ai_after_id)
            self.ai_after_id = None
        if TTT.terminal(self.board):
            self.refresh_analysis()
            return
        analysis = self.refresh_analysis()
        if not analysis:
            return
        best_move = max(analysis, key=lambda item: item["score"])["move"]
        self.ai_pending_move = best_move
        self.ai_after_id = self.after(500, self._commit_ai_move)

    def on_click(self, ev):
        if TTT.terminal(self.board): return
        col=ev.x//120; row=ev.y//120; idx=row*3+col
        if 0<=idx<9 and self.board[idx]==' ':
            self.board[idx]='O'; self.draw()
            self.check_end()
            if not TTT.terminal(self.board):
                self.ai_move()

    def check_end(self):
        if TTT.terminal(self.board):
            w=TTT.winner(self.board); msg='Draw.' if w is None else f'{w} wins.'
            messagebox.showinfo('Game Over', msg)
            if self.ai_after_id is not None:
                self.after_cancel(self.ai_after_id)
                self.ai_after_id = None
            self.ai_pending_move = None
            self.refresh_analysis()

    def on_change_first_player(self):
        self.reset()

    def update_stats_label(self):
        if self.first_player.get() == 'ai':
            text = 'Máy đánh trước (X) • Bạn: O'
        else:
            text = 'Bạn đánh trước (O) • AI: X'
        self.stats.config(text=text)
