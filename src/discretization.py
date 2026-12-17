from pathlib import Path
from typing import Dict, List, Tuple, Union

import pandas as pd
import yaml

DEFAULT_CONFIG_PATH = Path("configs/binning_rules.yaml")

# Pemetaan nama key di YAML ke nama kolom asli di DataFrame
COLUMN_MAP: Dict[str, str] = {
    "umur_perangkat_tahun": "Umur_Perangkat_Tahun",
    "jumlah_ap_gedung": "Jumlah_AP_Gedung",
    "avg_clients": "Avg_Clients",
    "peak_user": "Peak_User",
    "spike_ratio": "Spike_Ratio",
}

CATEGORICAL_PREFIXES: Dict[str, str] = {
    "Area_Deployment": "Area",
    "Vendor": "Vendor",
    "Generasi_WiFi": "Gen",
}


def load_binning_rules(config_path: Union[str, Path] = DEFAULT_CONFIG_PATH) -> dict:
    """Membaca aturan diskritisasi dari file YAML."""
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"File konfigurasi tidak ditemukan: {path}")
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def discretize_dataframe(
    df: pd.DataFrame,
    config_path: Union[str, Path] = DEFAULT_CONFIG_PATH,
    selected_features: List[str] | None = None,
) -> pd.DataFrame:
    """Mengubah dataset mentah menjadi tabel itemset kategorikal yang mudah dibaca.

    Args:
        df: DataFrame bersih dari modul ingestion.
        config_path: Path ke file binning_rules.yaml.
        selected_features: Opsional daftar kolom yang ingin disertakan.

    Returns:
        DataFrame berisi AP_ID dan kolom-kolom itemset kategorikal.
    """
    rules = load_binning_rules(config_path)
    result = pd.DataFrame({"AP_ID": df["AP_ID"]})

    # 1. Tambahkan kolom kategorikal dengan prefix rapi
    for col, prefix in CATEGORICAL_PREFIXES.items():
        if col in df.columns and (selected_features is None or col in selected_features):
            result[col] = f"{prefix}=" + df[col].astype(str).str.strip()

    # 2. Diskritisasi kolom numerik berdasarkan YAML
    for yaml_key, col_name in COLUMN_MAP.items():
        if yaml_key not in rules or col_name not in df.columns:
            continue
        if selected_features is not None and col_name not in selected_features:
            continue

        rule = rules[yaml_key]
        binned = pd.cut(
            df[col_name],
            bins=rule["bins"],
            labels=rule["labels"],
            include_lowest=True,
        )
        result[col_name] = binned.astype(str)

    return result


def to_transaction_matrix(df_discretized: pd.DataFrame) -> pd.DataFrame:
    """Mengonversi tabel itemset kategorikal menjadi matriks Boolean (One-Hot) untuk mlxtend.

    Args:
        df_discretized: Output dari fungsi discretize_dataframe().

    Returns:
        DataFrame Boolean di mana setiap kolom adalah 1 item unik.
    """
    item_cols = [col for col in df_discretized.columns if col != "AP_ID"]
    onehot = pd.get_dummies(
        df_discretized[item_cols],
        prefix="",
        prefix_sep="",
        dtype=bool,
    )
    return onehot


def prepare_association_data(
    df: pd.DataFrame,
    config_path: Union[str, Path] = DEFAULT_CONFIG_PATH,
    selected_features: List[str] | None = None,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Pipeline lengkap: mengembalikan (df_discretized, transaction_matrix)."""
    df_disc = discretize_dataframe(df, config_path=config_path, selected_features=selected_features)
    matrix = to_transaction_matrix(df_disc)
    return df_disc, matrix


if __name__ == "__main__":
    from ingestion import load_dataset

    raw_df = load_dataset("data/Dataset_WiFi_Anonim_Clean.xlsx")
    disc_df, bool_matrix = prepare_association_data(raw_df)

    print(f"Berhasil diskritisasi: {disc_df.shape[0]} transaksi, {disc_df.shape[1] - 1} atribut.")
    print(f"Dimensi matriks Boolean untuk mlxtend: {bool_matrix.shape}")
    print("\nContoh 3 baris hasil diskritisasi:")
    print(disc_df.head(3).to_string(index=False))