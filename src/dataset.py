# read_data, feature extraction
import csv
import json

import chess

def read_data(path, limit=None):
    """
    Read evaluation entries from a .csv (FEN,eval), .json (list), or .jsonl file.
    Returns a list of entries, each with a "fen" and "evals" key.
    CSV scores are assumed to be Stockfish side-to-move relative and are
    converted to White's point of view.
    """
    data = []

    if path.endswith(".csv"):
        with open(path, newline="") as f:
            reader = csv.reader(f)
            for row in reader:
                if len(row) < 2 or row[0].strip().lower() == "fen":
                    continue  # skip header or bad rows

                fen, ev = row[0].strip(), row[1].strip()

                if ev.startswith("#"):  # mate score like "#+3" or "#-2"
                    try:
                        pv = {"mate": int(ev[1:])}
                    except ValueError:
                        continue
                else:
                    try:
                        pv = {"cp": float(ev)}
                    except ValueError:
                        continue

                data.append({"fen": fen, "evals": [{"pvs": [pv]}]})
                if limit and len(data) >= limit:
                    break

    elif path.endswith(".jsonl"):
        with open(path) as f:
            for line in f:
                if line.strip():
                    data.append(json.loads(line))
                    if limit and len(data) >= limit:
                        break

    else:
        with open(path) as f:
            data = json.load(f)
        if limit:
            data = data[:limit]

    return data

def extract_target_y(eval_entry, mate_value=10000):
    try:
        pv = eval_entry["evals"][0]["pvs"][0]
    except (KeyError, IndexError):
        return None
    
    if "cp" in pv:
        return float(pv["cp"])
    elif "mate" in pv:
        return mate_value if pv["mate"] > 0 else -mate_value
    return None

def extract_feature_x(board):
    x_vector = [0] * 64 * 12  # 64 squares, 12 piece types (6 for each color)

    for square in range(64):
        piece = board.piece_at(square)
        if piece is not None:
            piece_type = piece.piece_type - 1  # piece_type is 1-6, we want 0-5
            color_offset = 0 if piece.color == chess.WHITE else 6
            index = square * 12 + piece_type + color_offset
            x_vector[index] = 1

    return x_vector

def construct_y(data, mate_value=10000):
    """
    Construct the target variable y from a list of entries.
    One value per position: the top line of the deepest eval.
    Entries with no usable score are skipped.
    """
    y = []

    for eval_entry in data:
        extracted_y = extract_target_y(eval_entry, mate_value)
        if extracted_y is not None:
            y.append(extracted_y)

    return y

def construct_x(data, mate_value=10000):
    """
    Construct the feature matrix X from a list of entries.
    Each FEN string is converted into a binary vector of the board state.
    Skips the same entries construct_y skips, so rows of X and y stay aligned.
    """
    x = []

    for eval_entry in data:
        if extract_target_y(eval_entry, mate_value) is None:
            continue
        board = chess.Board(eval_entry["fen"])
        x_vector = extract_feature_x(board)
        x.append(x_vector)

    return x

