# 📋 Product Requirements Document (PRD)
**Nama Proyek:** WiFi Infrastructure Association Rule Miner  
**Versi:** 1.0 (Draft Perencanaan Kelompok)  
**Mata Kuliah:** Data Mining (Tugas UAS)  

---

## 1. Ringkasan Eksekutif
Aplikasi ini adalah sistem analisis data berbasis web yang menerapkan teknik **Association Rule Mining** pada dataset pemantauan Access Point (AP) WiFi (`Dataset_WiFi_Anonim.xlsx`). Sistem dirancang agar sederhana, mudah dioperasikan tanpa keahlian pemrograman, serta mampu menyajikan temuan pola jaringan dalam bahasa sehari-hari yang mudah dipahami oleh pengguna awam.

---

## 2. Rumusan Masalah & Tujuan Bisnis
Berdasarkan karakteristik dataset yang mencakup 1.253 perangkat AP dan 11 atribut operasional, sistem ini dibangun untuk menjawab pertanyaan-pertanyaan berikut:
1. **Identifikasi Pola Lonjakan Trafik (*Spike*):** Kombinasi karakteristik lokasi (`Area_Deployment`), jenis perangkat (`Generasi_WiFi`), dan beban rata-rata (`Avg_Clients`) seperti apa yang paling sering memicu lonjakan pengguna mendadak (`Spike_Ratio` tinggi)?
2. **Analisis Pengaruh Usia & Vendor Perangkat:** Apakah perangkat dengan usia pakai lama (`Umur_Perangkat_Tahun`) atau vendor tertentu memiliki asosiasi kuat terhadap rendahnya kapasitas layanan?
3. **Evaluasi Kepadatan Infrastruktur Gedung:** Bagaimana hubungan antara jumlah AP dalam satu gedung (`Jumlah_AP_Gedung`) dengan tingkat beban pengguna puncak (`Peak_User`)?

---

## 3. Target Pengguna (User Persona)
* **Pengguna Awam / Manajemen Kampus & Kantor:** Membutuhkan kesimpulan cepat dan saran tindakan nyata tanpa harus memahami rumus statistik seperti *Support*, *Confidence*, atau *Lift*.
* **Mahasiswa / Dosen Penguji (Demo UAS):** Membutuhkan transparansi tahapan *Knowledge Discovery in Databases (KDD)*—mulai dari data mentah, proses transformasi/diskritisasi, hingga pembentukan aturan asosiasi.

---

## 4. Kebutuhan Fungsional (Functional Requirements)

| ID | Fitur | Deskripsi Fungsional | Prioritas |
| :--- | :--- | :--- | :--- |
| **FR-01** | **Pemuatan Dataset Otomatis & Manual** | Aplikasi langsung memuat `Dataset_WiFi_Anonim.xlsx` (sheet `Data_Anonim_RapidMiner`) saat dibuka, serta menyediakan fitur unggah file `.xlsx` atau `.csv` baru. | Wajib (P0) |
| **FR-02** | **Diskritisasi Data Otomatis** | Sistem mengonversi kolom numerik menjadi label kategorikal yang jelas sebelum proses *mining* dijalankan. | Wajib (P0) |
| **FR-03** | **Pemilihan Algoritma & Parameter** | Pengguna dapat memilih algoritma (**FP-Growth** atau **Apriori**) serta mengatur batas *Minimum Support* dan *Minimum Confidence* melalui *slider*. | Wajib (P0) |
| **FR-04** | **Penerjemah Bahasa Awam** | Sistem secara otomatis mengonversi aturan `Antecedent -> Consequent` menjadi kalimat penjelasan yang mudah dibaca beserta saran tindakan. | Wajib (P0) |
| **FR-05** | **Visualisasi & Eksplorasi Aturan** | Menampilkan tabel aturan yang dapat diurutkan berdasarkan *Lift* atau *Confidence*, disertai grafik sebaran visual. | Penting (P1) |
| **FR-06** | **Ekspor Laporan Excel** | Pengguna dapat mengunduh hasil aturan asosiasi dan terjemahan bahasanya ke dalam file `.xlsx`. | Penting (P1) |

---

## 5. Kebutuhan Non-Fungsional (Non-Functional Requirements)
* **Kemudahan Penggunaan (*Usability*):** Antarmuka bersih menggunakan bahasa Indonesia yang komunikatif; tidak memerlukan konfigurasi rumit.
* **Kinerja (*Performance*):** Waktu pemrosesan untuk 1.253 baris data harus selesai di bawah 3 detik pada perangkat laptop standar.
* **Modularitas Kode:** Logika pemrosesan data dipisahkan sepenuhnya dari kode antarmuka pengguna (`src/` terpisah dari `app.py`).
* **Portabilitas (*Deployment*):** Dapat dijalankan secara lokal (`localhost`) maupun di-deploy ke layanan cloud (seperti Streamlit Community Cloud) tanpa mengubah struktur kode.

---

## 6. Batasan Ruang Lingkup (*Out of Scope*)
* Aplikasi tidak melakukan koneksi *real-time* langsung ke controller perangkat WiFi (menggunakan data historis statis berformat Excel/CSV).
* Tidak menggunakan teknik *Clustering* atau *Supervised Classification*, melainkan berfokus penuh pada **Association Rule Mining** sesuai ketentuan tugas UAS.