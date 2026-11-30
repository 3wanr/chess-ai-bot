# minimax, best_move

import chess

from src.evaluator import evaluate_board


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

def alpha_beta_minimax(board, depth, alpha, beta, maximizing_player, tables):
    if depth == 0 or board.is_game_over():
        return evaluate_board(board, tables)

    if maximizing_player:
        max_eval = float('-inf')
        for move in board.legal_moves:
            board.push(move)
            eval = alpha_beta_minimax(board, depth - 1, alpha, beta, False, tables)
            board.pop()
            max_eval = max(max_eval, eval)
            alpha = max(alpha, eval)
            if beta <= alpha:
                break 
        return max_eval
    else:
        min_eval = float('inf')
        for move in board.legal_moves:
            board.push(move)
            eval = alpha_beta_minimax(board, depth - 1, alpha, beta, True, tables)
            board.pop()
            min_eval = min(min_eval, eval)
            beta = min(beta, eval)
            if beta <= alpha:
                break 
        return min_eval

def best_move(board, depth, tables):
    white = board.turn == chess.WHITE
    best, best_score = None, float('-inf') if white else float('inf')

    for move in board.legal_moves:
        board.push(move)
        score = alpha_beta_minimax(board, depth - 1, float('-inf'), float('inf'), not white, tables)
        board.pop()
        if (white and score > best_score) or (not white and score < best_score):
            best, best_score = move, score

    return best