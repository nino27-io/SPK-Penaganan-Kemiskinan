
from pathlib import Path

import numpy as np
import pandas as pd


# Lokasi dataset
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / (
    "data_kemiskinan_kabupaten_kota_indonesia_timur.xlsx"
)


# Pemetaan kolom dataset
COLUMN_MAPPING = {
    "No": "no",
    "Nama Kabupaten/Kota": "kabupaten_kota",
    "Jumlah Penduduk Miskin": "jpm",
    "P1": "p1",
    "P2": "p2",
    "Pendidikan <SD": "pendidikan_bawah_sd",
    "Tamat SD/SMP": "pendidikan_sd_smp",
    ">=SMA": "pendidikan_sma",
}

CRITERIA_COLUMNS = [
    "jpm",
    "p1",
    "p2",
    "pendidikan_bawah_sd",
    "pendidikan_sd_smp",
    "pendidikan_sma",
]

EDUCATION_COLUMNS = [
    "pendidikan_bawah_sd",
    "pendidikan_sd_smp",
    "pendidikan_sma",
]


def load_dataset(path=DATA_PATH):
    """Membaca dataset dan menyesuaikan nama kolom."""

    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(f"Dataset tidak ditemukan: {path}")

    df_raw = pd.read_excel(path)

    if list(df_raw.columns) != list(COLUMN_MAPPING):
        raise ValueError(
            "Struktur kolom dataset tidak sesuai dengan format sumber."
        )

    df = df_raw.rename(columns=COLUMN_MAPPING).copy()

    df["kabupaten_kota"] = (
        df["kabupaten_kota"].astype("string").str.strip()
    )

    # Konversi angka, termasuk angka dengan tanda koma desimal.
    for column in CRITERIA_COLUMNS:
        df[column] = pd.to_numeric(
            df[column]
            .astype(str)
            .str.strip()
            .str.replace(",", ".", regex=False),
            errors="coerce",
        )

    return df


def validate_dataset(df):
    """Memeriksa kualitas dan konsistensi dataset."""

    total_education = df[EDUCATION_COLUMNS].sum(
        axis=1,
        min_count=len(EDUCATION_COLUMNS),
    )

    audit = {
        "Nilai kosong": int(df.isna().sum().sum()),
        "Nilai tidak terbatas": int(
            np.isinf(
                df[CRITERIA_COLUMNS].to_numpy(dtype=float)
            ).sum()
        ),
        "Baris duplikat": int(df.duplicated().sum()),
        "Nomor duplikat": int(df["no"].duplicated().sum()),
        "Wilayah duplikat": int(
            df["kabupaten_kota"].duplicated().sum()
        ),
        "Nilai negatif": int(
            (df[CRITERIA_COLUMNS] < 0).sum().sum()
        ),
        "P1/P2 di atas 100": int(
            (df[["p1", "p2"]] > 100).sum().sum()
        ),
        "P2 > P1": int((df["p2"] > df["p1"]).sum()),
        "Pendidikan di luar 0-100": int(
            (
                ~df[EDUCATION_COLUMNS]
                .apply(lambda column: column.between(0, 100))
                .all(axis=1)
            ).sum()
        ),
        "Total pendidikan tidak sesuai": int(
            ((total_education - 100).abs() > 0.05).sum()
        ),
        "Nomor tidak berurutan": int(
            df["no"].tolist()
            != list(range(1, len(df) + 1))
        ),
    }

    audit_df = pd.DataFrame(
        audit.items(),
        columns=["Pemeriksaan", "Hasil"],
    )

    errors = {
        name: value
        for name, value in audit.items()
        if value != 0
    }

    if errors:
        raise ValueError(
            f"Dataset belum lolos pemeriksaan kualitas: {errors}"
        )

    return audit_df


def prepare_dataset(path=DATA_PATH):
    """Membaca dan memvalidasi dataset."""

    df = load_dataset(path)
    audit = validate_dataset(df)

    return df, audit
