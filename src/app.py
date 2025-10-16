import tkinter as tk
from tkinter import ttk

from games.maze_tab import MazeTab
from games.ttt_tab import TTTTab
from games.local_tab import LocalTab
from games.csp_tab import CSPTab
from games.complex_tab import ComplexTab


def setup_theme(root: tk.Tk):
    style = ttk.Style(root)
    style.theme_use('clam')
    style.configure('Header.TLabel', font=('Segoe UI', 16, 'bold'))
    style.configure('Stat.TLabel', font=('Consolas', 10))
    style.configure('Accent.TButton', padding=6)


class Header(ttk.Frame):
    def __init__(self, master, title: str = 'MAZE OF ALGORITHMS'):
        super().__init__(master)
        self.canvas = tk.Canvas(self, height=80, bg='#222', highlightthickness=0)
        self.canvas.pack(fill='x', side='left', expand=True)
        self.canvas.create_text(24, 22, text=title, fill='white', anchor='w', font=('Segoe UI', 18, 'bold'))
        self.canvas.create_text(24, Fifty := 50, text='12 classic AI algorithms, one tiny playground', fill='#cfcfcf', anchor='w', font=('Segoe UI', 10))


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('MAZE OF ALGORITHMS — GUI')
        self.geometry('900x760')
        setup_theme(self)

        Header(self, 'MAZE OF ALGORITHMS').pack(fill='x', padx=8, pady=(8, 0))
        notebook = ttk.Notebook(self)
        notebook.pack(fill='both', expand=True, padx=8, pady=8)
        notebook.add(MazeTab(notebook), text='Maze (BFS/UCS/Greedy/A*)')
        notebook.add(TTTTab(notebook), text='Tic-Tac-Toe (Minimax/AB)')
        notebook.add(LocalTab(notebook), text='N-Queens Challenge')
        notebook.add(CSPTab(notebook), text='CSP (AC-3 / BT)')
        notebook.add(ComplexTab(notebook), text='Complex (AND-OR / POM)')


if __name__ == '__main__':
    App().mainloop()
