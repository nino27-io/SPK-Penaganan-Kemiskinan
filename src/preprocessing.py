
import pandas as pd
from sklearn.preprocessing import MinMaxScaler

from src.data_loader import CRITERIA_COLUMNS


def normalize_minmax(df):
    """
    Melakukan normalisasi Min-Max pada enam kriteria.

    Mengembalikan:
    - DataFrame hasil normalisasi
    - Objek scaler yang telah di-fit
    """

    scaler = MinMaxScaler()

    normalized_values = scaler.fit_transform(
        df[CRITERIA_COLUMNS]
    )

    normalized_df = pd.DataFrame(
        normalized_values,
        columns=CRITERIA_COLUMNS,
        index=df.index,
    )

    return normalized_df, scaler
