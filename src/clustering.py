
import numpy as np
import pandas as pd

from sklearn.cluster import KMeans
from sklearn.metrics import (
    silhouette_score,
    davies_bouldin_score,
)


def evaluate_kmeans(
    normalized_df,
    k_values=(2, 3, 4, 5),
    random_state=42,
):
    """
    Menjalankan eksperimen K-Means untuk beberapa nilai K.

    Mengembalikan:
    - results_df: tabel evaluasi setiap K
    - models: dictionary model K-Means berdasarkan nilai K
    """

    X = normalized_df.to_numpy(dtype=float)

    if X.ndim != 2 or X.shape[0] < 2:
        raise ValueError("Data normalisasi tidak valid.")

    if not np.isfinite(X).all():
        raise ValueError("Data mengandung nilai tidak valid.")

    results = []
    models = {}

    for k in k_values:
        if k < 2 or k >= len(X):
            raise ValueError(f"Nilai K tidak valid: {k}")

        model = KMeans(
            n_clusters=k,
            init="random",
            n_init=20,
            max_iter=300,
            algorithm="lloyd",
            random_state=random_state,
        )

        labels = model.fit_predict(X)

        silhouette = silhouette_score(X, labels)
        dbi = davies_bouldin_score(X, labels)

        cluster_sizes = (
            pd.Series(labels)
            .value_counts()
            .sort_index()
        )

        size_description = " | ".join(
            f"{label}: {count}"
            for label, count in cluster_sizes.items()
        )

        results.append({
            "K": k,
            "Silhouette Score": silhouette,
            "Davies-Bouldin Index": dbi,
            "Inertia": model.inertia_,
            "Iterations": model.n_iter_,
            "Cluster Sizes": size_description,
        })

        models[k] = model

    results_df = pd.DataFrame(results)

    return results_df, models
