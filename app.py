from __future__ import annotations

import random
import time
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Optional

from sudoku_engine.core import DIFFICULTY_LEVELS, Board, generate_puzzle, has_conflict


class SudokuApp(tk.Tk):
    APP_BG = "#f1f5f9"
    PANEL_BG = "#ffffff"
    CELL_BG = "#ffffff"
    CELL_LOCKED_BG = "#e2e8f0"
    CELL_SELECTED_BG = "#dbeafe"
    CELL_RELATED_BG = "#eff6ff"
    CELL_CONFLICT_BG = "#fee2e2"
    CELL_WRONG_BG = "#fff1f2"
    FG_PRIMARY = "#0f172a"
    FG_SUBTLE = "#475569"
    FG_ALERT = "#b91c1c"

    def __init__(self) -> None:
        super().__init__()
        self.title("Sudoku Engine")
        self.geometry("880x900")
        self.minsize(760, 820)
        self.configure(bg=self.APP_BG)

        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self._configure_styles()

        self.difficulty_var = tk.StringVar(value="MEDIUM")
        self.timer_var = tk.StringVar(value="00:00")
        self.mistakes_var = tk.StringVar(value="Mistakes: 0/5")
        self.hints_var = tk.StringVar(value="Hints: 0/3")
        self.status_var = tk.StringVar(value="Start by selecting a difficulty and pressing New Game.")

        self.max_mistakes = 5
        self.max_hints = 3
        self.selected_cell: Optional[tuple[int, int]] = None
        self.timer_job: Optional[str] = None
        self.start_time = 0.0

        self.puzzle: Board = [[0] * 9 for _ in range(9)]
        self.initial_puzzle: Board = [[0] * 9 for _ in range(9)]
        self.solution: Board = [[0] * 9 for _ in range(9)]
        self.board: Board = [[0] * 9 for _ in range(9)]

        self.locked_cells: set[tuple[int, int]] = set()
        self.undo_stack: list[tuple[int, int, int, int]] = []
        self.mistakes = 0
        self.hints_used = 0

        self.cell_vars: list[list[tk.StringVar]] = [[tk.StringVar() for _ in range(9)] for _ in range(9)]
        self.entries: list[list[tk.Entry]] = [[None for _ in range(9)] for _ in range(9)]  # type: ignore[list-item]

        self._build_ui()
        self._bind_shortcuts()
        self.new_game()

    def _configure_styles(self) -> None:
        self.style.configure("Root.TFrame", background=self.APP_BG)
        self.style.configure("Panel.TFrame", background=self.PANEL_BG)
        self.style.configure(
            "Title.TLabel",
            background=self.PANEL_BG,
            foreground=self.FG_PRIMARY,
            font=("Segoe UI", 24, "bold"),
        )
        self.style.configure(
            "Subtitle.TLabel",
            background=self.PANEL_BG,
            foreground=self.FG_SUBTLE,
            font=("Segoe UI", 10),
        )
        self.style.configure(
            "Metric.TLabel",
            background=self.PANEL_BG,
            foreground=self.FG_PRIMARY,
            font=("Segoe UI", 11, "bold"),
        )
        self.style.configure(
            "Status.TLabel",
            background=self.PANEL_BG,
            foreground=self.FG_SUBTLE,
            font=("Segoe UI", 10),
        )
        self.style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), padding=8)
        self.style.configure("Action.TButton", font=("Segoe UI", 10), padding=7)

    def _build_ui(self) -> None:
        root = ttk.Frame(self, style="Root.TFrame", padding=16)
        root.pack(fill="both", expand=True)

        panel = ttk.Frame(root, style="Panel.TFrame", padding=18)
        panel.pack(fill="both", expand=True)

        header = ttk.Frame(panel, style="Panel.TFrame")
        header.pack(fill="x", pady=(0, 12))
        ttk.Label(header, text="Sudoku Engine", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="Python desktop UI with difficulty levels, hints, timer, mistakes, and undo.",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(2, 0))

        controls = ttk.Frame(panel, style="Panel.TFrame")
        controls.pack(fill="x", pady=(0, 10))

        ttk.Label(controls, text="Difficulty", style="Subtitle.TLabel").grid(row=0, column=0, padx=(0, 8))
        difficulty_menu = ttk.Combobox(
            controls,
            textvariable=self.difficulty_var,
            values=list(DIFFICULTY_LEVELS.keys()),
            state="readonly",
            width=10,
        )
        difficulty_menu.grid(row=0, column=1, padx=(0, 12))

        ttk.Button(controls, text="New Game", style="Primary.TButton", command=self.new_game).grid(row=0, column=2, padx=4)
        ttk.Button(controls, text="Restart", style="Action.TButton", command=self.restart_game).grid(row=0, column=3, padx=4)
        ttk.Button(controls, text="Undo", style="Action.TButton", command=self.undo_move).grid(row=0, column=4, padx=4)
        ttk.Button(controls, text="Hint", style="Action.TButton", command=self.use_hint).grid(row=0, column=5, padx=4)
        ttk.Button(controls, text="Check", style="Action.TButton", command=self.check_progress).grid(row=0, column=6, padx=4)
        ttk.Button(controls, text="Solve", style="Action.TButton", command=self.solve_board).grid(row=0, column=7, padx=4)

        stats = ttk.Frame(panel, style="Panel.TFrame")
        stats.pack(fill="x", pady=(0, 12))
        ttk.Label(stats, textvariable=self.timer_var, style="Metric.TLabel").pack(side="left", padx=(0, 20))
        ttk.Label(stats, textvariable=self.mistakes_var, style="Metric.TLabel").pack(side="left", padx=(0, 20))
        ttk.Label(stats, textvariable=self.hints_var, style="Metric.TLabel").pack(side="left")

        board_wrap = ttk.Frame(panel, style="Panel.TFrame")
        board_wrap.pack(pady=(0, 10))
        self._build_board(board_wrap)

        keypad = ttk.Frame(panel, style="Panel.TFrame")
        keypad.pack(pady=(0, 8))
        ttk.Label(keypad, text="Quick Input", style="Subtitle.TLabel").grid(row=0, column=0, columnspan=10, pady=(0, 8))
        for number in range(1, 10):
            ttk.Button(
                keypad,
                text=str(number),
                style="Action.TButton",
                command=lambda n=number: self.set_selected_value(n),
                width=3,
            ).grid(row=1, column=number - 1, padx=3, pady=2)

        ttk.Button(keypad, text="Clear", style="Action.TButton", command=lambda: self.set_selected_value(0), width=7).grid(
            row=1,
            column=9,
            padx=(8, 0),
        )

        ttk.Label(panel, textvariable=self.status_var, style="Status.TLabel", wraplength=760).pack(fill="x", pady=(4, 0))

    def _build_board(self, parent: ttk.Frame) -> None:
        container = tk.Frame(parent, bg="#334155", bd=0)
        container.pack(padx=4, pady=4)

        validate_cmd = (self.register(self._validate_cell_input), "%P")

        for row in range(9):
            for col in range(9):
                pad_x = (2, 1) if col % 3 == 0 else (1, 1)
                pad_y = (2, 1) if row % 3 == 0 else (1, 1)

                entry = tk.Entry(
                    container,
                    width=2,
                    justify="center",
                    font=("Segoe UI", 24, "bold"),
                    relief="flat",
                    bd=0,
                    bg=self.CELL_BG,
                    fg=self.FG_PRIMARY,
                    insertbackground=self.FG_PRIMARY,
                    textvariable=self.cell_vars[row][col],
                    validate="key",
                    validatecommand=validate_cmd,
                )
                entry.grid(row=row, column=col, padx=pad_x, pady=pad_y, ipadx=8, ipady=7)

                entry.bind("<FocusIn>", lambda _event, r=row, c=col: self.select_cell(r, c))
                entry.bind("<Button-1>", lambda _event, r=row, c=col: self.select_cell(r, c))
                entry.bind("<KeyRelease>", lambda event, r=row, c=col: self.on_key_release(event, r, c))
                entry.bind("<Up>", lambda _event, r=row, c=col: self.move_selection(r - 1, c))
                entry.bind("<Down>", lambda _event, r=row, c=col: self.move_selection(r + 1, c))
                entry.bind("<Left>", lambda _event, r=row, c=col: self.move_selection(r, c - 1))
                entry.bind("<Right>", lambda _event, r=row, c=col: self.move_selection(r, c + 1))

                self.entries[row][col] = entry

    def _bind_shortcuts(self) -> None:
        self.bind("<Control-n>", lambda _event: self.new_game())
        self.bind("<Control-r>", lambda _event: self.restart_game())
        self.bind("<Control-z>", lambda _event: self.undo_move())
        self.bind("<Escape>", lambda _event: self.set_selected_value(0))

    @staticmethod
    def _validate_cell_input(proposed: str) -> bool:
        return proposed == "" or (len(proposed) == 1 and proposed in "123456789")

    def _set_timer(self, reset: bool = False) -> None:
        if self.timer_job is not None:
            self.after_cancel(self.timer_job)
            self.timer_job = None

        if reset:
            self.start_time = time.perf_counter()

        self._tick_timer()

    def _tick_timer(self) -> None:
        elapsed = int(time.perf_counter() - self.start_time)
        minutes, seconds = divmod(elapsed, 60)
        hours, minutes = divmod(minutes, 60)
        if hours:
            self.timer_var.set(f"{hours:02d}:{minutes:02d}:{seconds:02d}")
        else:
            self.timer_var.set(f"{minutes:02d}:{seconds:02d}")
        self.timer_job = self.after(1000, self._tick_timer)

    def new_game(self) -> None:
        difficulty = self.difficulty_var.get().strip().upper()
        if difficulty not in DIFFICULTY_LEVELS:
            difficulty = "MEDIUM"
            self.difficulty_var.set(difficulty)

        self.puzzle, self.solution = generate_puzzle(difficulty=difficulty)
        self.initial_puzzle = [row[:] for row in self.puzzle]
        self.board = [row[:] for row in self.puzzle]

        self.locked_cells = {(row, col) for row in range(9) for col in range(9) if self.puzzle[row][col] != 0}
        self.undo_stack.clear()
        self.mistakes = 0
        self.hints_used = 0
        self.selected_cell = None

        self._sync_cells_from_board()
        self._update_metrics()
        self.status_var.set(f"New {difficulty.title()} puzzle ready. Fill all cells from 1 to 9.")
        self._set_timer(reset=True)

    def restart_game(self) -> None:
        self.board = [row[:] for row in self.initial_puzzle]
        self.locked_cells = {(row, col) for row in range(9) for col in range(9) if self.initial_puzzle[row][col] != 0}
        self.undo_stack.clear()
        self.mistakes = 0
        self.hints_used = 0
        self.selected_cell = None

        self._sync_cells_from_board()
        self._update_metrics()
        self.status_var.set("Puzzle restarted.")
        self._set_timer(reset=True)

    def _sync_cells_from_board(self) -> None:
        for row in range(9):
            for col in range(9):
                value = self.board[row][col]
                self.cell_vars[row][col].set(str(value) if value else "")
        self._refresh_visuals()

    def _refresh_visuals(self) -> None:
        selected = self.selected_cell

        for row in range(9):
            for col in range(9):
                entry = self.entries[row][col]
                value = self.board[row][col]
                is_locked = (row, col) in self.locked_cells

                bg = self.CELL_LOCKED_BG if is_locked else self.CELL_BG
                fg = self.FG_PRIMARY

                if selected is not None:
                    s_row, s_col = selected
                    same_box = (row // 3 == s_row // 3) and (col // 3 == s_col // 3)
                    if row == s_row and col == s_col:
                        bg = self.CELL_SELECTED_BG
                    elif row == s_row or col == s_col or same_box:
                        bg = self.CELL_RELATED_BG

                if value != 0 and has_conflict(self.board, row, col):
                    bg = self.CELL_CONFLICT_BG
                    fg = self.FG_ALERT
                elif value != 0 and value != self.solution[row][col]:
                    bg = self.CELL_WRONG_BG
                    fg = self.FG_ALERT

                if is_locked:
                    entry.configure(state="readonly", readonlybackground=bg, fg=fg)
                else:
                    if str(entry.cget("state")) != "normal":
                        entry.configure(state="normal")
                    entry.configure(bg=bg, fg=fg)

    def _update_metrics(self) -> None:
        self.mistakes_var.set(f"Mistakes: {self.mistakes}/{self.max_mistakes}")
        self.hints_var.set(f"Hints: {self.hints_used}/{self.max_hints}")

    def select_cell(self, row: int, col: int) -> None:
        self.selected_cell = (row, col)
        self._refresh_visuals()

    def move_selection(self, row: int, col: int) -> str:
        row = max(0, min(8, row))
        col = max(0, min(8, col))
        self.selected_cell = (row, col)
        self.entries[row][col].focus_set()
        self._refresh_visuals()
        return "break"

    def on_key_release(self, event: tk.Event, row: int, col: int) -> None:
        if (row, col) in self.locked_cells:
            self.cell_vars[row][col].set(str(self.board[row][col]))
            return

        if event.keysym in {"Up", "Down", "Left", "Right", "Tab", "Shift_L", "Shift_R", "Control_L", "Control_R"}:
            return

        raw_value = self.cell_vars[row][col].get().strip()
        value = int(raw_value) if raw_value.isdigit() else 0
        self._apply_move(row, col, value, track_undo=True)

    def _apply_move(self, row: int, col: int, value: int, track_undo: bool) -> None:
        if (row, col) in self.locked_cells:
            return

        old_value = self.board[row][col]
        if old_value == value:
            return

        self.board[row][col] = value
        self.cell_vars[row][col].set(str(value) if value else "")

        if track_undo:
            self.undo_stack.append((row, col, old_value, value))

        if value != 0 and value != self.solution[row][col]:
            self.mistakes += 1
            self.status_var.set("That number is incorrect for this puzzle.")
        elif value != 0:
            self.status_var.set("Nice move.")

        self._update_metrics()
        self._refresh_visuals()

        if self.mistakes >= self.max_mistakes:
            self._end_game("Maximum mistakes reached. Starting a fresh puzzle.")
            self.new_game()
            return

        if self._is_completed():
            self._handle_victory()

    def set_selected_value(self, value: int) -> None:
        if self.selected_cell is None:
            self.status_var.set("Select a cell first.")
            return

        row, col = self.selected_cell
        if (row, col) in self.locked_cells:
            self.status_var.set("That cell is fixed and cannot be edited.")
            return

        self._apply_move(row, col, value, track_undo=True)

    def undo_move(self) -> None:
        if not self.undo_stack:
            self.status_var.set("Nothing to undo.")
            return

        row, col, previous, _new = self.undo_stack.pop()
        if (row, col) in self.locked_cells:
            return

        self.board[row][col] = previous
        self.cell_vars[row][col].set(str(previous) if previous else "")
        self.status_var.set("Last move undone.")
        self._refresh_visuals()

    def use_hint(self) -> None:
        if self.hints_used >= self.max_hints:
            self.status_var.set("No hints left.")
            return

        remaining = [(row, col) for row in range(9) for col in range(9) if self.board[row][col] != self.solution[row][col]]
        if not remaining:
            self.status_var.set("Puzzle is already complete.")
            return

        row, col = random.choice(remaining)
        value = self.solution[row][col]

        self.board[row][col] = value
        self.cell_vars[row][col].set(str(value))
        self.locked_cells.add((row, col))
        self.hints_used += 1

        self._update_metrics()
        self._refresh_visuals()
        self.status_var.set("Hint used: one cell has been filled and locked.")

        if self._is_completed():
            self._handle_victory()

    def check_progress(self) -> None:
        empty_cells = sum(1 for row in self.board for value in row if value == 0)
        if empty_cells:
            self.status_var.set(f"{empty_cells} cells still empty.")
            return

        wrong_cells = sum(
            1
            for row in range(9)
            for col in range(9)
            if self.board[row][col] != self.solution[row][col]
        )

        if wrong_cells == 0:
            self._handle_victory()
        else:
            self.status_var.set(f"{wrong_cells} cells are incorrect.")
            self._refresh_visuals()

    def solve_board(self) -> None:
        if not messagebox.askyesno("Solve Puzzle", "Fill the entire board with the solution?"):
            return

        self.board = [row[:] for row in self.solution]
        self.locked_cells = {(row, col) for row in range(9) for col in range(9)}
        self._sync_cells_from_board()
        self.status_var.set("Solved. Start a new game for another puzzle.")

    def _is_completed(self) -> bool:
        for row in range(9):
            for col in range(9):
                if self.board[row][col] != self.solution[row][col]:
                    return False
        return True

    def _handle_victory(self) -> None:
        if self.timer_job is not None:
            self.after_cancel(self.timer_job)
            self.timer_job = None

        self.status_var.set("Puzzle completed perfectly.")
        messagebox.showinfo("Sudoku", f"Completed in {self.timer_var.get()} with {self.mistakes} mistakes.")

    def _end_game(self, message: str) -> None:
        if self.timer_job is not None:
            self.after_cancel(self.timer_job)
            self.timer_job = None
        messagebox.showwarning("Sudoku", message)


def main() -> None:
    app = SudokuApp()
    app.mainloop()


if __name__ == "__main__":
    main()
