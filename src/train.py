# measure how well the learned PSTs predict Stockfish's evaluations
import time

import numpy as np
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split

from src.config import DATA_FILE, PIECE_VALUES
from src.dataset import construct_x, construct_y, read_data


def prepare(data):
    """Same preprocessing as train(): build X, the material score, and drop mate scores."""
    X = np.array(construct_x(data)).reshape(-1, 64, 12)   # [position][square][piece]
    y = np.array(construct_y(data), dtype=float)

    counts = X.sum(axis=1)                                # how many of each piece
    material = np.zeros(len(y))
    for piece_type, value in PIECE_VALUES.items():
        material += (counts[:, piece_type - 1] - counts[:, piece_type + 5]) * value

    keep = np.abs(y - material) < 5000                    # skip mate scores
    return X[keep].reshape(-1, 768), y[keep], material[keep]


def to_tables(coef):
    """12 PSTs straight from Ridge: 0-5 White P N B R Q K, 6-11 Black p n b r q k."""
    tables = coef.reshape(8, 8, 12).transpose(2, 0, 1).copy()   # [piece][rank][file]
    tables[[0, 6], 0] = 0                                 # no pawns on rank 1
    tables[[0, 6], 7] = 0                                 # or rank 8
    return np.clip(tables, -500, 500)


def tables_to_weights(tables):
    """Turn the final PSTs back into a 768 weight vector in X's [square][piece] order"""
    return tables.transpose(1, 2, 0).reshape(768)


def report(name, y_true, y_pred):
    r2 = r2_score(y_true, y_pred)
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(np.mean((y_true - y_pred) ** 2))
    print(f"  {name:<28} R² {r2:6.3f}   MAE {mae:7.1f} cp   RMSE {rmse:7.1f} cp")


if __name__ == "__main__":
    print("Reading data and training Ridge regression model...")
    data = read_data(DATA_FILE, limit=1000000)
    X, y, material = prepare(data)

    # hold out 20% of positions the model never sees during training
    X_tr, X_te, y_tr, y_te, m_tr, m_te = train_test_split(
        X, y, material, test_size=0.2, random_state=0)

    model = Ridge(alpha=100)
    start = time.perf_counter()
    model.fit(X_tr, y_tr - m_tr)                          # learn position only
    fit_time = time.perf_counter() - start

    tables = to_tables(model.coef_)
    weights = tables_to_weights(tables)

    print(f"Training positions: {len(y_tr):,}")
    print(f"Test positions:     {len(y_te):,}")
    print(f"Time to fit Ridge:  {fit_time:.2f} s\n")

    print("Full evaluation vs. Stockfish (held-out positions):")
    report("Material only (baseline)", y_te, m_te)
    report("Material + raw Ridge", y_te, m_te + model.predict(X_te))
    report("Material + final PSTs", y_te, m_te + X_te @ weights)

    print("\nPositional part only (Stockfish score minus material):")
    report("Raw Ridge", y_te - m_te, model.predict(X_te))
    report("Final PSTs", y_te - m_te, X_te @ weights)