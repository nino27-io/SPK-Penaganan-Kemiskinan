
import numpy as np

from src.data_loader import prepare_dataset
from src.preprocessing import normalize_minmax
from src.clustering import evaluate_kmeans


def test_kmeans_evaluation():
    df, _ = prepare_dataset()
    normalized_df, _ = normalize_minmax(df)

    results, models = evaluate_kmeans(normalized_df)

    assert results["K"].tolist() == [2, 3, 4, 5]
    assert len(models) == 4


def test_kmeans_labels():
    df, _ = prepare_dataset()
    normalized_df, _ = normalize_minmax(df)

    _, models = evaluate_kmeans(normalized_df)

    for k, model in models.items():
        assert len(model.labels_) == len(df)
        assert len(np.unique(model.labels_)) == k


def test_kmeans_metrics_are_valid():
    df, _ = prepare_dataset()
    normalized_df, _ = normalize_minmax(df)

    results, _ = evaluate_kmeans(normalized_df)

    metric_columns = [
        "Silhouette Score",
        "Davies-Bouldin Index",
        "Inertia",
    ]

    assert np.isfinite(
        results[metric_columns].to_numpy()
    ).all()

    assert results["Inertia"].gt(0).all()
    assert results["Iterations"].gt(0).all()
