# Material counts, PSTs, & static evaluation heuristics

import json

import chess
import numpy as np

from sklearn.linear_model import LinearRegression
from src.dataset import construct_x, construct_y, extract_target_y, read_data

PIECE_NAMES = ['P', 'N', 'B', 'R', 'Q', 'K', 'p', 'n', 'b', 'r', 'q', 'k']
PIECE_VALUES = {
    chess.PAWN: 100, chess.KNIGHT: 320, chess.BISHOP: 330,
    chess.ROOK: 500, chess.QUEEN: 900, chess.KING: 0,
}

def side_name(color):
    return "White" if color == chess.WHITE else "Black"

def get_PSTs(model):
    """
    Generate piece-square tables (PSTs) from the model coefficients.
    Each PST is a 64-element array corresponding to the squares of the chessboard.
    """
    return model.coef_[0].reshape(64, 12).T.reshape(12, 8, 8)

def save_model(model, filename):
    tables = get_PSTs(model)

    lines = ["{"]
    lines.append(f'  "intercept": {float(model.intercept_[0]):.2f},')
    lines.append('  "tables": {')

    for i, name in enumerate(PIECE_NAMES):
        lines.append(f'    "{name}": [')
        # flip so rank 8 prints first (top of the board)
        rows = tables[i][::-1]
        for r, row in enumerate(rows):
            nums = ", ".join(f"{v:8.1f}" for v in row)
            comma = "," if r < 7 else ""
            lines.append(f"      [{nums}]{comma}")
        closing = "    ]," if i < len(PIECE_NAMES) - 1 else "    ]"
        lines.append(closing)

    lines.append("  }")
    lines.append("}")

    with open(filename, "w") as f:
        f.write("\n".join(lines) + "\n")

    return tables

def material_cp(board):
    return sum(
        PIECE_VALUES[p.piece_type] * (1 if p.color == chess.WHITE else -1)
        for p in board.piece_map().values()
    )

def linear_regression_model(data):
    X = np.array(construct_x(data))
    y = np.array(construct_y(data))
    boards = [chess.Board(e["fen"]) for e in data if extract_target_y(e) is not None]
    mat = np.array([material_cp(b) for b in boards])

    keep = np.abs(y) < 5000  # drop mate scores
    model = LinearRegression()
    model.fit(X[keep], (y[keep] - mat[keep]).reshape(-1, 1))
    return model

def load_tables(filename):
    """Read PST.json back into a (12, 8, 8) array, rank 1 first."""
    with open(filename) as f:
        raw = json.load(f)["tables"]
    # file is saved with rank 8 on top, so flip back to rank 1 first
    return np.array([raw[name] for name in PIECE_NAMES])[:, ::-1, :]


def evaluate_board(board, tables):
    if board.is_checkmate():
        # side to move was mated
        return -100000 if board.turn == chess.WHITE else 100000
    if board.is_stalemate() or board.is_insufficient_material():
        return 0

    score = 0
    for square, piece in board.piece_map().items():
        idx = (piece.piece_type - 1) + (0 if piece.color == chess.WHITE else 6)
        material = PIECE_VALUES[piece.piece_type]
        if piece.color == chess.BLACK:
            material = -material
        score += material + tables[idx][square // 8][square % 8]
    return score


def minimax(board, depth, maximizing_player, tables):
    if depth == 0 or board.is_game_over():
        return evaluate_board(board, tables)

    if maximizing_player:
        max_eval = float('-inf')
        for move in board.legal_moves:
            board.push(move)
            max_eval = max(max_eval, minimax(board, depth - 1, False, tables))
            board.pop()
        return max_eval
    else:
        min_eval = float('inf')
        for move in board.legal_moves:
            board.push(move)
            min_eval = min(min_eval, minimax(board, depth - 1, True, tables))
            board.pop()
        return min_eval

def best_move(board, depth, tables):
    white = board.turn == chess.WHITE
    best, best_score = None, float('-inf') if white else float('inf')

    for move in board.legal_moves:
        board.push(move)
        score = minimax(board, depth - 1, not white, tables)
        board.pop()
        if (white and score > best_score) or (not white and score < best_score):
            best, best_score = move, score

    return best

if __name__ == "__main__":
    data = read_data("data/dummy_data.json")
    print(f"Read {len(data)} entries from data/dummy_data.json")
    model = linear_regression_model(data)
    save_model(model, "data/PST.json")

    # Test
    # board = chess.Board()
    # tables = load_tables("data/PST.json")
    # print(f"Best move for {side_name(board.turn)}: {best_move(board, 2, tables)}")
    # print(f"Board evaluation: {evaluate_board(board, tables):.2f}")
    # board.push(best_move(board, 2, tables))
    # print(f"Board evaluation after move: {evaluate_board(board, tables):.2f}")