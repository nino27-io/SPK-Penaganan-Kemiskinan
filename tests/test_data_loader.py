
from src.data_loader import prepare_dataset


def test_dataset_loads_successfully():
    df, audit = prepare_dataset()

    assert len(df) == 185
    assert len(df.columns) == 8
    assert audit["Hasil"].eq(0).all()


def test_dataset_has_six_criteria():
    df, _ = prepare_dataset()

    criteria = [
        "jpm",
        "p1",
        "p2",
        "pendidikan_bawah_sd",
        "pendidikan_sd_smp",
        "pendidikan_sma",
    ]

    assert all(column in df.columns for column in criteria)
