
from io import BytesIO
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd

from src.data_loader import (
    DATA_PATH,
    COLUMN_MAPPING,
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


# Skala Saaty untuk dropdown penilaian perbandingan AHP.
SAATY_SCALE = [
    (1, "1 — Sama penting"),
    (2, "2 — Antara sama dan sedikit lebih penting"),
    (3, "3 — Sedikit lebih penting"),
    (4, "4 — Antara sedikit dan jelas lebih penting"),
    (5, "5 — Jelas lebih penting"),
    (6, "6 — Antara jelas dan sangat penting"),
    (7, "7 — Sangat penting"),
    (8, "8 — Antara sangat dan mutlak penting"),
    (9, "9 — Mutlak penting"),
]


def generate_template_dataset():
    """Membangun berkas Excel template dataset yang lolos validasi.

    Header dan urutan kolom identik dengan data sumber agar
    load_dataset() dan validate_dataset() dapat memproses berkas ini.
    """

    example_rows = [
        {
            "No": 1,
            "Nama Kabupaten/Kota": "CONTOH - Wilayah A (ganti dengan data asli)",
            "Jumlah Penduduk Miskin": 15.20,
            "P1": 0.85,
            "P2": 0.18,
            "Pendidikan <SD": 18.45,
            "Tamat SD/SMP": 52.30,
            ">=SMA": 29.25,
        },
        {
            "No": 2,
            "Nama Kabupaten/Kota": "CONTOH - Wilayah B (ganti dengan data asli)",
            "Jumlah Penduduk Miskin": 22.75,
            "P1": 1.24,
            "P2": 0.31,
            "Pendidikan <SD": 24.10,
            "Tamat SD/SMP": 41.60,
            ">=SMA": 34.30,
        },
        {
            "No": 3,
            "Nama Kabupaten/Kota": "CONTOH - Wilayah C (ganti dengan data asli)",
            "Jumlah Penduduk Miskin": 9.80,
            "P1": 0.62,
            "P2": 0.12,
            "Pendidikan <SD": 12.30,
            "Tamat SD/SMP": 48.70,
            ">=SMA": 39.00,
        },
        {
            "No": 4,
            "Nama Kabupaten/Kota": "CONTOH - Wilayah D (ganti dengan data asli)",
            "Jumlah Penduduk Miskin": 30.40,
            "P1": 1.55,
            "P2": 0.42,
            "Pendidikan <SD": 28.50,
            "Tamat SD/SMP": 45.20,
            ">=SMA": 26.30,
        },
        {
            "No": 5,
            "Nama Kabupaten/Kota": "CONTOH - Wilayah E (ganti dengan data asli)",
            "Jumlah Penduduk Miskin": 12.15,
            "P1": 0.74,
            "P2": 0.15,
            "Pendidikan <SD": 16.00,
            "Tamat SD/SMP": 50.00,
            ">=SMA": 34.00,
        },
        {
            "No": 6,
            "Nama Kabupaten/Kota": "CONTOH - Wilayah F (ganti dengan data asli)",
            "Jumlah Penduduk Miskin": 18.60,
            "P1": 1.05,
            "P2": 0.27,
            "Pendidikan <SD": 20.80,
            "Tamat SD/SMP": 47.50,
            ">=SMA": 31.70,
        },
    ]

    template_df = pd.DataFrame(
        example_rows,
        columns=list(COLUMN_MAPPING),
    )

    buffer = BytesIO()

    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        template_df.to_excel(
            writer,
            index=False,
            sheet_name="Dataset",
        )

    buffer.seek(0)

    return buffer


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


def calculate_ahp_step(workflow_id, form_data):
    """Menghitung bobot AHP dan uji konsistensi matriks (CR)."""

    state = get_workflow(workflow_id)

    if state["alternatives"] is None:
        raise ValueError("Wilayah sasaran belum ditetapkan.")

    matrix = build_ahp_matrix(form_data)

    weights, consistency = calculate_ahp_weights(
        matrix=matrix,
        criteria_names=CRITERIA_NAMES,
    )

    # Simpan nilai form input agar matriks tetap terisi
    form_values = {}
    for i in range(6):
        for j in range(i + 1, 6):
            key = f"m_{i}_{j}"
            if key in form_data:
                try:
                    form_values[key] = float(form_data[key])
                except (ValueError, TypeError):
                    pass
    state["ahp_matrix"] = matrix
    state["ahp_matrix_values"] = form_values
    state["ahp_form_values"] = form_values
    state["ahp_weights"] = weights
    state["ahp_consistency"] = consistency
    # Reset hasil TOPSIS jika preferensi kebijakan diubah
    state["criteria_types"] = None
    state["topsis_results"] = None

    return {
        "weights": weights,
        "consistency": consistency,
    }


def calculate_topsis_step(workflow_id, form_data):
    """Menghitung perankingan TOPSIS dengan bobot AHP yang sudah konsisten."""

    state = get_workflow(workflow_id)

    if state["alternatives"] is None:
        raise ValueError("Wilayah sasaran belum ditetapkan.")

    weights = state.get("ahp_weights")
    consistency = state.get("ahp_consistency")

    if weights is None or consistency is None or not consistency.get("Konsisten"):
        raise ValueError(
            "Matriks AHP belum konsisten. Lakukan Uji Konsistensi Matriks terlebih dahulu."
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

    state["criteria_types"] = criteria_types
    state["topsis_results"] = results

    return {
        "weights": weights,
        "consistency": consistency,
        "criteria_types": criteria_types,
        "results": results,
    }


def calculate_ranking(workflow_id, form_data):
    """Kompatibilitas legacy: hitung AHP + TOPSIS dalam satu langkah."""

    ahp_result = calculate_ahp_step(workflow_id, form_data)
    if not ahp_result["consistency"]["Konsisten"]:
        raise ValueError(
            "Matriks AHP belum konsisten. Perbaiki perbandingan "
            "hingga Consistency Ratio kurang dari 0,10."
        )

    return calculate_topsis_step(workflow_id, form_data)


def get_ahp_state(workflow_id):
    """Mengambil state AHP untuk ditampilkan pada halaman konfigurasi.

    Menyertakan nilai matriks terakhir, bobot prioritas, dan hasil
    Uji Konsistensi Matriks (CR) agar tampilan tetap konsisten
    saat pengguna berpindah halaman.
    """
    state = get_workflow(workflow_id)

    weights = state.get("ahp_weights")
    consistency = state.get("ahp_consistency")

    if weights is not None:
        weights_records = weights.to_dict(orient="records")
    else:
        weights_records = None

    # Format angka mengikuti karakter tiap metrik AHP.
    metric_formats = [
        ("Lambda Maksimum", "%.6f"),
        ("Consistency Index", "%.6f"),
        ("Random Index", "%.4f"),
        ("Consistency Ratio", "%.6f"),
    ]

    consistency_records = []

    if consistency:
        for nama, pola in metric_formats:
            if nama in consistency:
                consistency_records.append(
                    {
                        "nama": nama,
                        "nilai": float(consistency[nama]),
                        "format": pola,
                    }
                )

    return {
        "initial_values": state.get("ahp_form_values")
        or get_ahp_initial_data(),
        "matrix_values": state.get("ahp_matrix_values"),
        "consistency": consistency,
        "consistency_records": consistency_records,
        "is_consistent": bool(consistency and consistency.get("Konsisten")),
        "cr_value": (
            float(consistency["Consistency Ratio"]) if consistency else None
        ),
        "weights": weights_records,
    }


def get_topsis_state(workflow_id):
    """Mengambil state TOPSIS; memastikan AHP sudah konsisten."""

    state = get_workflow(workflow_id)

    weights = state.get("ahp_weights")
    consistency = state.get("ahp_consistency")

    if (
        weights is None
        or consistency is None
        or not consistency.get("Konsisten")
    ):
        raise ValueError(
            "Matriks AHP belum konsisten. Selesaikan Uji Konsistensi Matriks di halaman AHP terlebih dahulu."
        )

    criteria_types = state.get("criteria_types") or DEFAULT_CRITERIA_TYPES.copy()
    alternatives = state["alternatives"].copy()

    # Kolom ringkas untuk review alternatif (urutan asli dipertahankan).
    alt_columns = [
        "no",
        "kabupaten_kota",
        "cluster",
        "jpm",
        "p1",
        "p2",
        "pendidikan_bawah_sd",
        "pendidikan_sd_smp",
        "pendidikan_sma",
    ]
    available_cols = [c for c in alt_columns if c in alternatives.columns]
    alternatives_records = alternatives[available_cols].to_dict(orient="records")

    return {
        "weights": weights.to_dict(orient="records"),
        "consistency": consistency,
        "is_consistent": True,
        "criteria_types": criteria_types,
        "total_alternatif": len(alternatives),
        "selected_clusters": state.get("selected_clusters") or [],
        "alternatives": alternatives_records,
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
