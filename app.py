import io
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.association_engine import mine_association_rules
from src.discretization import prepare_association_data
from src.ingestion import load_dataset
from src.interpreter import translate_rules

DEFAULT_DATA_PATH = Path("data/Dataset_WiFi_Anonim_Clean.xlsx")

st.set_page_config(
    page_title="Analisis Pola WiFi (Asosiasi)",
    page_icon="📡",
    layout="wide",
)


def to_excel_bytes(df: pd.DataFrame) -> bytes:
    """Mengonversi DataFrame hasil analisis menjadi bytes Excel untuk diunduh."""
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Hasil_Aturan_Asosiasi")
    return buffer.getvalue()

def create_template_excel_bytes() -> bytes:
    """Membuat file template Excel kosong dengan 11 kolom wajib + 1 baris contoh."""
    template_data = pd.DataFrame(
        [
            {
                "AP_ID": "AP_0001",
                "Unit_Anon": "Unit_01",
                "Gedung_Anon": "Gedung_01",
                "Area_Deployment": "Indoor",
                "Vendor": "Aruba",
                "Generasi_WiFi": "Wi-Fi 6",
                "Umur_Perangkat_Tahun": 3,
                "Jumlah_AP_Gedung": 12,
                "Avg_Clients": 4.5,
                "Peak_User": 45,
                "Spike_Ratio": 10.0,
            }
        ]
    )
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        template_data.to_excel(writer, index=False, sheet_name="Data_WiFi_Bersih")
    return buffer.getvalue()

def main() -> None:
    st.title("📡 Analisis Aturan Asosiasi Monitoring Access Point WiFi")
    st.caption(
        "Aplikasi Data Mining berbasis **FP-Growth & Apriori** untuk menemukan pola "
        "hubungan antar-perangkat, usia, beban pengguna, dan lonjakan trafik dalam bahasa awam."
    )

    # =========================================================
    # SIDEBAR: Kontrol Pengguna
    # =========================================================
    with st.sidebar:
        st.header("⚙️ Pengaturan Analisis")

        data_source = st.radio(
            "Sumber Dataset",
            options=["Gunakan Data Default (WiFi Anonim)", "Upload File Excel / CSV Baru"],
        )

        uploaded_file = None
        if data_source == "Upload File Excel / CSV Baru":
            st.download_button(
                label="📄 Download Template Excel (.xlsx)",
                data=create_template_excel_bytes(),
                file_name="Template_Dataset_WiFi.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                help="Gunakan template ini agar nama kolom sesuai dengan format yang didukung aplikasi.",
            )
            uploaded_file = st.file_uploader("Pilih file (.xlsx / .csv)", type=["xlsx", "xls", "csv"])

        st.divider()

        algorithm = st.selectbox(
            "Algoritma Data Mining",
            options=["fp-growth", "apriori"],
            format_func=lambda x: "FP-Growth (Direkomendasikan)" if x == "fp-growth" else "Apriori (Pembanding)",
        )

        min_support = st.slider(
            "Minimum Support (Kemunculan)",
            min_value=0.02,
            max_value=0.30,
            value=0.08,
            step=0.01,
            help="Seberapa sering kombinasi kondisi muncul di seluruh data (0.08 = minimal 8%).",
        )

        min_confidence = st.slider(
            "Minimum Confidence (Keyakinan)",
            min_value=0.20,
            max_value=0.95,
            value=0.50,
            step=0.05,
            help="Tingkat kepastian aturan jika kondisi awal terpenuhi (0.50 = minimal 50%).",
        )

        min_lift = st.slider(
            "Minimum Lift Ratio",
            min_value=1.0,
            max_value=5.0,
            value=1.2,
            step=0.1,
            help="Nilai > 1.0 menandakan hubungan positif yang tidak kebetulan.",
        )

        max_len = st.selectbox(
            "Maksimum Panjang Itemset",
            options=[2, 3, 4],
            index=1,
            help="Membatasi jumlah kondisi per aturan agar tetap mudah dibaca.",
        )

    # =========================================================
    # LOAD & PROCESS PIPELINE
    # =========================================================
    try:
        if uploaded_file is not None:
            raw_df = load_dataset(uploaded_file)
        elif data_source == "Gunakan Data Default (WiFi Anonim)":
            raw_df = load_dataset(DEFAULT_DATA_PATH)
        else:
            st.info("Silakan unggah file Excel atau CSV pada panel sebelah kiri.")
            return
    except Exception as exc:
        st.error(f"Gagal memuat dataset: {exc}")
        return

    with st.spinner("Memproses diskritisasi & mengekstrak aturan asosiasi..."):
        disc_df, bool_matrix = prepare_association_data(raw_df)
        rules_df = mine_association_rules(
            transaction_matrix=bool_matrix,
            algorithm=algorithm,
            min_support=min_support,
            min_confidence=min_confidence,
            min_lift=min_lift,
            max_len=max_len,
        )
        readable_df = translate_rules(rules_df)

    # =========================================================
    # KPI RINGKASAN
    # =========================================================
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Perangkat (AP)", f"{len(raw_df):,}")
    col2.metric("Total Aturan Ditemukan", f"{len(readable_df):,}")
    top_lift = f"{readable_df['Lift'].max():.2f}" if not readable_df.empty else "-"
    top_conf = f"{readable_df['Confidence'].max() * 100:.1f}%" if not readable_df.empty else "-"
    col3.metric("Lift Tertinggi", top_lift)
    col4.metric("Confidence Tertinggi", top_conf)

    st.divider()

    # =========================================================
    # TABS UTAMA
    # =========================================================
    tab1, tab2, tab3 = st.tabs(
        [
            "💡 Ringkasan & Pola Utama",
            "📊 Tabel Aturan & Grafik Visual",
            "🔍 Simulasi Data Transaksi",
        ]
    )

    with tab1:
        st.subheader("Interpretasi Bahasa Awam & Rekomendasi Tindakan")
        if readable_df.empty:
            st.warning(
                "Tidak ada aturan yang memenuhi batas parameter saat ini. "
                "Coba turunkan nilai **Minimum Support** atau **Minimum Confidence** di panel kiri."
            )
        else:
            top_n = st.slider("Tampilkan jumlah pola teratas", min_value=3, max_value=min(20, len(readable_df)), value=min(5, len(readable_df)))
            for idx, row in readable_df.head(top_n).iterrows():
                with st.container(border=True):
                    st.markdown(
                        f"**#{idx + 1} · {row['Kekuatan Pola']}** &nbsp;|&nbsp; "
                        f"Support: `{row['Support']*100:.1f}%` &nbsp;·&nbsp; "
                        f"Confidence: `{row['Confidence']*100:.1f}%` &nbsp;·&nbsp; "
                        f"Lift: `{row['Lift']:.2f}`"
                    )
                    st.write(row["Penjelasan Bahasa Awam"])
                    st.info(f"**Saran:** {row['Rekomendasi Tindakan']}")

    with tab2:
        st.subheader("Eksplorasi Visual & Daftar Lengkap Aturan")
        if readable_df.empty:
            st.warning("Belum ada aturan untuk divisualisasikan.")
        else:
            fig = px.scatter(
                readable_df,
                x="Support",
                y="Confidence",
                size="Lift",
                color="Kekuatan Pola",
                hover_data=["Jika (Antecedent)", "Maka (Consequent)", "Lift"],
                title=f"Sebaran Aturan Asosiasi ({algorithm.upper()}) — Support vs Confidence",
            )
            st.plotly_chart(fig, use_container_width=True)

            display_df = readable_df.copy()
            display_df["Support (%)"] = (display_df["Support"] * 100).round(2)
            display_df["Confidence (%)"] = (display_df["Confidence"] * 100).round(2)
            display_df["Lift"] = display_df["Lift"].round(2)
            ordered_cols = [
                "Jika (Antecedent)",
                "Maka (Consequent)",
                "Support (%)",
                "Confidence (%)",
                "Lift",
                "Kekuatan Pola",
                "Penjelasan Bahasa Awam",
                "Rekomendasi Tindakan",
            ]
            st.dataframe(display_df[ordered_cols], use_container_width=True, hide_index=True)

            excel_bytes = to_excel_bytes(display_df[ordered_cols])
            st.download_button(
                label="📥 Download Hasil Analisis (.xlsx)",
                data=excel_bytes,
                file_name=f"Hasil_Asosiasi_WiFi_{algorithm}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )

    with tab3:
        st.subheader("Perbandingan Data Asli vs Hasil Diskritisasi (Itemset)")
        st.write(
            "Algoritma asosiasi membutuhkan data dalam bentuk kategori. "
            "Di bawah ini adalah contoh transformasi 20 baris pertama dari angka mentah ke label kategori:"
        )
        col_raw, col_disc = st.columns(2)
        with col_raw:
            st.markdown("**Data Mentah (Asli)**")
            st.dataframe(raw_df.head(20), use_container_width=True, hide_index=True)
        with col_disc:
            st.markdown("**Data Hasil Diskritisasi (Siap Mining)**")
            st.dataframe(disc_df.head(20), use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()