# Simple pygame board: you play White, the bot plays Black
import os
import chess
import pygame

from src.engine import best_bot_move, get_game_status
from src.evaluator import evaluate_board, load_tables

pygame.init()
screen = pygame.display.set_mode((640, 700))
pygame.display.set_caption("Chess Game")
font = pygame.font.SysFont(None, 50)
small_font = pygame.font.SysFont(None, 32)

TILE = 80
LIGHT = (240, 217, 181)
DARK = (181, 136, 99)
YELLOW = (246, 246, 105)

board = chess.Board()
selected = None  # square the player clicked first


def get_image(piece):
    color = "white" if piece.color == chess.WHITE else "black"
    path = f"assets/{color}_{chess.piece_name(piece.piece_type)}.png"
    if os.path.exists(path):
        return pygame.transform.scale(pygame.image.load(path), (TILE, TILE))
    return None


def draw():
    screen.fill((50, 50, 50))

    for row in range(8):
        for col in range(8):
            square = chess.square(col, 7 - row)  # row 0 is rank 8
            color = LIGHT if (row + col) % 2 == 0 else DARK
            if square == selected:
                color = YELLOW
            pygame.draw.rect(screen, color, (col * TILE, row * TILE, TILE, TILE))

            piece = board.piece_at(square)
            if piece is None:
                continue
            image = get_image(piece)
            if image:
                screen.blit(image, (col * TILE, row * TILE))
            else:
                # no image found, draw the piece letter instead
                letter = piece.symbol()  # capital = white, lowercase = black
                text = font.render(letter.upper(), True, (255, 255, 255) if letter.isupper() else (0, 0, 0))
                screen.blit(text, (col * TILE + 28, row * TILE + 25))


    message = get_game_status(board)["message"]
    
    score = evaluate_board(board, load_tables("data/PST.npy"))
    if abs(score) >= 100000:
        message += " | Evaluation: checkmate"
    else:
        message += f" | Current Evaluation: {score / 100:+.2f} pawns"

    screen.blit(small_font.render(message, True, (255, 255, 255)), (10, 660))
    pygame.display.flip()


def click(pos):
    global selected
    col = pos[0] // TILE
    row = pos[1] // TILE
    if row > 7 or col > 7:
        return
    square = chess.square(col, 7 - row)

    if selected is not None:
        move = chess.Move(selected, square)
        # promote to queen if a pawn reaches the last rank
        if board.piece_at(selected).piece_type == chess.PAWN and row in (0, 7):
            move = chess.Move(selected, square, promotion=chess.QUEEN)
        if move in board.legal_moves:
            board.push(move)
            selected = None
            return

    piece = board.piece_at(square)
    if piece is not None and piece.color == board.turn:
        selected = square
    else:
        selected = None

def start_game():
    global board, selected
    board = chess.Board()
    selected = None
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                if board.turn == chess.WHITE and not get_game_status(board)["game_over"]:
                    click(event.pos)

        draw()

        # bot's turn
        if board.turn == chess.BLACK and not get_game_status(board)["game_over"]:
            move = best_bot_move(board)
            if move is not None:
                board.push(move)

    pygame.quit()