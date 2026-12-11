import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []

# Header
cells.append(nbf.v4.new_markdown_cell('''# Tahap 1: Pra-Pemrosesan Data Spasial Titik Panas (Hotspot)
### Proyek: Perbandingan Algoritma DBSCAN dan K-Means dalam Pengelompokan Spasial Titik Panas di Provinsi Riau (2016–2025)
**Mata Kuliah**: Analisis Data Spasial (ADSP)

---

## Ringkasan Alur Pra-Pemrosesan
Pra-pemrosesan data geospasial titik panas ini dirancang dengan mengadopsi standar ilmiah dari penelitian terdahulu (*Fauziah, Irawati, & Hasibuan, 2026* serta *Usman et al., 2015*), yang mencakup tahapan:
1. **Pemuatan Data Mentah**: Mengimpor dataset titik panas satelit MODIS (*Terra & Aqua*) periode 2016–2025.
2. **Penapisan Derajat Keyakinan (*Confidence Filtering*)**: Memfilter deteksi dengan ambang batas `confidence > 30%` (kategori nominal hingga tinggi) untuk meminimalkan *false positive* akibat pantulan panas non-kebakaran.
3. **Penyelarasan Geometris & Pemotongan Spasial (*Spatial Clipping*)**: Memastikan hanya titik panas yang benar-benar berada di dalam wilayah administratif daratan Provinsi Riau menggunakan operasi spasial `within`.
4. **Pemberian Atribut Wilayah (*Spatial Join*)**: Mengidentifikasi kabupaten/kota asal tiap titik panas untuk profil klaster pada Bab 4.
5. **Ekstraksi Temporal & Eksplorasi Data (EDA)**: Menganalisis variasi volume tahunan (fenomena El Niño vs La Niña) dan sebaran bulanan.
6. **Ekspor Data Bersih**: Menyimpan data siap olah untuk pemodelan K-Means dan DBSCAN.
'''))

# Cell 1: Import Libraries
cells.append(nbf.v4.new_markdown_cell('''## 1. Import Pustaka
Pustaka utama yang digunakan adalah `pandas` untuk manipulasi tabular, `geopandas` & `shapely` untuk operasi geospasial, serta `matplotlib` & `seaborn` untuk visualisasi statistik eksploratif.'''))

cells.append(nbf.v4.new_code_cell('''import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# Set visual style
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.size'] = 11

print("Pustaka berhasil dimuat dengan sukses.")
'''))

# Cell 2: Memuat Data Mentah
cells.append(nbf.v4.new_markdown_cell('''## 2. Pemuatan Dataset Mentah Titik Panas
Dataset mentah `data_hotspot_riau_raw_2016_2025.csv` memuat data deteksi instrumen MODIS dari satelit Terra dan Aqua yang mencakup koordinat geografis, tanggal, tingkat keyakinan, dan daya radiatif kebakaran (*FRP*).'''))

cells.append(nbf.v4.new_code_cell('''raw_data_path = "data_hotspot_riau_raw_2016_2025.csv"
df_raw = pd.read_csv(raw_data_path)

print(f"Total baris data mentah: {len(df_raw):,} titik")
print("\\nStruktur Kolom dan Tipe Data:")
print(df_raw.info())
display(df_raw.head())
'''))

# Cell 3: Penapisan Kualitas (Confidence Filtering)
cells.append(nbf.v4.new_markdown_cell('''## 3. Penapisan Kualitas Deteksi (*Confidence Filtering*)
### Dasar Keputusan Ilmiah:
Instrumen MODIS memberikan nilai *confidence* antara 0% hingga 100%, yang terbagi menjadi:
- **Low Confidence (< 30%)**: Berpotensi merupakan pantulan atap seng, permukaan tanah kering terpapar matahari, atau awan tipis.
- **Nominal Confidence (30% – 80%)**: Deteksi anomali termal yang andal.
- **High Confidence (> 80%)**: Api aktif intensitas tinggi.

Mengikuti metodologi *Fauziah et al. (2026)* dan *Giglio et al. (2003)*, kita menyaring data dengan ambang batas `confidence > 30%` untuk mengeliminasi deteksi palsu (*false positives*).'''))

cells.append(nbf.v4.new_code_cell('''# Distribusi confidence sebelum filter
print("Distribusi Confidence Data Mentah:")
print(df_raw['confidence'].describe())

# Terapkan filter confidence > 30%
df_filtered_conf = df_raw[df_raw['confidence'] > 30].copy()
removed_count = len(df_raw) - len(df_filtered_conf)
pct_removed = (removed_count / len(df_raw)) * 100

print(f"\\nJumlah titik setelah filter confidence > 30%: {len(df_filtered_conf):,} titik")
print(f"Titik tereliminasi karena confidence rendah (<= 30%): {removed_count:,} titik ({pct_removed:.2f}%)")
'''))

# Cell 4: Konversi ke GeoDataFrame Spasial
cells.append(nbf.v4.new_markdown_cell('''## 4. Konversi Data Tabular ke Objek Geospasial (GeoDataFrame)
Koordinat bujur (*longitude*) dan lintang (*latitude*) dikonversi menjadi objek geometri titik (`Point`) dengan Sistem Referensi Koordinat Geografis **WGS 84 (EPSG:4326)**.'''))

cells.append(nbf.v4.new_code_cell('''# Buat geometri Point
geometry = [Point(xy) for xy in zip(df_filtered_conf['longitude'], df_filtered_conf['latitude'])]
gdf_hotspots = gpd.GeoDataFrame(df_filtered_conf, geometry=geometry, crs="EPSG:4326")

print("GeoDataFrame titik panas berhasil dibentuk:")
print(f"CRS: {gdf_hotspots.crs}")
print(f"Total entri spasial: {len(gdf_hotspots):,}")
'''))

# Cell 5: Pemotongan Spasial dengan Batas Provinsi Riau
cells.append(nbf.v4.new_markdown_cell('''## 5. Pemotongan Spasial (*Spatial Clipping*) dengan Batas Provinsi Riau
### Mengapa langkah ini wajib?
Data satelit yang diunduh mencakup area *bounding box* persegi yang sering kali memuat titik panas di laut (misalnya kapal atau anjungan lepas pantai Selat Malaka) serta wilayah provinsi tetangga (Sumatera Utara, Sumatera Barat, Jambi).
Operasi spasial topologis `within` memastikan hanya titik yang secara fisik jatuh di dalam batas daratan Provinsi Riau yang dipertahankan.'''))

cells.append(nbf.v4.new_code_cell('''# Load batas Provinsi Riau
riau_prov = gpd.read_file("batas_provinsi_riau.geojson")

# Operasi spatial join / filtering within
hotspots_in_riau = gpd.sjoin(gdf_hotspots, riau_prov, predicate="within", how="inner")

out_of_bounds = len(gdf_hotspots) - len(hotspots_in_riau)
print(f"Titik panas valid di dalam daratan Riau: {len(hotspots_in_riau):,} titik")
print(f"Titik di luar batas daratan yang dieliminasi: {out_of_bounds:,} titik")
'''))

# Cell 6: Spatial Join dengan 12 Kabupaten/Kota
cells.append(nbf.v4.new_markdown_cell('''## 6. Identifikasi Wilayah Kabupaten/Kota (*Spatial Join*)
Setiap titik panas diberi atribut nama Kabupaten/Kota melalui *spatial join* dengan layer `batas_kabupaten_riau.geojson`.
Data ini sangat penting untuk menyusun **profil klaster pada Bab 4 Laporan** dan **bagian Hasil Utama pada Poster**.'''))

cells.append(nbf.v4.new_code_cell('''# Load batas 12 Kabupaten/Kota di Riau
riau_kab = gpd.read_file("batas_kabupaten_riau.geojson")

# Hapus kolom hasil join provinsi sebelumnya agar tidak duplikat
cols_to_keep = ['latitude', 'longitude', 'acq_date', 'confidence', 'brightness', 'frp', 'satellite', 'daynight', 'geometry']
hotspots_clean = hotspots_in_riau[cols_to_keep].copy()

# Spatial join dengan poligon kabupaten
hotspots_by_kab = gpd.sjoin(hotspots_clean, riau_kab[['KAB_KOTA', 'KODE_KK', 'geometry']], predicate="within", how="left")

# Buat kolom temporal tambahan: year, month, day
hotspots_by_kab['acq_date'] = pd.to_datetime(hotspots_by_kab['acq_date'])
hotspots_by_kab['year'] = hotspots_by_kab['acq_date'].dt.year
hotspots_by_kab['month'] = hotspots_by_kab['acq_date'].dt.month
hotspots_by_kab['day'] = hotspots_by_kab['acq_date'].dt.day

print("Contoh data hasil pra-pemrosesan lengkap:")
display(hotspots_by_kab[['acq_date', 'year', 'month', 'KAB_KOTA', 'latitude', 'longitude', 'confidence', 'brightness', 'frp']].head())
'''))

# Cell 7: Eksplorasi Data Temporal (EDA Tahun dan Bulan)
cells.append(nbf.v4.new_markdown_cell('''## 7. Eksplorasi Data Temporal: Fluktuasi Antar Tahun (2016–2025)
### Analisis Fenomena Iklim:
Sebaran titik panas di Riau sangat dipengaruhi oleh anomali iklim global:
- **Tahun El Niño / Kering Ekstrem (2016, 2019, 2023)**: Menghasilkan volume titik panas ribuan titik.
- **Tahun La Niña / Tahun Basah (2020–2022)**: Menghasilkan volume titik panas yang jauh lebih rendah (< 1.000 titik).
Perbedaan volume drastis ini menjadi alasan mendasar mengapa penentuan parameter DBSCAN dan K-Means harus dievaluasi secara dinamis/adaptif.'''))

cells.append(nbf.v4.new_code_cell('''yearly_summary = hotspots_by_kab.groupby('year').agg(
    Jumlah_Hotspot=('confidence', 'count'),
    Avg_Confidence=('confidence', 'mean'),
    Avg_FRP=('frp', 'mean'),
    Avg_Brightness=('brightness', 'mean')
).reset_index()

display(yearly_summary)

# Visualisasi Bar Chart Tren Tahunan
plt.figure(figsize=(12, 5))
bars = plt.bar(yearly_summary['year'], yearly_summary['Jumlah_Hotspot'], color='#e74c3c', edgecolor='black', alpha=0.85)

# Labeling pada setiap bar
for bar in bars:
    height = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2., height + 100, f'{int(height):,}', ha='center', va='bottom', fontsize=10, fontweight='bold')

plt.title('Tren Tahunan Jumlah Titik Panas (Hotspot) di Provinsi Riau (2016–2025)', fontsize=14, fontweight='bold', pad=15)
plt.xlabel('Tahun Pengamatan', fontsize=12)
plt.ylabel('Jumlah Titik Panas Valid', fontsize=12)
plt.xticks(yearly_summary['year'])
plt.ylim(0, max(yearly_summary['Jumlah_Hotspot']) * 1.15)
plt.tight_layout()
plt.savefig('grafik_tren_tahunan_hotspot.png', dpi=300)
plt.show()
'''))

# Cell 8: Eksplorasi Data Spasial per Kabupaten
cells.append(nbf.v4.new_markdown_cell('''## 8. Eksplorasi Sebaran Spasial per Kabupaten/Kota di Riau
Kita memetakan kabupaten mana saja yang memiliki konsentrasi titik panas tertinggi di Provinsi Riau selama periode 2016–2025.'''))

cells.append(nbf.v4.new_code_cell('''kab_summary = hotspots_by_kab['KAB_KOTA'].value_counts().reset_index()
kab_summary.columns = ['Kabupaten_Kota', 'Jumlah_Hotspot']
kab_summary['Persentase'] = (kab_summary['Jumlah_Hotspot'] / len(hotspots_by_kab)) * 100

display(kab_summary)

plt.figure(figsize=(12, 6))
sns.barplot(data=kab_summary, x='Jumlah_Hotspot', y='Kabupaten_Kota', palette='flare')
plt.title('Peringkat Sebaran Titik Panas per Kabupaten/Kota di Provinsi Riau (2016–2025)', fontsize=14, fontweight='bold', pad=15)
plt.xlabel('Total Titik Panas', fontsize=12)
plt.ylabel('Kabupaten / Kota', fontsize=12)
plt.tight_layout()
plt.savefig('grafik_sebaran_kabupaten_hotspot.png', dpi=300)
plt.show()
'''))

# Cell 9: Peta Sebaran Spasial Hotspot Mentah vs Bersih
cells.append(nbf.v4.new_markdown_cell('''## 9. Visualisasi Peta Sebaran Titik Panas Valid di Riau
Visualisasi kartografis sebaran titik panas di atas batas poligon 12 Kabupaten/Kota di Provinsi Riau.'''))

cells.append(nbf.v4.new_code_cell('''fig, ax = plt.subplots(figsize=(11, 9))

# Plot poligon 12 kabupaten
riau_kab.plot(ax=ax, color='#f5f6fa', edgecolor='#2f3640', linewidth=1.2)

# Plot sebaran hotspot dengan transparansi
hotspots_by_kab.plot(ax=ax, color='#e84118', markersize=6, alpha=0.45, label=f'Hotspot (N={len(hotspots_by_kab):,})')

# Tambahkan label nama kabupaten di centroid
for idx, row in riau_kab.iterrows():
    c = row.geometry.centroid
    ax.text(c.x, c.y, row['KAB_KOTA'], fontsize=8.5, ha='center', va='center', fontweight='bold', color='#353b48')

plt.title('Peta Distribusi Spasial Titik Panas Valid di Provinsi Riau (2016–2025)\nHasil Pra-Pemrosesan (Confidence > 30% & Spatial Clip)', 
          fontsize=13, fontweight='bold', pad=15)
plt.xlabel('Bujur (Longitude)', fontsize=11)
plt.ylabel('Lintang (Latitude)', fontsize=11)
plt.legend(loc='lower right', frameon=True, facecolor='white', framealpha=0.9)
plt.tight_layout()
plt.savefig('peta_sebaran_hotspot_riau.png', dpi=300)
plt.show()
'''))

# Cell 10: Ekspor Dataset Bersih
cells.append(nbf.v4.new_markdown_cell('''## 10. Penyimpanan Dataset Bersih Siap Pemodelan
Dataset bersih yang telah tersaring diekspor ke dalam format CSV dan GeoJSON:
1. `data_hotspot_riau_clean_2016_2025.csv`: Untuk komputasi algoritma *machine learning*.
2. `data_hotspot_riau_clean.geojson`: Untuk visualisasi geospasial di QGIS dan Dashboard interaktif.
'''))

cells.append(nbf.v4.new_code_cell('''# Simpan ke CSV
output_csv = "data_hotspot_riau_clean_2016_2025.csv"
hotspots_by_kab.drop(columns='geometry').to_csv(output_csv, index=False)
print(f"Dataset tabular bersih tersimpan di: {output_csv}")

# Simpan ke GeoJSON
output_geojson = "data_hotspot_riau_clean.geojson"
hotspots_by_kab.to_file(output_geojson, driver="GeoJSON")
print(f"Dataset geospasial bersih tersimpan di: {output_geojson}")

print("\\n--- PRA-PEMROSESAN SELESAI DENGAN SUKSES ---")
print("Silakan lanjutkan ke notebook '02_pengolahan_dan_evaluasi_clustering.ipynb'")
'''))

nb.cells = cells

with open(r'D:\ADSP PROJECT\01_pra_pemrosesan_data.ipynb', 'w', encoding='utf-8') as f:
    nbf.write(nb, f)

print('01_pra_pemrosesan_data.ipynb berhasil dibuat!')
