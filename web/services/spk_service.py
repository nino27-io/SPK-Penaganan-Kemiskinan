
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd

from src.data_loader import (
    DATA_PATH,
    CRITERIA_COLUMNS,
    prepare_dataset,
)
from src.preprocessing import normalize_minmax
from src.clustering import evaluate_kmeans
from src.cluster_analysis import build_cluster_profile
from src.ahp import (
    AHP_MATRIX,
    CRITERIA_NAMES,
    calculate_ahp_weights,
)
from src.topsis import calculate_topsis


# Penyimpanan sementara workflow selama server berjalan.
_WORKFLOWS = {}

VULNERABILITY_INDICATORS = [
    "jpm",
    "p1",
    "p2",
    "pendidikan_bawah_sd",
]

CRITERIA_LABELS = {
    "jpm": "Jumlah Penduduk Miskin",
    "p1": "Indeks Kedalaman Kemiskinan (P1)",
    "p2": "Indeks Keparahan Kemiskinan (P2)",
    "pendidikan_bawah_sd": "Pendidikan di Bawah SD",
    "pendidikan_sd_smp": "Tamat SD/SMP",
    "pendidikan_sma": "Pendidikan >= SMA",
}

DEFAULT_CRITERIA_TYPES = {
    "jpm": "benefit",
    "p1": "benefit",
    "p2": "benefit",
    "pendidikan_bawah_sd": "benefit",
    "pendidikan_sd_smp": "benefit",
    "pendidikan_sma": "cost",
}


def create_workflow(dataset_path=DATA_PATH, filename="Dataset bawaan"):
    """Memuat, memvalidasi, menormalisasi, dan mengevaluasi dataset."""

    df, audit = prepare_dataset(dataset_path)

    normalized_df, scaler = normalize_minmax(df)

    evaluation, models = evaluate_kmeans(
        normalized_df,
        k_values=(2, 3, 4, 5),
        random_state=42,
    )

    workflow_id = str(uuid4())

    _WORKFLOWS[workflow_id] = {
        "workflow_id": workflow_id,
        "filename": filename,
        "dataset": df,
        "audit": audit,
        "normalized": normalized_df,
        "scaler": scaler,
        "evaluation": evaluation,
        "models": models,
        "selected_k": None,
        "cluster_profiles": None,
        "selected_clusters": None,
        "alternatives": None,
        "ahp_weights": None,
        "ahp_consistency": None,
        "criteria_types": None,
        "topsis_results": None,
    }

    return workflow_id


def get_workflow(workflow_id):
    """Mengambil data workflow berdasarkan ID."""

    if not workflow_id or workflow_id not in _WORKFLOWS:
        raise ValueError(
            "Sesi analisis tidak ditemukan. Silakan mulai dari input dataset."
        )

    return _WORKFLOWS[workflow_id]


def get_evaluation_data(workflow_id):
    state = get_workflow(workflow_id)

    return {
        "filename": state["filename"],
        "total_wilayah": len(state["dataset"]),
        "audit": state["audit"].to_dict(orient="records"),
        "evaluation": state["evaluation"].to_dict(orient="records"),
    }


def select_k(workflow_id, selected_k):
    """Memilih K dan membangun profil cluster."""

    state = get_workflow(workflow_id)

    selected_k = int(selected_k)

    if selected_k not in state["models"]:
        raise ValueError("Nilai K tidak tersedia dalam hasil evaluasi.")

    model = state["models"][selected_k]

    df = state["dataset"].copy()
    normalized = state["normalized"]

    df["cluster"] = model.labels_

    profiles = build_cluster_profile(
        df,
        normalized,
        model,
    )

    # Menghitung skor kerentanan berdasarkan rata-rata indikator
    # yang telah dinormalisasi. Skor ini bukan ukuran kualitas cluster.
    vulnerability_rows = []

    for cluster_id in sorted(df["cluster"].unique()):
        mask = model.labels_ == cluster_id

        score = normalized.loc[
            mask,
            VULNERABILITY_INDICATORS,
        ].mean().mean()

        vulnerability_rows.append({
            "cluster": int(cluster_id),
            "skor_kerentanan": float(score),
        })

    vulnerability_df = pd.DataFrame(vulnerability_rows)

    profiles = profiles.merge(
        vulnerability_df,
        on="cluster",
        how="left",
    )

    profiles = profiles.sort_values("cluster").reset_index(drop=True)

    state["selected_k"] = selected_k
    state["clustered_dataset"] = df
    state["cluster_profiles"] = profiles
    state["selected_clusters"] = None
    state["alternatives"] = None
    state["ahp_weights"] = None
    state["ahp_consistency"] = None
    state["topsis_results"] = None

    return profiles


def get_cluster_data(workflow_id):
    state = get_workflow(workflow_id)

    if state["selected_k"] is None:
        raise ValueError("Pilih nilai K terlebih dahulu.")

    return {
        "filename": state["filename"],
        "selected_k": state["selected_k"],
        "total_wilayah": len(state["dataset"]),
        "profiles": state["cluster_profiles"].to_dict(orient="records"),
    }


def select_clusters(workflow_id, cluster_ids):
    """Memilih cluster yang akan menjadi alternatif TOPSIS."""

    state = get_workflow(workflow_id)

    if state["cluster_profiles"] is None:
        raise ValueError("Profil cluster belum tersedia.")

    valid_clusters = set(
        state["cluster_profiles"]["cluster"].astype(int).tolist()
    )

    selected = sorted(set(int(value) for value in cluster_ids))

    if not selected:
        raise ValueError("Pilih minimal satu cluster.")

    if not set(selected).issubset(valid_clusters):
        raise ValueError("Terdapat cluster yang tidak valid.")

    df = state["clustered_dataset"]

    alternatives = df[df["cluster"].isin(selected)].copy()

    if alternatives.empty:
        raise ValueError("Tidak ada alternatif dari cluster yang dipilih.")

    state["selected_clusters"] = selected
    state["alternatives"] = alternatives
    state["ahp_weights"] = None
    state["ahp_consistency"] = None
    state["topsis_results"] = None

    return len(alternatives)


def get_ahp_initial_data():
    """Mengambil nilai segitiga atas matriks AHP awal."""

    values = {}

    for i in range(6):
        for j in range(i + 1, 6):
            values[f"m_{i}_{j}"] = float(AHP_MATRIX[i][j])

    return values


def build_ahp_matrix(form_data):
    """Membangun matriks resiprokal dari input segitiga atas."""

    matrix = np.ones((6, 6), dtype=float)

    for i in range(6):
        for j in range(i + 1, 6):
            key = f"m_{i}_{j}"

            try:
                value = float(form_data.get(key, ""))
            except (TypeError, ValueError):
                raise ValueError(
                    f"Nilai perbandingan {CRITERIA_NAMES[i]} dan "
                    f"{CRITERIA_NAMES[j]} harus berupa angka."
                )

            if not np.isfinite(value) or value <= 0:
                raise ValueError(
                    "Nilai perbandingan AHP harus berupa angka positif."
                )

            matrix[i, j] = value
            matrix[j, i] = 1.0 / value

    return matrix


def calculate_ranking(workflow_id, form_data):
    """Menghitung bobot AHP dan perankingan TOPSIS."""

    state = get_workflow(workflow_id)

    if state["alternatives"] is None:
        raise ValueError("Alternatif TOPSIS belum dipilih.")

    matrix = build_ahp_matrix(form_data)

    weights, consistency = calculate_ahp_weights(
        matrix=matrix,
        criteria_names=CRITERIA_NAMES,
    )

    if not consistency["Konsisten"]:
        state["ahp_weights"] = weights
        state["ahp_consistency"] = consistency
        raise ValueError(
            "Matriks AHP belum konsisten. Perbaiki perbandingan "
            "hingga Consistency Ratio kurang dari 0,10."
        )

    criteria_types = {}

    for criterion in CRITERIA_COLUMNS:
        selected_type = form_data.get(f"type_{criterion}")

        if selected_type not in ("benefit", "cost"):
            raise ValueError(
                f"Jenis kriteria {CRITERIA_LABELS[criterion]} tidak valid."
            )

        criteria_types[criterion] = selected_type

    alternatives = state["alternatives"].copy()

    results = calculate_topsis(
        alternatives=alternatives,
        ahp_weights=weights,
        criteria_types=criteria_types,
    )

    results = results.sort_values(
        "peringkat",
        ascending=True,
    ).reset_index(drop=True)

    state["ahp_weights"] = weights
    state["ahp_consistency"] = consistency
    state["criteria_types"] = criteria_types
    state["topsis_results"] = results

    return {
        "weights": weights,
        "consistency": consistency,
        "criteria_types": criteria_types,
        "results": results,
    }


def get_ranking_data(workflow_id):
    state = get_workflow(workflow_id)

    if state["topsis_results"] is None:
        raise ValueError("Hasil perankingan belum tersedia.")

    results = state["topsis_results"].copy()

    return {
        "filename": state["filename"],
        "selected_k": state["selected_k"],
        "selected_clusters": state["selected_clusters"],
        "total_wilayah": len(state["dataset"]),
        "total_alternatif": len(results),
        "weights": state["ahp_weights"].to_dict(orient="records"),
        "consistency": state["ahp_consistency"],
        "criteria_types": state["criteria_types"],
        "results": results.to_dict(orient="records"),
        "top_10": results.head(10).to_dict(orient="records"),
    }
