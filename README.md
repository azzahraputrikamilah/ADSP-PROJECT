# Proyek PBL Analisis Data Spasial (ADSP)
## Perbandingan Algoritma DBSCAN dan K-Means dalam Pengelompokan Spasial Titik Panas (Hotspot) di Provinsi Riau (2016–2025)

Repositori ini memuat seluruh alur kerja (*end-to-end*) analisis geospasial titik panas (*fire hotspots*) satelit MODIS di Provinsi Riau periode 2016–2025, yang membandingkan performa algoritma berbasis partisi (**K-Means**) dengan algoritma berbasis kepadatan (**DBSCAN**) sesuai panduan pada *Template Project-Based Learning ADSP*.

---

## 🚀 Cara Menjalankan Environment (Sangat Mudah / Sekali Klik)

Pilih salah satu metode yang paling nyaman untuk Anda:

### Opsi 1: Menggunakan Script Otomatis Windows (Rekomendasi Utama)
1. **Instalasi Sekali Saja**: Klik dua kali berkas **`setup_env.bat`**. 
   * Skrip ini akan otomatis membuat virtual environment (`venv`), memperbarui pip, dan menginstal seluruh pustaka yang dibutuhkan dari `requirements.txt`.
2. **Menjalankan Jupyter Notebook**: Klik dua kali berkas **`run_jupyter.bat`**.
   * Jupyter Notebook akan langsung terbuka di browser Anda.
3. **Membuka Dashboard Interaktif**: Klik dua kali berkas **`open_dashboard.bat`** atau klik langsung berkas **`dashboard_karhutla_riau.html`**.

---

### Opsi 2: Menggunakan Anaconda / Miniconda
Jika Anda pengguna Conda, buka Anaconda Prompt di folder ini lalu ketik:
```bash
# 1. Buat environment dari file YAML
conda env create -f environment.yml

# 2. Aktifkan environment
conda activate adsp_karhutla

# 3. Jalankan Jupyter
jupyter notebook
```

---

### Opsi 3: Menggunakan Visual Studio Code (VS Code)
1. Buka folder `D:\ADSP PROJECT` di VS Code.
2. Buka berkas notebook, misalnya `01_pra_pemrosesan_data.ipynb`.
3. Pada pojok kanan atas notebook, klik **Select Kernel** -> pilih kernel Python dari `venv` atau interpreter Python global Anda.
4. Klik **Run All** untuk mengeksekusi seluruh sel.

---

## 📂 Struktur Berkas dan Direktori Proyek

```text
D:\ADSP PROJECT\
│
├── 📜 README.md                                    # Panduan lengkap proyek
├── ⚙️ requirements.txt                            # Daftar dependensi pustaka Python (pip)
├── ⚙️ environment.yml                             # Konfigurasi environment Conda
├── 🖱️ setup_env.bat                              # Script Windows otomatis pembuat venv
├── 🖱️ run_jupyter.bat                            # Script Windows sekali klik buka Jupyter
├── 🖱️ open_dashboard.bat                         # Script Windows sekali klik buka Dashboard
│
├── 🌐 dashboard_karhutla_riau.html                # DASHBOARD INTERAKTIF SPASIAL (Leaflet + Chart.js)
│
├── 📓 00_download_data_gee.ipynb                  # Modul unduh data satelit di Google Earth Engine
├── 📓 01_pra_pemrosesan_data.ipynb                # Pra-pemrosesan: filter confidence & spatial clipping
├── 📓 02_pengolahan_dan_evaluasi_clustering.ipynb # Pemodelan K-Means vs DBSCAN, tuning, evaluasi SC & DBI
│
├── 🗺️ peta_komparasi_kmeans_dbscan.png            # Peta komparasi kartografis resolusi tinggi (300 DPI)
├── 📈 grafik_k_distance_dbscan.png                # Grafik k-distance plot untuk tuning epsilon (eps)
├── 📈 grafik_tuning_kmeans_elbow_silhouette.png   # Grafik Elbow & Silhouette score K-Means
│
├── 📊 data_hotspot_riau_raw_2016_2025.csv         # Data mentah titik panas satelit 10 tahun (24.854 titik)
├── 📊 data_hotspot_riau_clean_2016_2025.csv       # Data bersih hasil pra-pemrosesan (23.206 titik)
├── 🗺️ data_hotspot_riau_clustered_2016_2025.geojson # Data geospasial berlabel klaster lengkap 10 tahun
├── 🗺️ batas_provinsi_riau.geojson                 # Geometri poligon batas Provinsi Riau
├── 🗺️ batas_kabupaten_riau.geojson                # Geometri poligon batas 12 Kabupaten/Kota Riau
└── 📑 rekapitulasi_evaluasi_multitahun.csv        # Tabel evaluasi metrik K-Means vs DBSCAN 2016–2025
```

---

## 🔬 Alur Kerja Proyek (*Workflow Pipeline*)

1. **Tahap 1: Ekstraksi Batas Administrasi**:
   Mengekstrak poligon batas daratan Provinsi Riau dan 12 Kabupaten/Kota dari repositori resmi Badan Informasi Geospasial (BIG).
2. **Tahap 2: Akuisisi Data Titik Panas (*Hotspot*)**:
   Data anomali termal instrumen MODIS (Terra & Aqua) diperoleh melalui katalog `FIRMS` NASA / GEE Python API (`00_download_data_gee.ipynb`).
3. **Tahap 3: Pra-pemrosesan Geospasial**:
   - Penapisan `confidence > 30%` (nominal hingga tinggi) untuk membuang *false positives*.
   - Operasi spasial `within` untuk memotong titik di luar daratan Riau (Selat Malaka & provinsi tetangga).
   - Penautan atribut wilayah (*spatial join*) ke 12 Kabupaten/Kota (`01_pra_pemrosesan_data.ipynb`).
4. **Tahap 4: Pemodelan & Tuning Parameter Spasial**:
   - **K-Means**: Metode *Elbow* (Inertia/WCSS) dan *Silhouette Score* ($k \in [2, 15]$).
   - **DBSCAN**: Metode *$k$-distance graph* untuk titik patahan (*knee*) $\varepsilon$, serta $MinPts$ adaptif berbasis volume data tahunan (`02_pengolahan_dan_evaluasi_clustering.ipynb`).
5. **Tahap 5: Evaluasi Kuantitatif Formal**:
   Mengukur kualitas klaster berdasarkan *Silhouette Coefficient* ($SC$) dan *Davies-Bouldin Index* ($DBI$) menggunakan rumus formal (SSW, SSB, $R_{ij}$).
6. **Tahap 6: Visualisasi Kartografi & Dashboard Interaktif**:
   Menyajikan hasil pada peta resolusi cetak 300 DPI dan *Dashboard* interaktif (`dashboard_karhutla_riau.html`) yang menyajikan visualisasi sebaran spasial, filter dinamis, dan interpretasi kebijakan mitigasi bencana.
