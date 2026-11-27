
import pytest

from src.data_loader import prepare_dataset
from src.preprocessing import normalize_minmax
from src.clustering import evaluate_kmeans
from src.cluster_analysis import select_clusters_for_topsis
from src.ahp import calculate_ahp_weights
from src.sensitivity import (
    analyze_weight_sensitivity,
    analyze_orientation_sensitivity,
)
from src.topsis import CRITERIA_TYPES


@pytest.fixture(scope="module")
def spk_inputs():
    df, _ = prepare_dataset()
    normalized, _ = normalize_minmax(df)

    _, models = evaluate_kmeans(normalized)

    _, excluded, eligible = select_clusters_for_topsis(
        df,
        normalized,
        models[5]
    )

    weights, _ = calculate_ahp_weights()

    return eligible, weights


def test_weight_sensitivity_has_12_scenarios(spk_inputs):
    eligible, weights = spk_inputs

    results = analyze_weight_sensitivity(
        eligible,
        weights
    )

    assert len(results) == 12
    assert set(results["perubahan"]) == {0.90, 1.10}
    assert results["spearman"].notna().all()


def test_weight_sensitivity_spearman_range(spk_inputs):
    eligible, weights = spk_inputs

    results = analyze_weight_sensitivity(
        eligible,
        weights
    )

    assert results["spearman"].between(-1, 1).all()


def test_weight_sensitivity_top10_range(spk_inputs):
    eligible, weights = spk_inputs

    results = analyze_weight_sensitivity(
        eligible,
        weights
    )

    assert results["top10_sama"].between(0, 10).all()


def test_orientation_sensitivity_result(spk_inputs):
    eligible, weights = spk_inputs

    results = analyze_orientation_sensitivity(
        eligible,
        weights
    )

    assert len(results) == 1
    assert results.loc[0, "skenario"] == (
        "pendidikan_sd_smp menjadi cost"
    )
    assert -1 <= results.loc[0, "spearman"] <= 1
    assert 0 <= results.loc[0, "top10_sama"] <= 10


def test_sensitivity_does_not_change_default_orientation(spk_inputs):
    eligible, weights = spk_inputs

    original_orientation = CRITERIA_TYPES.copy()

    analyze_weight_sensitivity(eligible, weights)
    analyze_orientation_sensitivity(eligible, weights)

    assert CRITERIA_TYPES == original_orientation
