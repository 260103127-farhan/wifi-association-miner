from typing import Literal

import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules, fpgrowth

AlgorithmType = Literal["fp-growth", "apriori"]


def mine_association_rules(
    transaction_matrix: pd.DataFrame,
    algorithm: AlgorithmType = "fp-growth",
    min_support: float = 0.08,
    min_confidence: float = 0.50,
    min_lift: float = 1.10,
    max_len: int | None = 3,
) -> pd.DataFrame:
    """Mengekstrak aturan asosiasi menggunakan FP-Growth atau Apriori.

    Args:
        transaction_matrix: DataFrame Boolean hasil dari discretization.py.
        algorithm: Pilihan algoritma ('fp-growth' atau 'apriori').
        min_support: Batas minimum kemunculan kombinasi item (0.0 - 1.0).
        min_confidence: Batas minimum tingkat keyakinan aturan (0.0 - 1.0).
        min_lift: Batas minimum kekuatan korelasi (> 1.0 berarti berkorelasi positif).
        max_len: Jumlah maksimum item dalam satu itemset (agar aturan tetap ringkas).

    Returns:
        DataFrame berisi daftar aturan asosiasi yang sudah diurutkan berdasarkan Lift & Confidence.
    """
    algo = algorithm.lower().strip()
    if algo == "fp-growth":
        freq_itemsets = fpgrowth(
            transaction_matrix,
            min_support=min_support,
            use_colnames=True,
            max_len=max_len,
        )
    elif algo == "apriori":
        freq_itemsets = apriori(
            transaction_matrix,
            min_support=min_support,
            use_colnames=True,
            max_len=max_len,
        )
    else:
        raise ValueError(f"Algoritma tidak dikenal: '{algorithm}'. Gunakan 'fp-growth' atau 'apriori'.")

    if freq_itemsets.empty:
        return _empty_rules_df()

    rules = association_rules(
        freq_itemsets,
        metric="confidence",
        min_threshold=min_confidence,
    )

    if rules.empty:
        return _empty_rules_df()

    # Filter berdasarkan lift ratio & rapikan format frozenset ke string
    rules = rules[rules["lift"] >= min_lift].copy()
    if rules.empty:
        return _empty_rules_df()

    rules["antecedents_str"] = rules["antecedents"].apply(lambda s: ", ".join(sorted(list(s))))
    rules["consequents_str"] = rules["consequents"].apply(lambda s: ", ".join(sorted(list(s))))

    result = rules[
        [
            "antecedents_str",
            "consequents_str",
            "support",
            "confidence",
            "lift",
        ]
    ].rename(
        columns={
            "antecedents_str": "Jika (Antecedent)",
            "consequents_str": "Maka (Consequent)",
            "support": "Support",
            "confidence": "Confidence",
            "lift": "Lift",
        }
    )

    result = (
        result.sort_values(by=["Lift", "Confidence", "Support"], ascending=False)
        .reset_index(drop=True)
    )
    return result


def _empty_rules_df() -> pd.DataFrame:
    """Mengembalikan DataFrame kosong dengan skema standar jika tidak ada aturan ditemukan."""
    return pd.DataFrame(
        columns=["Jika (Antecedent)", "Maka (Consequent)", "Support", "Confidence", "Lift"]
    )


if __name__ == "__main__":
    from discretization import prepare_association_data
    from ingestion import load_dataset

    raw_df = load_dataset("data/Dataset_WiFi_Anonim_Clean.xlsx")
    _, bool_matrix = prepare_association_data(raw_df)

    rules_df = mine_association_rules(
        bool_matrix,
        algorithm="fp-growth",
        min_support=0.08,
        min_confidence=0.50,
        min_lift=1.20,
    )

    print(f"Total aturan ditemukan (FP-Growth): {len(rules_df)}")
    print("\nTop 5 aturan terkuat berdasarkan Lift:")
    print(rules_df.head(5).to_string(index=False))