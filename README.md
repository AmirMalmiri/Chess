# Python Chess

A two-player chess game made with Pygame. The rules engine is written from scratch in Python, without a chess library.

## Features

- Full movement rules, including castling, en passant and promotion
- Detects checkmate, stalemate, threefold repetition, the fifty-move rule and insufficient material
- Highlights the legal moves of the selected piece
- Reads and writes FEN

## Run the game

Requires Python 3.10 or newer.

```bash
pip install pygame
python main.py
```

Click a piece, then click one of the highlighted squares.

## Tests

```bash
python test_engine.py          # rule tests and perft

pip install chess
python stress_test.py          # random games compared with python-chess
python stress_test.py 2000     # longer run
```

The engine matched `python-chess` on all 242,422 positions of a 2000-game run.

## Project files

| File | Purpose |
|---|---|
| `engine.py` | Chess rules |
| `main.py` | Pygame window |
| `test_engine.py` | Rule tests |
| `stress_test.py` | Comparison tests |
| `chesspieces/` | Piece images |

## Possible next steps

- Promotion menu (the window currently always promotes to a queen)
- Computer opponent (evaluation and minimax)

## Credits

I built this project with help from Claude, an AI assistant by Anthropic. Claude guided me with tasks, hints and tests, wrote some parts of the code (including the test scripts and the Pygame wiring) and wrote this README.