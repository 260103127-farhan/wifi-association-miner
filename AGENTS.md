# Project Rules: WiFi Association Rule Miner

## 1. Acuan Wajib & Arsitektur
- Selalu baca `docs/product_requirements_document_prd.md`, `docs/arsitektur_sistem.md`, dan `docs/kamus_data_data_dictionary.md` sebelum membuat perubahan besar.
- **Modular / Dilarang Spaghetti Code:** Jangan menumpuk logika pengolahan data di `app.py`.
  - `app.py` HANYA untuk antarmuka Streamlit, interaksi user, dan memanggil fungsi dari `src/`.
  - `src/ingestion.py`: Pembacaan file Excel/CSV dan validasi skema.
  - `src/discretization.py`: Transformasi numerik ke itemset kategorikal berdasarkan `configs/binning_rules.yaml`.
  - `src/association_engine.py`: Eksekusi FP-Growth / Apriori (`mlxtend`).
  - `src/interpreter.py`: Terjemahan aturan `IF -> THEN` ke bahasa awam dan rekomendasi tindakan.

## 2. Ketentuan Data & Format (Strict)
- Aplikasi HANYA mendukung **1 format standar** (11 kolom wajib) pada sheet `Data_WiFi_Bersih` (atau sheet pertama jika fallback).
- Jangan tambahkan fitur ETL auto-detect laporan mentah multi-sheet kecuali diminta secara eksplisit.
- Gunakan nama kolom berikut secara konsisten:
  `AP_ID`, `Nama_Unit`, `Nama_Gedung`, `Area_Deployment`, `Vendor`, `Generasi_WiFi`, `Umur_Perangkat_Tahun`, `Jumlah_AP_Gedung`, `Avg_Clients`, `Peak_User`, `Spike_Ratio`.
- Sediakan dan pertahankan tombol **Download Template Excel** di sidebar saat opsi upload dipilih.

## 3. Metode & Output
- Teknik: **Association Rule Mining** (`FP-Growth` sebagai default, `Apriori` sebagai pembanding).
- Semua aturan asosiasi yang ditampilkan ke user wajib dilengkapi penjelasan bahasa Indonesia yang ramah orang awam dan rekomendasi tindakan.
- Jaga aturan batas diskritisasi di `configs/binning_rules.yaml` (jangan hardcode di dalam fungsi Python).

## 4. Dokumentasi & Gaya Kode
- Tambahkan docstring singkat (Bahasa Indonesia) di setiap fungsi baru.
- Jangan membuat fungsi terlalu panjang; pecah jika melebihi ~40 baris.
- Setiap selesai menambah/mengubah fitur penting, perbarui `readme_md.md` atau dokumentasi terkait di `docs/`.
- Pastikan seluruh library baru ditambahkan ke `requirements.txt`.