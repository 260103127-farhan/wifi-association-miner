# 🏗️ Arsitektur Sistem & Alur Pemrosesan Data

Dokumen ini menjelaskan desain arsitektur modular aplikasi **WiFi Infrastructure Association Rule Miner** agar pengembangan kode oleh tim tetap terstruktur, bersih, dan mudah dipelihara (*maintainable*).

---

## 1. Prinsip Desain: *Separation of Concerns*
Aplikasi dibagi menjadi **4 lapisan (layer) utama** sehingga setiap anggota kelompok dapat mengerjakan bagiannya tanpa saling bertabrakan:

1. **Configuration Layer (`configs/`):** Menyimpan aturan batas pengelompokan angka (*binning thresholds*) dan template kalimat rekomendasi agar mudah diubah tanpa menyentuh kode Python.
2. **Data & Engine Layer (`src/`):** Kumpulan modul Python murni (*pure functions*) yang menangani pembacaan data, diskritisasi, eksekusi algoritma asosiasi, dan penerjemahan hasil. Tidak mengandung kode tampilan UI.
3. **Presentation Layer (`app.py`):** Antarmuka berbasis **Streamlit** yang bertugas menangkap input pengguna (*slider*, unggah file) dan menampilkan visualisasi serta hasil dari `src/`.
4. **Documentation Layer (`docs/`):** Dokumentasi spesifikasi teknis dan kamus data yang selalu sinkron dengan kode.

---

## 2. Diagram Alur Data (*Data Flow Pipeline*)

```text
[Dataset Excel / CSV]
         │
         ▼
┌─────────────────────┐
│  1. src/ingestion   │ ──► Validasi kolom wajib & pembersihan tipe data
└────────┬────────────┘
         │ (DataFrame Bersih: 1.253 baris x 11 kolom)
         ▼
┌─────────────────────┐
│ 2. src/discretization│ ──► Membaca configs/binning_rules.yaml
└────────┬────────────┘     Mengubah angka kontinu menjadi itemset kategorikal
         │ (One-Hot Encoded Transaction Matrix)
         ▼
┌─────────────────────┐
│3. src/association_  │ ──► Menjalankan FP-Growth / Apriori (mlxtend)
│      engine         │     Menghitung Support, Confidence, & Lift
└────────┬────────────┘
         │ (DataFrame Association Rules)
         ▼
┌─────────────────────┐
│ 4. src/interpreter  │ ──► Menyusun kalimat bahasa awam & rekomendasi aksi
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│   5. app.py (UI)    │ ──► Menampilkan Ringkasan Awam, Tabel, Grafik, & Ekspor Excel
└─────────────────────┘
```

---

## 3. Spesifikasi Tiap Modul (`src/`)

### A. `src/ingestion.py`
* **Tanggung Jawab:** Membaca file Excel (`.xlsx`) atau CSV (`.csv`), memastikan keberadaan kolom yang dibutuhkan, serta menghapus baris kosong jika pengguna mengunggah dataset baru.
* **Input:** Path file atau objek *file upload* dari Streamlit.
* **Output:** `pandas.DataFrame` mentah yang telah tervalidasi.

### B. `src/discretization.py`
* **Tanggung Jawab:** Melakukan proses *binning* (pengelompokan nilai numerik menjadi kategori) berdasarkan aturan pada `configs/binning_rules.yaml`, lalu mengubahnya menjadi matriks transaksi biner (*One-Hot Encoding*).
* **Catatan Metodologi:** Kolom identitas unik seperti `ID_AP` dikecualikan dari pembentukan aturan agar tidak menghasilkan aturan yang tidak bermakna (karena setiap ID bersifat unik).
* **Input:** `pandas.DataFrame` bersih & konfigurasi YAML.
* **Output:** DataFrame data berkategori (untuk ditampilkan di UI) dan DataFrame biner `True/False` (untuk input algoritma).

### C. `src/association_engine.py`
* **Tanggung Jawab:** Mengekstrak *Frequent Itemsets* menggunakan `fpgrowth` atau `apriori` dari pustaka `mlxtend`, lalu membentuk aturan asosiasi berdasarkan metrik evaluasi.
* **Metrik Utama:**
  * **Support:** Seberapa sering kombinasi kondisi muncul di seluruh dataset ($\text{Support}(A \rightarrow B) = P(A \cup B)$).
  * **Confidence:** Seberapa besar kemungkinan $B$ terjadi jika $A$ terjadi ($\text{Confidence}(A \rightarrow B) = P(B|A)$).
  * **Lift Ratio:** Kekuatan hubungan aturan dibandingkan kejadian acak ($\text{Lift} > 1.0$ menandakan asosiasi positif yang valid).
* **Input:** Matriks transaksi biner, pilihan algoritma, `min_support`, `min_confidence`.
* **Output:** `pandas.DataFrame` berisi aturan asosiasi yang sudah diurutkan berdasarkan nilai `lift` dan `confidence` tertinggi.

### D. `src/interpreter.py`
* **Tanggung Jawab:** Mengubah format teknis seperti `frozenset({'Area=Indoor', 'Beban=Rendah'}) -> frozenset({'Lonjakan=Ekstrem'})` menjadi narasi informatif bagi orang awam.
* **Contoh Output Narasi:**
  > *"Jika perangkat berada di **Area Indoor** dengan **Beban Harian Rendah**, maka **82,4%** berpotensi mengalami **Lonjakan Trafik Ekstrem** (Kekuatan pola: 2,49x lipat dari normal). **Saran:** Pastikan kapasitas bandwidth puncak mencukupi untuk mengakomodasi kegiatan insidental."*

---

## 4. Rencana Deployment
* **Tahap Pengembangan & Demo Lokal:** Dijalankan langsung menggunakan perintah `streamlit run app.py` di lingkungan virtual Python (`venv`).
* **Tahap Hosting (Opsional):** Repositori dapat dihubungkan langsung ke **Streamlit Community Cloud** (gratis) dengan menyertakan file `requirements.txt` di direktori utama.