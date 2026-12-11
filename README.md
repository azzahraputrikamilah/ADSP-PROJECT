# Proyek PBL Analisis Data Spasial (ADSP) — Kelompok 1 (RA)
## Perbandingan Algoritma DBSCAN dan K-Means dalam Pengelompokan Spasial Titik Panas (Hotspot) di Provinsi Riau (2016–2025)

Repositori ini memuat seluruh alur kerja (*end-to-end*), dataset, hasil visualisasi, laporan akhir, dan poster ilmiah untuk proyek *Project-Based Learning* (PBL) Matakuliah **Analisis Data Spasial (ADSP)**, **Program Studi Sains Data**, **Institut Teknologi Sumatera (ITERA)** tahun 2026.

---

## 👥 Anggota Kelompok 1 (RA)

| No. | Nama Anggota | NIM | Peran & Kontribusi |
| :---: | :--- | :---: | :--- |
| 1 | **Azzahra Putri Kamilah** | 123450013 | Koordinator proyek; merumuskan masalah, mengakuisisi data GEE FIRMS, mengimplementasikan seluruh algoritma, serta menyusun Bab I dan konsep dasar Bab II. |
| 2 | **Tanty Widiyastuti** | 123450094 | Merancang konsep visual dan tata letak poster ilmiah, menyusun panel pendahuluan, metode, serta peta, dan menjaga keselarasan grafis antarpanel poster. |
| 3 | **Khoirul Muttoharoh** | 123450021 | Mengelola repositori GitHub proyek, menyusun tinjauan pustaka Bab II beserta Daftar Pustaka APA 7, serta merapikan lampiran dan format laporan. |
| 4 | **Allya Nurul Islami Pasha** | 122450033 | Menyusun konten panel hasil, simpulan, dan kode QR poster ilmiah, mengurasi grafik evaluasi, serta menyiapkan format cetak *banner* beresolusi 300 DPI. |
| 5 | **Aliya Ammara Ananta** | 123450075 | Menulis Bab III (data, pra-pemrosesan, rumus, dan skema evaluasi) serta Bab IV meliputi hasil eksplorasi, perbandingan klaster, pembahasan, dan keterbatasan studi. |

---

## 📄 Dokumen & Luaran Utama

- **Laporan Akhir (PDF):** [`Laporan_PBL_ADSP_Kelompok_1_RA.pdf`](./Laporan_PBL_ADSP_Kelompok_1_RA.pdf) *(versi suntingan Word: [`Laporan_PBL_ADSP_Kelompok_1_RA.docx`](./Laporan_PBL_ADSP_Kelompok_1_RA.docx))*
- **Poster Ilmiah (*Standing Banner* 60 × 160 cm):** [`Infografis Perbandingan DBSCAN vs K-Means.pdf`](./Infografis%20Perbandingan%20DBSCAN%20vs%20K-Means.pdf)
- **Dashboard Spasial Interaktif:** [`dashboard_karhutla_riau.html`](./dashboard_karhutla_riau.html)
- **Ringkasan Daftar Pustaka APA 7:** [`REFERENSI_APA7.md`](./REFERENSI_APA7.md)

---

## 📊 Ringkasan Temuan Utama

- **Pra-pemrosesan Data:** Dari `24.854` titik panas MODIS (Terra & Aqua) NASA FIRMS via Google Earth Engine (2016–2025), penyaringan `confidence > 30%` dan pemotongan spasial (`within`) batas Provinsi Riau menghasilkan **`23.206` titik valid** (`93,37%`).
- **Sebaran Wilayah:** Lima wilayah pesisir timur—**Bengkalis (`26,08%`), Pelalawan (`19,81%`), Rokan Hilir (`17,97%`), Siak (`13,18%`), dan Kota Dumai (`8,02%`)**—menampung **`85,05%`** (`19.736` titik) kejadian titik panas.
- **Evaluasi Tahun Representatif 2019 (`n = 8.215`):**
  - **K-Means (`k = 2`):** `SC = 0,4884`, `DBI = 0,7662`, tanpa pemisahan *noise* (`0` titik).
  - **DBSCAN (`ε = 0,08°`, `MinPts = 13`):** `SC = 0,2621`, `DBI = 0,4799`, membentuk `7` klaster dan mengisolasi **`750` titik *noise* (`9,13%`)**.
- **Evaluasi Multi-Tahun (2016–2025):** Rata-rata `DBI` DBSCAN (`0,656`) lebih unggul daripada K-Means (`0,924`), sementara rata-rata `SC` K-Means (`0,357`) lebih tinggi dibandingkan DBSCAN (`−0,008`). DBSCAN lebih representatif memetakan zona padat non-sferis pada ekosistem gambut serta memisahkan titik sporadis.

---

## 🚀 Cara Menjalankan Proyek Secara Lokal

### 1. Clone Repositori
```bash
git clone https://github.com/azzahraputrikamilah/ADSP-PROJECT.git
cd ADSP-PROJECT
```

### 2. Menyiapkan Environment & Menjalankan Analisis
- **Opsi 1 — Skrip Otomatis Windows:**
  1. Klik dua kali `setup_env.bat` untuk membuat `venv` dan menginstal dependensi dari `requirements.txt`.
  2. Klik dua kali `run_jupyter.bat` untuk membuka Jupyter Notebook.
  3. Klik dua kali `open_dashboard.bat` atau buka `dashboard_karhutla_riau.html` di peramban.
- **Opsi 2 — Anaconda / Miniconda:**
  ```bash
  conda env create -f environment.yml
  conda activate adsp_karhutla
  jupyter notebook
  ```
- **Opsi 3 — VS Code:** Buka folder `ADSP-PROJECT` di VS Code, pilih kernel Python dari environment Anda pada `01_pra_pemrosesan_data.ipynb` atau `02_pengolahan_dan_evaluasi_clustering.ipynb`, lalu jalankan **Run All**.

---

## 📂 Struktur Berkas Repositori

```text
ADSP-PROJECT/
├── README.md                                       # Panduan repositori & ringkasan proyek
├── REFERENSI_APA7.md                               # Daftar 17 rujukan APA 7 & matriks Tabel 2.1
├── Laporan_PBL_ADSP_Kelompok_1_RA.pdf              # Laporan akhir PBL ADSP (format PDF final)
├── Laporan_PBL_ADSP_Kelompok_1_RA.docx             # Laporan akhir PBL ADSP (format Microsoft Word)
├── Infografis Perbandingan DBSCAN vs K-Means.pdf   # Poster ilmiah (standing banner)
├── dashboard_karhutla_riau.html                    # Dashboard interaktif spasial (Leaflet + Chart.js)
│
├── requirements.txt                                # Daftar pustaka Python (pip)
├── environment.yml                                 # Konfigurasi environment Conda
├── setup_env.bat                                   # Skrip otomatis pembuat virtual environment
├── run_jupyter.bat                                 # Skrip membuka Jupyter Notebook
├── open_dashboard.bat                              # Skrip membuka dashboard interaktif
│
├── 00_download_data_gee.ipynb                      # Akuisisi data MODIS FIRMS via GEE Python API
├── 01_pra_pemrosesan_data.ipynb                    # Pra-pemrosesan: confidence > 30%, clipping, spatial join
├── 02_pengolahan_dan_evaluasi_clustering.ipynb     # Tuning parameter, pemodelan K-Means vs DBSCAN, SC & DBI
├── download_gee_firms.py                           # Skrip bantuan akuisisi data GEE
├── run_modeling.py                                 # Skrip eksekusi pemodelan
├── build_dashboard.py                              # Pembangkit dashboard_karhutla_riau.html
├── build_notebook_00.py / 01.py / 02.py            # Skrip generator notebook
│
├── diagram_alir_penelitian.png / .drawio           # Diagram alir penelitian
├── Peta Riau.png                                   # Peta wilayah studi Provinsi Riau
├── peta_sebaran_hotspot_riau.png                   # Peta distribusi titik panas (2016–2025)
├── peta_komparasi_kmeans_dbscan.png                # Peta perbandingan klaster K-Means vs DBSCAN
├── grafik_tren_tahunan_hotspot.png                 # Grafik tren tahunan titik panas
├── grafik_sebaran_kabupaten_hotspot.png            # Grafik distribusi per kabupaten/kota
├── grafik_tuning_kmeans_elbow_silhouette.png       # Grafik Elbow & Silhouette K-Means (2019)
├── grafik_k_distance_dbscan.png                    # Kurva k-distance DBSCAN (2019)
│
├── data_hotspot_riau_raw_2016_2025.csv             # Data mentah titik panas (24.854 titik)
├── data_hotspot_riau_clean_2016_2025.csv           # Data bersih hasil pra-pemrosesan (23.206 titik)
├── data_hotspot_riau_clean.geojson                 # GeoJSON titik panas bersih
├── data_hotspot_riau_clustered_2016_2025.geojson   # GeoJSON berlabel klaster (2016–2025)
├── hasil_clustering_riau_2019.geojson              # GeoJSON hasil klaster tahun 2019
├── rekapitulasi_evaluasi_multitahun.csv            # Rekapitulasi evaluasi SC & DBI (2016–2025)
├── batas_provinsi_riau.geojson                     # Poligon batas daratan Provinsi Riau
└── batas_kabupaten_riau.geojson                    # Poligon batas 12 kabupaten/kota Provinsi Riau
```

---

## 🔬 Alur Kerja Proyek (*Workflow Pipeline*)

1. **Ekstraksi Batas Administrasi:** Poligon daratan Provinsi Riau dan 12 kabupaten/kota (`batas_provinsi_riau.geojson`, `batas_kabupaten_riau.geojson`).
2. **Akuisisi Data Titik Panas:** Kueri koleksi `FIRMS` MODIS (Terra & Aqua) periode 2016–2025 via Google Earth Engine (`00_download_data_gee.ipynb`).
3. **Pra-pemrosesan Geospasial:** Penapisan `confidence > 30%`, pemotongan spasial `within` daratan Riau, dan *spatial join* kabupaten/kota (`01_pra_pemrosesan_data.ipynb`).
4. **Pemodelan & Penyetelan Parameter:** K-Means (*Elbow* + *Silhouette*) dan DBSCAN (*k-distance* + *grid search* untuk tahun 2019 serta aturan adaptif multi-tahun) (`02_pengolahan_dan_evaluasi_clustering.ipynb`).
5. **Evaluasi Kuantitatif & Visualisasi:** Perbandingan *Silhouette Coefficient* (`SC`) dan *Davies-Bouldin Index* (`DBI`), peta komparasi 300 DPI, dashboard HTML, laporan akhir, dan poster ilmiah.
