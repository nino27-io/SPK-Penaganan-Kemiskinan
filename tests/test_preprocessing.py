
import numpy as np

from src.data_loader import prepare_dataset
from src.preprocessing import normalize_minmax


def test_normalization_shape():
    df, _ = prepare_dataset()
    normalized_df, _ = normalize_minmax(df)

    assert normalized_df.shape == (185, 6)


def test_normalization_range():
    df, _ = prepare_dataset()
    normalized_df, _ = normalize_minmax(df)

    assert normalized_df.min().min() >= -1e-12
    assert normalized_df.max().max() <= 1 + 1e-12


def test_original_data_unchanged():
    df, _ = prepare_dataset()
    original = df.copy()

    normalize_minmax(df)

    assert df.equals(original)


def test_normalization_has_no_invalid_values():
    df, _ = prepare_dataset()
    normalized_df, _ = normalize_minmax(df)

    assert np.isfinite(normalized_df.to_numpy()).all()
