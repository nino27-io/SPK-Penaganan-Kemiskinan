
from src.data_loader import prepare_dataset
from src.preprocessing import normalize_minmax
from src.clustering import evaluate_kmeans
from src.cluster_analysis import (
    build_cluster_profile,
    select_clusters_for_topsis,
)
from src.ahp import calculate_ahp_weights
from src.topsis import calculate_topsis
from src.reporting import summarize_topsis_by_cluster
from src.sensitivity import (
    analyze_weight_sensitivity,
    analyze_orientation_sensitivity,
)


def run_spk_pipeline(k_final=5):
    """
    Menjalankan seluruh proses Sistem Pendukung Keputusan
    penentuan prioritas wilayah kemiskinan.

    Tahapan:
    1. Memuat dan memvalidasi dataset.
    2. Melakukan normalisasi Min-Max.
    3. Mengevaluasi clustering K-Means.
    4. Menganalisis profil cluster.
    5. Menyeleksi cluster berdasarkan kerentanan.
    6. Menghitung bobot AHP.
    7. Menghitung peringkat TOPSIS.
    8. Membuat ringkasan hasil.
    9. Melakukan analisis sensitivitas.

    Parameters
    ----------
    k_final : int, default=5
        Jumlah cluster K-Means yang digunakan.

    Returns
    -------
    dict
        Seluruh hasil proses SPK untuk kebutuhan analisis
        dan integrasi aplikasi web.
    """

    # 1. Memuat dan memvalidasi dataset.
    df, audit = prepare_dataset()

    if df.empty:
        raise ValueError("Dataset tidak boleh kosong.")

    # 2. Normalisasi data menggunakan Min-Max Scaling.
    normalized_df, scaler = normalize_minmax(df)

    # 3. Evaluasi dan pembentukan model K-Means.
    clustering_evaluation, models = evaluate_kmeans(
        normalized_df
    )

    if k_final not in models:
        raise ValueError(
            f"Model K-Means K={k_final} tidak tersedia."
        )

    selected_model = models[k_final]

    # 4. Analisis profil cluster.
    cluster_profiles = build_cluster_profile(
        df,
        normalized_df,
        selected_model,
    )

    # 5. Seleksi cluster berdasarkan skor kerentanan.
    (
        vulnerability_profile,
        excluded_clusters,
        eligible,
    ) = select_clusters_for_topsis(
        df,
        normalized_df,
        selected_model,
        exclude_count=2,
    )

    if eligible.empty:
        raise ValueError(
            "Tidak terdapat alternatif yang dapat diproses TOPSIS."
        )

    # 6. Menghitung bobot AHP dan konsistensi matriks.
    ahp_weights, ahp_consistency = calculate_ahp_weights()

    # 7. Menghitung hasil pemeringkatan TOPSIS.
    topsis_results = calculate_topsis(
        eligible,
        ahp_weights,
    )

    if topsis_results.empty:
        raise ValueError("Hasil perhitungan TOPSIS kosong.")

    # 8. Membuat ringkasan hasil TOPSIS berdasarkan cluster.
    cluster_summary = summarize_topsis_by_cluster(
        topsis_results
    )

    # 9. Analisis sensitivitas perubahan bobot AHP.
    weight_sensitivity = analyze_weight_sensitivity(
        eligible,
        ahp_weights,
    )

    # 10. Analisis sensitivitas perubahan orientasi kriteria.
    orientation_sensitivity = analyze_orientation_sensitivity(
        eligible,
        ahp_weights,
    )

    # 11. Validasi hasil akhir.
    if not topsis_results["nilai_preferensi"].between(
        0, 1
    ).all():
        raise ValueError(
            "Terdapat nilai preferensi TOPSIS di luar rentang 0–1."
        )

    if not topsis_results["no"].is_unique:
        raise ValueError(
            "Terdapat identitas alternatif yang duplikat."
        )

    if set(excluded_clusters).intersection(
        set(topsis_results["cluster"].unique())
    ):
        raise ValueError(
            "Cluster yang dikecualikan masih muncul dalam hasil TOPSIS."
        )

    # 12. Mengembalikan seluruh hasil pipeline.
    return {
        "dataset": df,
        "audit": audit,
        "normalized_data": normalized_df,
        "scaler": scaler,
        "clustering_evaluation": clustering_evaluation,
        "cluster_profiles": cluster_profiles,
        "vulnerability_profile": vulnerability_profile,
        "excluded_clusters": excluded_clusters,
        "eligible_alternatives": eligible,
        "ahp_weights": ahp_weights,
        "ahp_consistency": ahp_consistency,
        "topsis_results": topsis_results,
        "cluster_summary": cluster_summary,
        "weight_sensitivity": weight_sensitivity,
        "orientation_sensitivity": orientation_sensitivity,
    }
