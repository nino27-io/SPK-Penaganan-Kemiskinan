
import numpy as np

from src.ahp import (
    AHP_MATRIX,
    calculate_ahp_weights,
)


def test_ahp_weights_sum_to_one():
    weights, _ = calculate_ahp_weights()

    assert np.isclose(weights["Bobot"].sum(), 1.0)


def test_ahp_matrix_is_reciprocal():
    assert np.allclose(AHP_MATRIX * AHP_MATRIX.T, 1.0)


def test_ahp_has_six_criteria():
    weights, _ = calculate_ahp_weights()

    assert len(weights) == 6


def test_ahp_consistency():
    _, consistency = calculate_ahp_weights()

    assert consistency["Consistency Ratio"] < 0.10
    assert consistency["Konsisten"] is True


def test_ahp_weights_match_reference():
    weights, _ = calculate_ahp_weights()

    expected = np.array([
        0.232261,
        0.177697,
        0.102424,
        0.321312,
        0.119383,
        0.046923,
    ])

    assert np.allclose(
        weights["Bobot"].to_numpy(),
        expected,
        atol=1e-5,
    )