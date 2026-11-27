
import numpy as np
import pandas as pd


CRITERIA_NAMES = [
    "JP",
    "P1",
    "P2",
    "<SD",
    "Tamat SD/SMP",
    ">=SMA",
]

# Matriks perbandingan berpasangan dari notebook eksperimen.
AHP_MATRIX = np.array([
    [1,    3,   5,   1/3, 1,   3],
    [1/3,  1,   3,   1/2, 2,   4],
    [1/5,  1/3, 1,   1/2, 1,   3],
    [3,    2,   2,   1,   3,   5],
    [1,    1/2, 1,   1/3, 1,   3],
    [1/3,  1/4, 1/3, 1/5, 1/3, 1],
], dtype=float)

# Random Index untuk matriks berukuran 6.
RANDOM_INDEX = 1.24


def calculate_ahp_weights(
    matrix=AHP_MATRIX,
    criteria_names=CRITERIA_NAMES,
):
    """
    Menghitung bobot AHP dengan normalisasi kolom
    dan rata-rata setiap baris.

    Menghitung pula Consistency Index dan
    Consistency Ratio.
    """

    matrix = np.asarray(matrix, dtype=float)
    n = matrix.shape[0]

    if matrix.ndim != 2 or matrix.shape[0] != matrix.shape[1]:
        raise ValueError("Matriks AHP harus berbentuk persegi.")

    if n < 2:
        raise ValueError("Ukuran matriks AHP minimal 2.")

    if len(criteria_names) != n:
        raise ValueError("Jumlah nama kriteria tidak sesuai.")

    if not np.isfinite(matrix).all() or (matrix <= 0).any():
        raise ValueError("Matriks AHP harus berisi angka positif dan valid.")

    if not np.allclose(np.diag(matrix), 1.0):
        raise ValueError("Diagonal matriks AHP harus bernilai 1.")

    if not np.allclose(matrix * matrix.T, 1.0):
        raise ValueError("Matriks AHP tidak memenuhi sifat resiprokal.")

    column_sums = matrix.sum(axis=0)

    normalized_matrix = matrix / column_sums

    weights = normalized_matrix.mean(axis=1)

    if not np.isclose(weights.sum(), 1.0):
        raise ValueError("Total bobot AHP tidak sama dengan 1.")

    # Menghitung lambda maksimum menggunakan A x w / w.
    weighted_sum = matrix @ weights
    lambda_values = weighted_sum / weights
    lambda_max = float(lambda_values.mean())

    consistency_index = (
        (lambda_max - n) / (n - 1)
    )

    if n == 2:
        consistency_ratio = 0.0
    else:
        if n != 6:
            raise ValueError(
                "Random Index belum didefinisikan untuk ukuran ini."
            )

        consistency_ratio = (
            consistency_index / RANDOM_INDEX
        )

    weights_df = pd.DataFrame({
        "Kriteria": criteria_names,
        "Bobot": weights,
    })

    consistency = {
        "Lambda Maksimum": lambda_max,
        "Consistency Index": consistency_index,
        "Random Index": RANDOM_INDEX if n == 6 else 0.0,
        "Consistency Ratio": consistency_ratio,
        "Konsisten": consistency_ratio < 0.10,
    }

    return weights_df, consistency
