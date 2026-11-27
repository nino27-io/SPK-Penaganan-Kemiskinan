
from src.data_loader import prepare_dataset
from src.preprocessing import normalize_minmax
from src.clustering import evaluate_kmeans
from src.cluster_analysis import (
    compare_cluster_profiles,
    select_clusters_for_topsis,
)


def get_experiment_data():
    df, _ = prepare_dataset()
    normalized_df, _ = normalize_minmax(df)
    _, models = evaluate_kmeans(normalized_df)

    return df, normalized_df, models


def test_cluster_profiles():
    df, normalized_df, models = get_experiment_data()

    profiles, cross_tab = compare_cluster_profiles(
        df,
        normalized_df,
        models,
    )

    assert set(profiles.keys()) == {4, 5}
    assert len(profiles[4]) == 4
    assert len(profiles[5]) == 5

    assert profiles[4]["jumlah_wilayah"].sum() == 185
    assert profiles[5]["jumlah_wilayah"].sum() == 185

    assert cross_tab.to_numpy().sum() == 185


def test_cluster_exclusion():
    df, normalized_df, models = get_experiment_data()

    profile, excluded, eligible_df = select_clusters_for_topsis(
        df,
        normalized_df,
        models[5],
        exclude_count=2,
    )

    assert len(excluded) == 2
    assert len(eligible_df) == 89
    assert len(eligible_df) < len(df)

    assert "skor_kerentanan" in profile.columns
    assert eligible_df["cluster"].nunique() == 3


def test_excluded_clusters_have_lowest_scores():
    df, normalized_df, models = get_experiment_data()

    profile, excluded, _ = select_clusters_for_topsis(
        df,
        normalized_df,
        models[5],
        exclude_count=2,
    )

    expected_excluded = (
        profile.sort_values("skor_kerentanan")
        .head(2)
        .index.tolist()
    )

    assert set(excluded) == set(expected_excluded)
