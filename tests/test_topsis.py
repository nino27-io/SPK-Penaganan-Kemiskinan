
import numpy as np

from src.data_loader import prepare_dataset
from src.preprocessing import normalize_minmax
from src.clustering import evaluate_kmeans
from src.cluster_analysis import select_clusters_for_topsis
from src.ahp import calculate_ahp_weights
from src.topsis import calculate_topsis


def get_topsis_result():
    df, _ = prepare_dataset()
    normalized_df, _ = normalize_minmax(df)

    _, models = evaluate_kmeans(normalized_df)

    _, _, eligible = select_clusters_for_topsis(
        df,
        normalized_df,
        models[5],
        exclude_count=2,
    )

    weights, _ = calculate_ahp_weights()

    results = calculate_topsis(eligible, weights)

    return results


def test_topsis_result_has_89_alternatives():
    results = get_topsis_result()

    assert len(results) == 89


def test_topsis_preference_range():
    results = get_topsis_result()

    assert results["nilai_preferensi"].between(0, 1).all()


def test_topsis_ranking_is_valid():
    results = get_topsis_result()

    assert results["peringkat"].min() == 1
    assert results["peringkat"].max() <= 89

    assert results["peringkat"].is_monotonic_increasing


def test_topsis_has_no_invalid_values():
    results = get_topsis_result()

    columns = [
        "D_plus",
        "D_minus",
        "nilai_preferensi",
    ]

    assert np.isfinite(results[columns].to_numpy()).all()


def test_topsis_alternative_integrity():
    results = get_topsis_result()

    assert len(results) == 89
    assert results["no"].is_unique
    assert results["kabupaten_kota"].notna().all()


def test_topsis_preference_formula():
    results = get_topsis_result()

    expected = (
        results["D_minus"]
        / (results["D_plus"] + results["D_minus"])
    )

    import numpy as np

    assert np.allclose(
        results["nilai_preferensi"],
        expected,
    )


def test_topsis_cluster_exclusion():
    results = get_topsis_result()

    assert set(results["cluster"].unique()).isdisjoint({2, 4})
