
import pandas as pd

from sklearn.metrics import silhouette_samples

from src.data_loader import CRITERIA_COLUMNS


VULNERABILITY_INDICATORS = [
    "jpm",
    "p1",
    "p2",
    "pendidikan_bawah_sd",
]


def build_cluster_profile(df, normalized_df, model):
    """
    Membuat profil setiap cluster berdasarkan:
    - Rata-rata kriteria dalam data asli
    - Jumlah wilayah
    - Rata-rata silhouette
    - Jumlah anggota dengan silhouette negatif
    """

    labels = model.labels_
    silhouette_values = silhouette_samples(
        normalized_df.to_numpy(dtype=float),
        labels,
    )

    rows = []

    for cluster_id in sorted(set(labels)):
        mask = labels == cluster_id

        raw_means = (
            df.loc[mask, CRITERIA_COLUMNS]
            .mean()
            .to_dict()
        )

        rows.append({
            "cluster": int(cluster_id),
            "jumlah_wilayah": int(mask.sum()),
            "mean_silhouette": float(
                silhouette_values[mask].mean()
            ),
            "silhouette_negatif": int(
                (silhouette_values[mask] < 0).sum()
            ),
            **raw_means,
        })

    return pd.DataFrame(rows)


def compare_cluster_profiles(
    df,
    normalized_df,
    models,
    k_values=(4, 5),
):
    """
    Membandingkan profil cluster K=4 dan K=5,
    sekaligus melihat perpindahan anggota cluster.
    """

    profiles = {}

    for k in k_values:
        if k not in models:
            raise ValueError(f"Model K={k} tidak tersedia.")

        profiles[k] = build_cluster_profile(
            df,
            normalized_df,
            models[k],
        )

    if len(k_values) != 2:
        raise ValueError(
            "Perbandingan silang memerlukan tepat dua nilai K."
        )

    k1, k2 = k_values

    cross_tab = pd.crosstab(
        pd.Series(models[k1].labels_, name=f"K={k1}"),
        pd.Series(models[k2].labels_, name=f"K={k2}"),
    )

    return profiles, cross_tab


def select_clusters_for_topsis(
    df,
    normalized_df,
    model,
    exclude_count=2,
):
    """
    Menghitung skor kerentanan berdasarkan centroid
    empat indikator, kemudian mengecualikan cluster
    dengan skor kerentanan terendah.
    """

    if not 1 <= exclude_count < model.n_clusters:
        raise ValueError("Jumlah cluster yang dikecualikan tidak valid.")

    labels = pd.Series(
        model.labels_,
        index=df.index,
        name="cluster",
    )

    vulnerability_data = normalized_df[
        VULNERABILITY_INDICATORS
    ].copy()

    vulnerability_data["cluster"] = labels

    vulnerability_profile = (
        vulnerability_data
        .groupby("cluster")[VULNERABILITY_INDICATORS]
        .mean()
    )

    vulnerability_profile["skor_kerentanan"] = (
        vulnerability_profile[VULNERABILITY_INDICATORS]
        .mean(axis=1)
    )

    vulnerability_profile = (
        vulnerability_profile
        .sort_values("skor_kerentanan", ascending=True)
    )

    excluded_clusters = (
        vulnerability_profile
        .head(exclude_count)
        .index
        .tolist()
    )

    eligible_mask = ~labels.isin(excluded_clusters)

    eligible_df = df.loc[eligible_mask].copy()
    eligible_df["cluster"] = labels.loc[eligible_mask]

    return (
        vulnerability_profile,
        excluded_clusters,
        eligible_df,
    )
