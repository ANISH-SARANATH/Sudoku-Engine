import random
import unittest

from sudoku_engine.core import (
    count_clues,
    count_solutions,
    generate_full_solution,
    generate_puzzle,
    solve,
    validate_completed_board,
)


class SudokuCoreTests(unittest.TestCase):
    def test_generated_solution_is_valid(self) -> None:
        board = generate_full_solution(random.Random(7))
        self.assertTrue(validate_completed_board(board))

    def test_generated_puzzle_has_unique_solution(self) -> None:
        puzzle, _solution = generate_puzzle("MEDIUM", random.Random(21))
        self.assertEqual(count_solutions([row[:] for row in puzzle], limit=2), 1)

    def test_difficulty_produces_more_clues_on_easy(self) -> None:
        easy_puzzle, _ = generate_puzzle("EASY", random.Random(3))
        hard_puzzle, _ = generate_puzzle("HARD", random.Random(3))

        self.assertGreater(count_clues(easy_puzzle), count_clues(hard_puzzle))

    def test_solver_solves_known_puzzle(self) -> None:
        puzzle = [
            [5, 3, 0, 0, 7, 0, 0, 0, 0],
            [6, 0, 0, 1, 9, 5, 0, 0, 0],
            [0, 9, 8, 0, 0, 0, 0, 6, 0],
            [8, 0, 0, 0, 6, 0, 0, 0, 3],
            [4, 0, 0, 8, 0, 3, 0, 0, 1],
            [7, 0, 0, 0, 2, 0, 0, 0, 6],
            [0, 6, 0, 0, 0, 0, 2, 8, 0],
            [0, 0, 0, 4, 1, 9, 0, 0, 5],
            [0, 0, 0, 0, 8, 0, 0, 7, 9],
        ]

        solved = solve(puzzle)
        self.assertTrue(solved)
        self.assertTrue(validate_completed_board(puzzle))


if __name__ == "__main__":
    unittest.main()
