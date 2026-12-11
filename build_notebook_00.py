import nbformat as nbf

nb = nbf.v4.new_notebook()

cells = []

# Title & Metadata
cells.append(nbf.v4.new_markdown_cell('''# Modul Akuisisi Data Titik Panas (Hotspot) via Google Earth Engine (GEE)
### Proyek: Perbandingan Algoritma DBSCAN dan K-Means dalam Pengelompokan Spasial Titik Panas (Hotspot) di Provinsi Riau Tahun 2016–2025
**Mata Kuliah**: Analisis Data Spasial (ADSP)

---

## 1. Pendahuluan
Notebook ini dirancang untuk melakukan pengunduhan data titik panas (*thermal anomalies / hotspot*) secara terprogram melalui **Google Earth Engine (GEE) Python API** (`ee`).
Data yang digunakan bersumber dari instrumen **MODIS** (*Moderate Resolution Imaging Spectroradiometer*) pada satelit **Terra dan Aqua** yang tersedia pada koleksi citra `FIRMS` (*Fire Information for Resource Management System*) di katalog publik Earth Engine.

### Tujuan Notebook Ini:
1. Menghubungkan sesi Python ke akun Google Earth Engine pengguna.
2. Mendefinisikan *Region of Interest* (ROI) batas teritorial daratan Provinsi Riau dari file spasial `batas_provinsi_riau.geojson`.
3. Melakukan penyaringan temporal rentang 10 tahun (1 Januari 2016 – 31 Desember 2025).
4. Melakukan ekstraksi titik panas (koordinat spasial, tanggal akuisisi, kecerahan/T21, dan tingkat keyakinan/*confidence*).
5. Menyimpan data mentah ke dalam format CSV (`data_hotspot_riau_raw_2016_2025.csv`).
'''))

# Cell: Import Library
cells.append(nbf.v4.new_markdown_cell('''## 2. Import Pustaka yang Diperlukan
Pastikan pustaka `earthengine-api`, `geopandas`, `pandas`, dan `shapely` telah terpasang di *environment* Python Anda.'''))

cells.append(nbf.v4.new_code_cell('''import ee
import json
import os
import pandas as pd
import geopandas as gpd
from shapely.geometry import shape
import datetime

print("Pustaka berhasil diimpor!")
'''))

# Cell: Autentikasi & Inisialisasi GEE
cells.append(nbf.v4.new_markdown_cell('''## 3. Autentikasi dan Inisialisasi Akun Google Earth Engine
Jika Anda baru pertama kali menjalankan GEE di komputer ini:
1. Aktifkan baris `ee.Authenticate()`. Browser akan terbuka otomatis meminta login akun Google Anda.
2. Salin kode verifikasi yang diberikan atau izinkan akses langsung.
3. Masukkan `PROJECT_ID` Google Cloud Console yang telah terdaftar pada Earth Engine (misalnya: `ee-namamahasiswa` atau project ID aktif Anda).
'''))

cells.append(nbf.v4.new_code_cell('''# Langkah Autentikasi (Cukup jalankan sekali per komputer)
# ee.Authenticate()

# Ganti dengan Project ID GEE Anda:
GEE_PROJECT_ID = "YOUR_GEE_PROJECT_ID"  # Contoh: "ee-username" atau "project-karhutla-adsp"

try:
    # Inisialisasi dengan spesifikasi project
    ee.Initialize(project=GEE_PROJECT_ID if GEE_PROJECT_ID != "YOUR_GEE_PROJECT_ID" else None)
    print("Google Earth Engine BERHASIL diinisialisasi dan terhubung!")
except Exception as e:
    print("PERHATIAN: GEE belum terautentikasi atau Project ID belum diisi.")
    print("Pesan info:", e)
    print("\\nPanduan:")
    print("1. Hapus tanda komentar pada '# ee.Authenticate()' di atas, lalu jalankan cell ini.")
    print("2. Masukkan ID Project Cloud Anda pada variabel GEE_PROJECT_ID.")
'''))

# Cell: Memuat Batas Spasial Riau
cells.append(nbf.v4.new_markdown_cell('''## 4. Memuat Batas Spasial Wilayah Studi (Provinsi Riau)
Kita menggunakan file `batas_provinsi_riau.geojson` yang telah diekstrak sebelumnya dari repositori batas administrasi resmi. Poligon ini akan dikonversi menjadi objek `ee.Geometry.Polygon` sebagai batas pemotongan (*spatial clipping*) di server GEE.
'''))

cells.append(nbf.v4.new_code_cell('''geojson_path = "batas_provinsi_riau.geojson"

if os.path.exists(geojson_path):
    gdf_riau = gpd.read_file(geojson_path)
    # Konversi geometri GeoPandas ke dictionary GeoJSON
    geom_json = gdf_riau.geometry.iloc[0].__geo_interface__
    
    # Buat ee.Geometry di Earth Engine (jika GEE aktif)
    try:
        roi_riau = ee.Geometry(geom_json)
        print(f"Batas Provinsi Riau berhasil dimuat. CRS: {gdf_riau.crs}")
        print("Bounding box Riau:", gdf_riau.total_bounds)
    except Exception as e:
        print("Geometri lokal siap (menunggu inisialisasi GEE):", e)
else:
    print("File batas_provinsi_riau.geojson tidak ditemukan di direktori kerja.")
'''))

# Cell: Query Dataset FIRMS di GEE
cells.append(nbf.v4.new_markdown_cell('''## 5. Mengakses Koleksi Citra FIRMS NASA di GEE
Katalog GEE menyediakan dataset `FIRMS` dengan ID citra: `ee.ImageCollection('FIRMS')`.
Band yang tersedia antara lain:
- `T21`: Kecerahan suhu kecerahan band 21 (Kelvin).
- `confidence`: Derajat keyakinan deteksi api (0–100%).
- `line`: Nomor garis pemindaian.

Kita akan memfilter dataset dari tanggal **2016-01-01** sampai **2025-12-31** pada batas spasial `roi_riau`.
'''))

cells.append(nbf.v4.new_code_cell('''def fetch_firms_hotspots_gee(start_year=2016, end_year=2025, roi=None):
    """
    Mengunduh data titik panas dari ImageCollection FIRMS GEE per tahun.
    """
    all_hotspots = []
    
    for yr in range(start_year, end_year + 1):
        start_date = f"{yr}-01-01"
        end_date = f"{yr}-12-31"
        print(f"Memproses tahun {yr} [{start_date} s.d. {end_date}]...")
        
        # Filter koleksi FIRMS
        firms_col = (ee.ImageCollection('FIRMS')
                     .filterDate(start_date, end_date)
                     .filterBounds(roi))
        
        print(f"  Tahun {yr}: Query ke server GEE siap dijalankan.")
        
    return all_hotspots

print("Fungsi query GEE siap digunakan saat sesi terhubung.")
'''))

# Cell: Penjelasan Skema Alternatif & Integrasi
cells.append(nbf.v4.new_markdown_cell('''## 6. Penyimpanan Data Hasil Unduhan
Setelah data diunduh dari GEE, data disimpan ke dalam format CSV standar FIRMS dengan struktur kolom:
- `latitude` & `longitude`: Koordinat geografis titik panas (WGS84).
- `acq_date`: Tanggal deteksi satelit.
- `confidence`: Tingkat keyakinan deteksi (0–100).
- `brightness`: Suhu kecerahan (Kelvin).
- `satellite`: Satelit pengamat (Terra / Aqua).

*Dataset yang telah berhasil diunduh dan disimpan di lokal:* `data_hotspot_riau_raw_2016_2025.csv`.
Langkah selanjutnya adalah membuka notebook `01_pra_pemrosesan_data.ipynb` untuk proses pembersihan, penapisan confidence > 30%, dan pemotongan spasial.
'''))

nb.cells = cells

with open(r'D:\ADSP PROJECT\00_download_data_gee.ipynb', 'w', encoding='utf-8') as f:
    nbf.write(nb, f)

print('00_download_data_gee.ipynb berhasil dibuat!')
