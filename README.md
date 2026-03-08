# Sudoku Engine (Python)

A polished Sudoku desktop app built with Python and Tkinter.

## Features
- Modern desktop UI with visual cell highlighting
- Four difficulty levels: `EASY`, `MEDIUM`, `HARD`, `EXPERT`
- Unique-solution puzzle generation
- Timer, mistake counter, and hint system
- Undo, restart, progress check, and one-click solve
- Keyboard navigation (arrow keys) and shortcuts

## Project Structure
- `app.py` - Tkinter application (UI + game flow)
- `sudoku_engine/core.py` - puzzle generation, solver, validation utilities
- `tests/test_core.py` - core engine tests

## Run
```bash
python app.py
```

## Test
```bash
python -m unittest discover -s tests
```

## Keyboard Shortcuts
- `Ctrl+N` - new game
- `Ctrl+R` - restart puzzle
- `Ctrl+Z` - undo
- Arrow keys - move across cells
- `Esc` - clear selected cell

## Notes
- No external dependencies are required.
- Uses standard library (`tkinter`, `unittest`, `random`).
