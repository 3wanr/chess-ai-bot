# load_tables, evaluate_board

import json

import chess
import numpy as np

from src.config import PIECE_VALUES

import chess
import numpy as np

from src.config import PIECE_VALUES

def load_tables(filename):
    return np.load(filename)

def evaluate_board(board, tables):
    if board.is_checkmate():
        return -100000 if board.turn == chess.WHITE else 100000
    if board.is_game_over():
        return 0

    score = 0
    for sq, piece in board.piece_map().items():
        kind = piece.piece_type - 1
        if piece.color == chess.WHITE:
            score += PIECE_VALUES[piece.piece_type] + tables[kind][sq // 8][sq % 8]
        else:
            m = sq ^ 56                          # flip white's table for black
            score -= PIECE_VALUES[piece.piece_type] + tables[kind][m // 8][m % 8]
    return score
