# constants and file paths

import chess

DATA_FILE = "data/chessData.csv"  # Path to the dataset file
SAVE_FILE = "data/PST.npy"  # Path to save the piece-square table file
PIECE_NAMES = ['P', 'N', 'B', 'R', 'Q', 'K', 'p', 'n', 'b', 'r', 'q', 'k']
PIECE_VALUES = {
    chess.PAWN: 100, chess.KNIGHT: 320, chess.BISHOP: 330,
    chess.ROOK: 500, chess.QUEEN: 900, chess.KING: 0,
}

def side_name(color):
    return "White" if color == chess.WHITE else "Black"