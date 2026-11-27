
import numpy as np
import pandas as pd

from src.data_loader import CRITERIA_COLUMNS


CRITERIA_TYPES = {
    "jpm": "benefit",
    "p1": "benefit",
    "p2": "benefit",
    "pendidikan_bawah_sd": "benefit",
    "pendidikan_sd_smp": "benefit",
    "pendidikan_sma": "cost",
}


AHP_CRITERIA_ORDER = [
    "JP",
    "P1",
    "P2",
    "<SD",
    "Tamat SD/SMP",
    ">=SMA",
]


def calculate_topsis(alternatives, ahp_weights, criteria_types=None):
    """
    Menghitung peringkat alternatif menggunakan metode TOPSIS.

    Parameters
    ----------
    alternatives : pandas.DataFrame
        Data alternatif yang telah lolos penyaringan cluster.

    ahp_weights : pandas.DataFrame
        Bobot AHP dengan kolom Kriteria dan Bobot.

    criteria_types : dict, optional
        Orientasi setiap kriteria, yaitu benefit atau cost.
        Jika tidak diberikan, menggunakan orientasi dasar.

    Returns
    -------
    pandas.DataFrame
        Hasil perhitungan TOPSIS beserta nilai preferensi
        dan peringkat setiap alternatif.
    """

    # Menggunakan orientasi dasar jika tidak ada skenario khusus.
    if criteria_types is None:
        criteria_types = CRITERIA_TYPES.copy()

    # Validasi data alternatif.
    if alternatives.empty:
        raise ValueError("Data alternatif tidak boleh kosong.")

    if not set(CRITERIA_COLUMNS).issubset(alternatives.columns):
        raise ValueError("Kolom kriteria alternatif tidak lengkap.")

    if "no" not in alternatives.columns:
        raise ValueError("Kolom identitas alternatif 'no' tidak ditemukan.")

    if not alternatives["no"].is_unique:
        raise ValueError("Identitas alternatif harus unik.")

    # Validasi format bobot AHP.
    if not {"Kriteria", "Bobot"}.issubset(ahp_weights.columns):
        raise ValueError("Format bobot AHP tidak sesuai.")

    weights = (
        ahp_weights
        .set_index("Kriteria")["Bobot"]
        .reindex(AHP_CRITERIA_ORDER)
    )

    if weights.isna().any():
        raise ValueError("Bobot AHP tidak lengkap.")

    weights = weights.to_numpy(dtype=float)

    if (
        not np.isfinite(weights).all()
        or (weights < 0).any()
        or not np.isclose(weights.sum(), 1.0)
    ):
        raise ValueError("Bobot AHP tidak valid.")

    # Validasi orientasi kriteria.
    if (
        set(criteria_types.keys()) != set(CRITERIA_COLUMNS)
        or not all(
            value in ("benefit", "cost")
            for value in criteria_types.values()
        )
    ):
        raise ValueError("Orientasi kriteria tidak valid.")

    # Membentuk matriks keputusan.
    X = alternatives[CRITERIA_COLUMNS].to_numpy(dtype=float)

    if not np.isfinite(X).all():
        raise ValueError("Data alternatif mengandung nilai tidak valid.")

    # Normalisasi matriks keputusan dengan metode vektor.
    denominators = np.sqrt((X ** 2).sum(axis=0))

    if (denominators == 0).any():
        raise ValueError("Terdapat kriteria dengan penyebut nol.")

    normalized = X / denominators

    # Matriks normalisasi terbobot.
    weighted = normalized * weights

    # Menentukan solusi ideal positif dan negatif.
    benefit_mask = np.array([
        criteria_types[column] == "benefit"
        for column in CRITERIA_COLUMNS
    ])

    ideal_positive = np.where(
        benefit_mask,
        weighted.max(axis=0),
        weighted.min(axis=0),
    )

    ideal_negative = np.where(
        benefit_mask,
        weighted.min(axis=0),
        weighted.max(axis=0),
    )

    # Menghitung jarak terhadap solusi ideal.
    distance_positive = np.sqrt(
        ((weighted - ideal_positive) ** 2).sum(axis=1)
    )

    distance_negative = np.sqrt(
        ((weighted - ideal_negative) ** 2).sum(axis=1)
    )

    distance_total = distance_positive + distance_negative

    if (distance_total == 0).any():
        raise ValueError("Jarak total TOPSIS bernilai nol.")

    # Menghitung nilai preferensi.
    preference = distance_negative / distance_total

    # Menyusun hasil perhitungan.
    results = alternatives.copy()

    results["D_plus"] = distance_positive
    results["D_minus"] = distance_negative
    results["nilai_preferensi"] = preference

    # Menentukan peringkat berdasarkan nilai preferensi.
    results["peringkat"] = (
        results["nilai_preferensi"]
        .rank(method="min", ascending=False)
        .astype(int)
    )

    results = results.sort_values(
        ["peringkat", "no"]
    ).reset_index(drop=True)

    return results
