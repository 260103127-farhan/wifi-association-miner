# 📡 WiFi Infrastructure Association Rule Miner

Aplikasi berbasis web sederhana untuk menganalisis pola hubungan tersembunyi (*Association Rule Mining*) pada data operasional dan infrastruktur perangkat Access Point (AP) WiFi menggunakan algoritma **FP-Growth** dan **Apriori**.

Proyek ini disusun untuk memenuhi tugas **Ujian Akhir Semester (UAS) Data Mining** dengan fokus pada kemudahan penggunaan (*user-friendly*) dan penyajian hasil analisis dalam bahasa yang mudah dipahami oleh pengguna awam maupun tim manajemen IT.

---

## 🎯 Latar Belakang & Tujuan
Dalam pengelolaan jaringan berskala besar (1.253 Access Point), data pemantauan teknis sering kali sulit dibaca secara langsung oleh pengambil keputusan non-teknis. Aplikasi ini mengolah data metrik penggunaan dan spesifikasi perangkat untuk menemukan aturan asosiasi (pola *JIKA $\rightarrow$ MAKA*), misalnya:
* *Apakah perangkat generasi lama di area tertentu cenderung mengalami lonjakan trafik ekstrem?*
* *Bagaimana hubungan antara kepadatan AP dalam satu gedung terhadap rata-rata beban pengguna harian?*

---

## ✨ Fitur Utama
1. **Otomatisasi Preprocessing (Diskritisasi):** Mengonversi data numerik kontinu (seperti rata-rata klien dan rasio lonjakan) menjadi kategori yang intuitif (*Rendah*, *Sedang*, *Tinggi/Ekstrem*).
2. **Dual-Algorithm Support:** Mendukung algoritma **FP-Growth** (utama, cepat) dan **Apriori** (pembanding) dengan pengaturan ambang batas *Minimum Support* dan *Minimum Confidence* secara interaktif.
3. **Human-Readable Translator:** Menerjemahkan output matematis aturan asosiasi menjadi kalimat narasi dan rekomendasi tindakan operasional bagi orang awam.
4. **Fleksibilitas Dataset:** Memuat dataset bawaan (`Dataset_WiFi_Anonim.xlsx`) secara otomatis sekaligus mendukung unggah file Excel/CSV baru.
5. **Ekspor Laporan:** Mengunduh tabel aturan asosiasi beserta interpretasinya ke dalam format Excel (`.xlsx`).

---

## 📂 Struktur Direktori Proyek

```text
wifi-association-miner/
├── README.md                  # Panduan utama proyek (file ini)
├── requirements.txt           # Daftar dependensi library Python
├── app.py                     # Antarmuka web utama (Streamlit)
├── configs/
│   └── binning_rules.yaml     # Konfigurasi batas diskritisasi & kamus interpretasi
├── data/
│   └── Dataset_WiFi_Anonim.xlsx # Dataset utama proyek
├── docs/
│   ├── PRD.md                 # Product Requirements Document (Spesifikasi & Masalah)
│   ├── ARCHITECTURE.md        # Arsitektur sistem & alur pemrosesan data
│   └── DATA_DICTIONARY.md     # Kamus data atribut asli & hasil transformasi
└── src/
    ├── ingestion.py           # Modul pembacaan dan validasi dataset
    ├── discretization.py      # Modul transformasi angka ke itemset transaksi
    ├── association_engine.py  # Modul kalkulasi Frequent Itemsets & Association Rules
    └── interpreter.py         # Modul penerjemah aturan ke bahasa awam
```

---

## 🚀 Cara Instalasi & Menjalankan (Lokal)

### 1. Prasyarat
Pastikan **Python 3.9+** sudah terpasang di komputer Anda.

### 2. Clone / Ekstrak Proyek & Instal Dependensi
Buka terminal pada direktori utama proyek, lalu jalankan:
```bash
pip install -r requirements.txt
```

### 3. Jalankan Aplikasi
```bash
streamlit run app.py
```
Aplikasi akan otomatis terbuka di browser pada alamat `http://localhost:8501`.

---

## 👥 Pembagian Tugas Tim (Saran Kolaborasi)
* **Anggota 1 (Data & Preprocessing):** Meninjau aturan diskritisasi di `configs/binning_rules.yaml` dan memvalidasi modul `src/ingestion.py` serta `src/discretization.py`.
* **Anggota 2 (Modeling & Algoritma):** Menguji parameter *Support*, *Confidence*, dan *Lift* pada modul `src/association_engine.py` serta menyiapkan hasil analisis untuk laporan UAS.
* **Anggota 3 (UI & Interpretasi Awam):** Menyusun kalimat rekomendasi pada `src/interpreter.py` dan merapikan tampilan dashboard di `app.py`.