from pathlib import Path
from typing import IO, Union

import pandas as pd

REQUIRED_COLUMNS = [
    "AP_ID",
    "Unit_Anon",
    "Gedung_Anon",
    "Area_Deployment",
    "Vendor",
    "Generasi_WiFi",
    "Umur_Perangkat_Tahun",
    "Jumlah_AP_Gedung",
    "Avg_Clients",
    "Peak_User",
    "Spike_Ratio",
]

DEFAULT_SHEET_NAME = "Data_WiFi_Bersih"


def load_dataset(
    source: Union[str, Path, IO[bytes]],
    sheet_name: str = DEFAULT_SHEET_NAME,
) -> pd.DataFrame:
    """Memuat dataset monitoring WiFi dari file Excel atau CSV.

    Args:
        source: Path file lokal atau file-like object dari upload Streamlit.
        sheet_name: Nama sheet yang dibaca untuk file Excel.

    Returns:
        DataFrame bersih yang sudah tervalidasi kolom wajibnya.

    Raises:
        ValueError: Jika format file tidak didukung atau kolom wajib tidak lengkap.
    """
    if isinstance(source, (str, Path)):
        path = Path(source)
        suffix = path.suffix.lower()
        if not path.exists():
            raise FileNotFoundError(f"File tidak ditemukan: {path}")
        if suffix in {".xlsx", ".xls"}:
            df = _read_excel_safe(path, sheet_name)
        elif suffix == ".csv":
            df = pd.read_csv(path)
        else:
            raise ValueError(f"Format file tidak didukung: {suffix}. Gunakan .xlsx atau .csv")
    else:
        name = getattr(source, "name", "").lower()
        if name.endswith(".csv"):
            df = pd.read_csv(source)
        else:
            df = _read_excel_safe(source, sheet_name)

    validate_schema(df)
    return clean_basic(df)


def _read_excel_safe(source: Union[Path, IO[bytes]], sheet_name: str) -> pd.DataFrame:
    """Membaca sheet target; jika tidak ada, otomatis fallback ke sheet pertama."""
    excel_file = pd.ExcelFile(source)
    target_sheet = sheet_name if sheet_name in excel_file.sheet_names else excel_file.sheet_names[0]
    return pd.read_excel(excel_file, sheet_name=target_sheet)


def validate_schema(df: pd.DataFrame) -> None:
    """Memastikan seluruh kolom wajib tersedia di dalam DataFrame."""
    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_cols:
        raise ValueError(
            "Kolom wajib berikut tidak ditemukan di dataset: " + ", ".join(missing_cols)
        )


def clean_basic(df: pd.DataFrame) -> pd.DataFrame:
    """Membersihkan spasi berlebih pada kolom teks dan menghapus baris kosong total."""
    cleaned = df.copy()
    text_cols = [
        "AP_ID",
        "Unit_Anon",
        "Gedung_Anon",
        "Area_Deployment",
        "Vendor",
        "Generasi_WiFi",
    ]
    for col in text_cols:
        cleaned[col] = cleaned[col].astype(str).str.strip()

    cleaned = cleaned.dropna(how="all").reset_index(drop=True)
    return cleaned


if __name__ == "__main__":
    sample_path = Path("data/Dataset_WiFi_Anonim_Clean.xlsx")
    data = load_dataset(sample_path)
    print(f"Berhasil memuat {len(data)} baris dan {len(data.columns)} kolom.")
    print(data.head(3).to_string(index=False))