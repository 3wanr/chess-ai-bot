# fit the model and save the PSTs
import numpy as np
from sklearn.linear_model import Ridge

from src.config import DATA_FILE, PIECE_VALUES, SAVE_FILE
from src.dataset import construct_x, construct_y, read_data

NAMES = ['P', 'N', 'B', 'R', 'Q', 'K']


def train(data):
    X = np.array(construct_x(data)).reshape(-1, 64, 12)   # [position][square][piece]
    y = np.array(construct_y(data))

    # subtract material so the tables only learn position
    counts = X.sum(axis=1)                                # how many of each piece
    values = [PIECE_VALUES[t] for t in range(1, 7)]
    material = 0
    for piece_type, value in PIECE_VALUES.items():
        material += (counts[:, piece_type - 1] - counts[:, piece_type + 5]) * value
    y = y - material

    keep = np.abs(y) < 5000                               # skip mate scores
    model = Ridge(alpha=100)
    model.fit(X[keep].reshape(-1, 768), y[keep])

    coef = model.coef_.reshape(8, 8, 12)                  # [rank][file][piece]
    white = coef[:, :, :6]
    black = coef[:, :, 6:][::-1]                          # flip black's ranks
    tables = ((white - black) / 2).transpose(2, 0, 1)     # average the two -> [piece][rank][file]

    tables = ((white - black) / 2).transpose(2, 0, 1)

    for i in range(5):                        # P N B R Q
        if i == 0:
            middle = tables[0][1:7]           # pawns only stand on ranks 2-7
        else:
            middle = tables[i]
        tables[i] -= np.median(middle)

    tables[0][0] = 0                          # pawns never stand on rank 1 or 8
    tables[0][7] = 0
    tables[5] = 0                             # king values are meaningless
    return np.clip(tables, -150, 150)


def save_PST(tables, filename):
    with open(filename, "w") as f:
        for name, table in zip(NAMES, tables):
            f.write(f"White {name}\n")
            for row in table[::-1]:                       # rank 8 on top
                f.write(" ".join(f"{v:7.1f}" for v in row) + "\n")
            f.write(f"\nBlack {name.lower()}\n")
            for row in table:                             # flipped for black
                f.write(" ".join(f"{v:7.1f}" for v in row) + "\n")
            f.write("\n")


if __name__ == "__main__":
    data = read_data(DATA_FILE, limit=1000000)
    tables = train(data)
    np.save(SAVE_FILE, tables)
    save_PST(tables, "data/PST.txt")
    print("saved", SAVE_FILE)