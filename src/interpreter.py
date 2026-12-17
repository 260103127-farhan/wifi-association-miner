from typing import Dict

import pandas as pd

# Kamus terjemahan item teknis ke frasa bahasa Indonesia yang ramah orang awam
ITEM_LABELS: Dict[str, str] = {
    "Area=Indoor": "berada di dalam ruangan (Indoor)",
    "Area=Outdoor": "berada di luar ruangan (Outdoor)",
    "Vendor=Aruba": "bermerek Aruba",
    "Vendor=Unifi": "bermerek Unifi",
    "Vendor=Cisco": "bermerek Cisco",
    "Gen=Wi-Fi 4 / Wi-Fi 5 (Wave 1)": "menggunakan teknologi lama (Wi-Fi 4/5 Wave 1)",
    "Gen=Wi-Fi 5 (Wave 2)": "menggunakan teknologi Wi-Fi 5 Wave 2",
    "Gen=Wi-Fi 6": "menggunakan teknologi Wi-Fi 6",
    "Gen=Wi-Fi 7": "menggunakan teknologi terbaru (Wi-Fi 7)",
    "Umur=Baru (<=2 Thn)": "berusia baru (≤ 2 tahun)",
    "Umur=Menengah (3-5 Thn)": "berusia menengah (3–5 tahun)",
    "Umur=Lama (>5 Thn)": "berusia lama (> 5 tahun)",
    "Gedung=Sepi (<=10 AP)": "berada di gedung dengan sedikit AP (≤ 10 unit)",
    "Gedung=Sedang (11-25 AP)": "berada di gedung berkepadatan sedang (11–25 AP)",
    "Gedung=Padat (>25 AP)": "berada di gedung padat perangkat (> 25 AP)",
    "AvgClient=Rendah (<=2)": "memiliki rata-rata pengguna harian rendah (≤ 2 klien)",
    "AvgClient=Sedang (2-6)": "memiliki rata-rata pengguna harian sedang (2–6 klien)",
    "AvgClient=Tinggi (>6)": "memiliki rata-rata pengguna harian tinggi (> 6 klien)",
    "Peak=Rendah (<=30)": "memiliki beban puncak rendah (≤ 30 user)",
    "Peak=Sedang (31-75)": "memiliki beban puncak sedang (31–75 user)",
    "Peak=Tinggi (>75)": "memiliki beban puncak tinggi (> 75 user)",
    "Spike=Stabil (<=10x)": "memiliki trafik yang stabil (lonjakan ≤ 10x)",
    "Spike=Sedang (10-25x)": "memiliki lonjakan trafik sedang (10–25x)",
    "Spike=Ekstrem (>25x)": "sering mengalami lonjakan trafik ekstrem (> 25x)",
}


def _humanize_itemset(itemset_str: str) -> str:
    """Mengubah string itemset dipisah koma menjadi frasa bahasa alami."""
    items = [item.strip() for item in itemset_str.split(",") if item.strip()]
    translated = [ITEM_LABELS.get(item, item) for item in items]

    if len(translated) == 1:
        return translated[0]
    if len(translated) == 2:
        return f"{translated[0]} dan {translated[1]}"
    return ", ".join(translated[:-1]) + f", dan {translated[-1]}"


def _generate_recommendation(antecedent: str, consequent: str) -> str:
    """Memberikan saran tindakan operasional sederhana berdasarkan pola yang ditemukan."""
    combined = f"{antecedent}, {consequent}"

    if "Umur=Lama (>5 Thn)" in combined and (
        "AvgClient=Tinggi" in combined or "Peak=Tinggi" in combined
    ):
        return "Prioritas Tinggi: Segera jadwalkan peremajaan/upgrade perangkat karena usia tua namun beban tinggi."

    if "Spike=Ekstrem (>25x)" in combined:
        return "Audit Kapasitas: Area ini rentan lonjakan pengguna mendadak (event/kelas); pertimbangkan load balancing atau penambahan AP."

    if "Gen=Wi-Fi 4 / Wi-Fi 5 (Wave 1)" in combined or "Umur=Lama (>5 Thn)" in combined:
        return "Rencana Peremajaan: Masukkan kelompok perangkat ini ke dalam daftar anggaran upgrade bertahap ke Wi-Fi 6."

    if "Peak=Tinggi (>75)" in combined and "Gedung=Sepi" in combined:
        return "Pemerataan Jaringan: Kepadatan AP di gedung rendah padahal user puncak tinggi; evaluasi penambahan titik AP baru."

    if "Gen=Wi-Fi 6" in combined or "Gen=Wi-Fi 7" in combined or "Umur=Baru" in combined:
        return "Kondisi Baik: Lanjutkan pemantauan rutin dan pertahankan konfigurasi saat ini."

    return "Evaluasi Pola: Gunakan temuan ini sebagai bahan pertimbangan manajemen inventaris dan distribusi jaringan."


def _strength_label(lift: float) -> str:
    """Mengklasifikasikan kekuatan korelasi Lift Ratio ke bahasa awam."""
    if lift >= 3.0:
        return "Sangat Kuat"
    if lift >= 1.8:
        return "Kuat"
    if lift >= 1.2:
        return "Cukup Kuat"
    return "Lemah"


def translate_rules(rules_df: pd.DataFrame) -> pd.DataFrame:
    """Menambahkan kolom penjelasan bahasa awam, kekuatan hubungan, dan rekomendasi."""
    if rules_df.empty:
        return rules_df.copy()

    enriched = rules_df.copy()
    explanations = []
    recommendations = []
    strengths = []

    for row in enriched.itertuples(index=False):
        ant = row[0]  # Jika (Antecedent)
        con = row[1]  # Maka (Consequent)
        supp_pct = row[2] * 100
        conf_pct = row[3] * 100
        lift_val = row[4]

        ant_text = _humanize_itemset(ant)
        con_text = _humanize_itemset(con)

        sentence = (
            f"Jika sebuah Access Point {ant_text}, maka {conf_pct:.1f}% kemungkinan "
            f"perangkat tersebut juga {con_text} "
            f"(ditemukan pada {supp_pct:.1f}% total perangkat)."
        )
        explanations.append(sentence)
        recommendations.append(_generate_recommendation(ant, con))
        strengths.append(_strength_label(lift_val))

    enriched["Kekuatan Pola"] = strengths
    enriched["Penjelasan Bahasa Awam"] = explanations
    enriched["Rekomendasi Tindakan"] = recommendations
    return enriched


if __name__ == "__main__":
    from association_engine import mine_association_rules
    from discretization import prepare_association_data
    from ingestion import load_dataset

    raw_df = load_dataset("data/Dataset_WiFi_Anonim_Clean.xlsx")
    _, bool_matrix = prepare_association_data(raw_df)
    rules = mine_association_rules(bool_matrix, algorithm="fp-growth", min_support=0.08, min_confidence=0.50)
    readable = translate_rules(rules)

    print("Contoh 3 hasil terjemahan bahasa awam:\n")
    for idx, r in readable.head(3).iterrows():
        print(f"{idx+1}. [{r['Kekuatan Pola']} | Lift: {r['Lift']:.2f}]")
        print(f"   Pola : {r['Penjelasan Bahasa Awam']}")
        print(f"   Saran: {r['Rekomendasi Tindakan']}\n")