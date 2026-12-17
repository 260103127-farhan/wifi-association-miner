# 📖 Kamus Data (Data Dictionary)

Dokumen ini mendefinisikan struktur dataset `Dataset_WiFi_Anonim.xlsx` (sheet: `Data_Anonim_RapidMiner`) yang terdiri dari **1.253 baris** dan **11 kolom**, beserta aturan transformasi (*diskritisasi*) yang diterapkan untuk teknik **Association Rule Mining**.

## 1. Struktur Kolom Dataset Asli

| No | Nama Kolom | Tipe Data | Contoh Nilai | Deskripsi Atribut | Peran dalam Association Mining | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| 1 | `ID_AP` | String | `AP_0001` | Kode identitas unik setiap perangkat Access Point (telah dianonimkan). | **Diabaikan** (Identifier unik) | 
| 2 | `Nama_Perangkat` | String | `AP-Ruang-1` | Label nama perangkat atau penamaan ruangan tempat AP terpasang. | **Diabaikan** (Terlalu spesifik/unik) | 
| 3 | `Lokasi_Gedung` | String | `Gedung A` | Nama atau kode gedung tempat perangkat berada. | **Item Kategorikal** (Opsional/Filter) | 
| 4 | `Area_Deployment` | String | `Indoor`, `Outdoor` | Jenis lingkungan penempatan perangkat (dalam ruangan atau luar ruangan). | **Item Kategorikal** | 
| 5 | `Vendor` | String | `Ruijie`, `Cisco`, `Aruba` | Merek atau pabrikan perangkat keras Access Point. | **Item Kategorikal** | 
| 6 | `Generasi_WiFi` | String | `WiFi 5`, `WiFi 6`, `WiFi 4` | Standar teknologi nirkabel yang didukung perangkat. | **Item Kategorikal** | 
| 7 | `Umur_Perangkat_Tahun` | Integer | `0` – `10` | Lama waktu operasional perangkat sejak tahun pengadaan (dalam tahun). | **Didiskritisasi** | 
| 8 | `Jumlah_AP_Gedung` | Integer | `1` – `61` | Total perangkat AP yang terpasang pada gedung yang sama. | **Didiskritisasi** | 
| 9 | `Avg_Clients` | Float | `0.0` – `66.15` | Rata-rata jumlah pengguna (*client*) yang terhubung setiap harinya. | **Didiskritisasi** | 
| 10 | `Peak_User` | Integer | `0` – `292` | Jumlah pengguna tertinggi yang pernah tercatat dalam satu waktu. | **Didiskritisasi** | 
| 11 | `Spike_Ratio` | Float | `0.0` – `600.0` | Rasio lonjakan pengguna puncak dibandingkan rata-rata harian (`Peak_User / Avg_Clients`). | **Didiskritisasi** | 

## 2. Rancangan Transformasi Diskritisasi (Numeric $\rightarrow$ Itemset)

Karena algoritma **FP-Growth** dan **Apriori** bekerja pada data kategorikal (itemset), kolom numerik pada dataset akan dikelompokkan menjadi kategori yang bermakna secara operasional sebagai berikut:

### A. `Umur_Perangkat_Tahun` $\rightarrow$ Kategori Usia Perangkat

* `Usia=Baru` : $\le 2\text{ tahun}$ (Perangkat relatif baru, performa optimal)

* `Usia=Menengah` : $3\text{ -- }5\text{ tahun}$ (Perangkat masa pakai standar)

* `Usia=Lama` : $> 5\text{ tahun}$ (Perangkat berumur tua, kandidat peremajaan)

### B. `Jumlah_AP_Gedung` $\rightarrow$ Kategori Kepadatan Gedung

* `Kepadatan_Gedung=Rendah` : $\le 10\text{ AP}$ (Gedung kecil atau area cakupan terbatas)

* `Kepadatan_Gedung=Sedang` : $11\text{ -- }25\text{ AP}$ (Gedung dengan jumlah AP menengah)

* `Kepadatan_Gedung=Tinggi` : $> 25\text{ AP}$ (Gedung besar dengan infrastruktur padat)

### C. `Avg_Clients` $\rightarrow$ Kategori Beban Harian

* `Beban_Harian=Sepi` : $\le 3\text{ pengguna}$ (Trafik harian rendah)

* `Beban_Harian=Normal` : $> 3\text{ -- }12\text{ pengguna}$ (Trafik harian wajar)

* `Beban_Harian=Padat` : $> 12\text{ pengguna}$ (Trafik harian tinggi secara konsisten)

### D. `Peak_User` $\rightarrow$ Kategori Beban Puncak

* `Beban_Puncak=Rendah` : $\le 20\text{ pengguna}$

* `Beban_Puncak=Sedang` : $21\text{ -- }60\text{ pengguna}$

* `Beban_Puncak=Tinggi` : $> 60\text{ pengguna}$ (Area berkumpulnya banyak pengguna sekaligus)

### E. `Spike_Ratio` $\rightarrow$ Kategori Stabilitas Trafik

* `Lonjakan_Trafik=Stabil` : $\le 5.0$ (Perbedaan beban puncak dan harian masih proporsional)

* `Lonjakan_Trafik=Fluktuatif` : $> 5.0\text{ -- }15.0$ (Terjadi peningkatan pengguna pada jam tertentu)

* `Lonjakan_Trafik=Ekstrem` : $> 15.0$ (Terjadi lonjakan pengguna mendadak yang sangat tajam)

## 3. Contoh Transformasi Baris Data (Ilustrasi untuk Laporan UAS)

**Data Mentah (Baris 1):**

* `Area_Deployment`: `Indoor` | `Vendor`: `Ruijie` | `Generasi_WiFi`: `WiFi 5` | `Umur`: `3` | `Avg_Clients`: `11.37` | `Peak_User`: `123` | `Spike_Ratio`: `10.82`

**Hasil Transformasi Itemset (Siap Mining):**

```
{
  "Area=Indoor",
  "Vendor=Ruijie",
  "WiFi=WiFi 5",
  "Usia=Menengah",
  "Beban_Harian=Normal",
  "Beban_Puncak=Tinggi",
  "Lonjakan_Trafik=Fluktuatif"
}

```