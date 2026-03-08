from __future__ import annotations

from dataclasses import dataclass
import random
from typing import Optional

Board = list[list[int]]


@dataclass(frozen=True)
class DifficultyProfile:
    label: str
    min_clues: int
    max_clues: int


DIFFICULTY_LEVELS: dict[str, DifficultyProfile] = {
    "EASY": DifficultyProfile(label="Easy", min_clues=40, max_clues=45),
    "MEDIUM": DifficultyProfile(label="Medium", min_clues=33, max_clues=37),
    "HARD": DifficultyProfile(label="Hard", min_clues=28, max_clues=32),
    "EXPERT": DifficultyProfile(label="Expert", min_clues=22, max_clues=26),
}


def copy_board(board: Board) -> Board:
    return [row[:] for row in board]


def count_clues(board: Board) -> int:
    return sum(1 for row in board for value in row if value != 0)


def find_empty(board: Board) -> Optional[tuple[int, int]]:
    for row in range(9):
        for col in range(9):
            if board[row][col] == 0:
                return row, col
    return None


def is_valid_move(board: Board, row: int, col: int, value: int) -> bool:
    if not (1 <= value <= 9):
        return False

    for idx in range(9):
        if idx != col and board[row][idx] == value:
            return False
        if idx != row and board[idx][col] == value:
            return False

    box_row = (row // 3) * 3
    box_col = (col // 3) * 3
    for r in range(box_row, box_row + 3):
        for c in range(box_col, box_col + 3):
            if (r, c) != (row, col) and board[r][c] == value:
                return False

    return True


def has_conflict(board: Board, row: int, col: int) -> bool:
    value = board[row][col]
    if value == 0:
        return False
    return not is_valid_move(board, row, col, value)


def _solve_recursive(board: Board, rng: Optional[random.Random]) -> bool:
    empty = find_empty(board)
    if empty is None:
        return True

    row, col = empty
    candidates = list(range(1, 10))
    if rng is not None:
        rng.shuffle(candidates)

    for value in candidates:
        if is_valid_move(board, row, col, value):
            board[row][col] = value
            if _solve_recursive(board, rng):
                return True
            board[row][col] = 0

    return False


def solve(board: Board) -> bool:
    return _solve_recursive(board, rng=None)


def generate_full_solution(rng: Optional[random.Random] = None) -> Board:
    randomizer = rng or random.Random()
    board: Board = [[0] * 9 for _ in range(9)]
    _solve_recursive(board, randomizer)
    return board


def count_solutions(board: Board, limit: int = 2) -> int:
    count = 0

    def _count() -> None:
        nonlocal count
        if count >= limit:
            return

        empty = find_empty(board)
        if empty is None:
            count += 1
            return

        row, col = empty
        for value in range(1, 10):
            if is_valid_move(board, row, col, value):
                board[row][col] = value
                _count()
                board[row][col] = 0

    _count()
    return count


def make_puzzle(solution: Board, difficulty: str, rng: Optional[random.Random] = None) -> Board:
    key = difficulty.strip().upper()
    if key not in DIFFICULTY_LEVELS:
        valid_levels = ", ".join(DIFFICULTY_LEVELS.keys())
        raise ValueError(f"Unknown difficulty '{difficulty}'. Use one of: {valid_levels}")

    randomizer = rng or random.Random()
    profile = DIFFICULTY_LEVELS[key]
    target_clues = randomizer.randint(profile.min_clues, profile.max_clues)

    puzzle = copy_board(solution)
    cells = [(row, col) for row in range(9) for col in range(9)]
    randomizer.shuffle(cells)

    for row, col in cells:
        if count_clues(puzzle) <= target_clues:
            break

        removed = puzzle[row][col]
        puzzle[row][col] = 0

        # Keep only removals that preserve a unique solution.
        if count_solutions(copy_board(puzzle), limit=2) != 1:
            puzzle[row][col] = removed

    return puzzle


def generate_puzzle(difficulty: str = "MEDIUM", rng: Optional[random.Random] = None) -> tuple[Board, Board]:
    randomizer = rng or random.Random()
    solution = generate_full_solution(randomizer)
    puzzle = make_puzzle(solution, difficulty, randomizer)
    return puzzle, solution


def validate_completed_board(board: Board) -> bool:
    expected = set(range(1, 10))

    for row in board:
        if set(row) != expected:
            return False

    for col in range(9):
        if {board[row][col] for row in range(9)} != expected:
            return False

    for box_row in range(0, 9, 3):
        for box_col in range(0, 9, 3):
            box_values = {
                board[row][col]
                for row in range(box_row, box_row + 3)
                for col in range(box_col, box_col + 3)
            }
            if box_values != expected:
                return False

    return True
