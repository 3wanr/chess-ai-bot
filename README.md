# Chess AI Bot

A modular Python chess project that combines a Pygame graphical board, `python-chess` move validation, alpha-beta minimax search, and learned piece-square tables.

- **Author:** Ewan Robertson
- **Repository:** [github.com/3wanr/chess-ai-bot](https://github.com/3wanr/chess-ai-bot)
- **Dataset:** [chessData.csv](https://www.kaggle.com/datasets/ronakbadhe/chess-evaluations)

## Overview

The application lets you play as White against a depth-limited chess engine. You select a piece on the board, select its destination, and the bot responds as Black. The engine evaluates each position with material values and piece-square tables, then searches the move tree using minimax and alpha-beta pruning.

## Features

- Interactive 8×8 Pygame board with chess piece artwork
- Legal move validation and promotion to a queen
- Check, checkmate, stalemate, repetition, fifty-move, and insufficient-material status
- Minimax search with alpha-beta pruning
- Material and positional board evaluation
- Ridge-regression training for learned piece-square tables
- CSV, JSON, and JSONL chess-evaluation dataset support
- Automated pytest dataset tests

## Project Structure

| Path | Purpose |
| --- | --- |
| `main.py` | Launches the Pygame application |
| `src/game.py` | Board rendering, mouse input, game loop, and game status display |
| `src/engine.py` | Bot move selection and text/console game helpers |
| `src/search.py` | Minimax and alpha-beta search implementations |
| `src/evaluator.py` | Material and piece-square-table position evaluation |
| `src/dataset.py` | Evaluation dataset loading and board feature extraction |
| `src/train.py` | Ridge-regression training and PST evaluation |
| `src/config.py` | Shared paths and piece values |
| `data/chessData.csv` | Chess positions and engine evaluations used for training |
| `data/PST.npy` | Numeric learned piece-square table loaded by the engine |
| `data/PST.txt` | Human-readable copy of the piece-square tables |
| `assets/` | Piece images used by Pygame |
| `tests/` | pytest tests |

## How the Engine Works

1. Pygame handles user input and redraws the board after every move.
2. `python-chess` creates the board and verifies that moves are legal.
3. The evaluator adds piece values to a positional score from `data/PST.npy`:
   - Pawn: 100
   - Knight: 320
   - Bishop: 330
   - Rook: 500
   - Queen: 900
   - King: 0
4. `src/search.py` explores moves to a default depth of four ply.
5. Alpha-beta pruning removes branches that cannot affect the selected move.
6. The engine chooses the move that produces the best score from the bot's perspective.

Positive evaluation values favor White; negative values favor Black. Values are expressed in centipawns by the UI, so 100 centipawns is one pawn.

## Training Learned Piece-Square Tables

The training script reads FEN/evaluation pairs from `data/chessData.csv`, converts every position into a 768-value binary piece-location feature vector, and subtracts material so Ridge regression learns only the positional component.

Run it with:

```bash
python src/train.py
```

The script reports training/test size, fit time, R², MAE, and RMSE against held-out Stockfish evaluations. It compares material alone, raw Ridge predictions, and clipped final piece-square tables.

The `data/PST.npy` file is what the game currently loads during evaluation.

## Installation

### Prerequisites

- Python 3.8 or newer
- `pip`

### Setup

From the repository root:

```bash
git clone https://github.com/3wanr/chess-ai-bot.git
cd chess-ai-bot
python -m venv .venv
```

Activate the virtual environment:

**Windows PowerShell**

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS/Linux**

```bash
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install chess pygame numpy scikit-learn pytest
```

> `requirements.txt` is currently empty. Until it is populated, install the packages manually with the command above.

## Running the Application

Start the GUI from the project root:

```bash
python main.py
```

The window displays a White-versus-Black board. Click a White piece and then an allowed destination. After your move, the bot searches and plays Black automatically. Close the window to exit.

A console mode is also available in code through:

```python
from src.engine import play_game

play_game()
```

## Running Tests

Run the test suite from the repository root:

```bash
pytest
```

The tests cover dataset evaluation parsing and the project is configured with `pytest.ini` to include the repository root in Python's module search path.

## Dataset Format

`src/dataset.read_data()` accepts:

- `.csv` files containing `FEN,eval` rows
- `.jsonl` files containing evaluation objects
- `.json` lists or a JSON array of evaluation objects

Centipawn evaluations are returned relative to White. Mate scores are represented by `#+N` or `#-N` in CSV data and converted to a configurable mate value during target extraction.

## Limitations

- The engine is intentionally small and usually searches only four ply.
- It evaluates no late moves, king safety, pawn structure, or mobility beyond the loaded positional tables.
- There is no move clock or reversible-move search cache.
- The GUI supports a human as White against the bot as Black, not two-player or engine-versus-engine modes.
- The CSV dataset can require substantial memory; training defaults to one million rows.

## License

No license file is currently included in this repository. All rights remain with the repository owner unless a license is added.