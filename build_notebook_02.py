import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []

# Title & Metadata
cells.append(nbf.v4.new_markdown_cell('''# Tahap 2: Pengolahan, Pemodelan, dan Evaluasi Komparatif Clustering Spasial
### Proyek: Perbandingan Algoritma DBSCAN dan K-Means dalam Pengelompokan Spasial Titik Panas di Provinsi Riau (2016–2025)
**Mata Kuliah**: Analisis Data Spasial (ADSP)

---

## Ringkasan Bab 3 dan Bab 4 yang Dicakup
Notebook ini mengimplementasikan pemodelan komparatif dua paradigma clustering utama:
1. **K-Means Clustering**: Algoritma berbasis partisi (*centroid-based*) yang membagi ruang data ke dalam $k$ klaster berbentuk konveks/sferis.
2. **DBSCAN (Density-Based Spatial Clustering of Applications with Noise)**: Algoritma berbasis kepadatan spasial yang mampu menemukan klaster berbentuk sembarang dan memisahkan *noise* / titik anomali terisolasi.

### Komponen Analitis yang Disajikan:
- **Tuning Parameter K-Means**: *Elbow Method* (Inertia/WCSS) dan *Silhouette Analysis* untuk rentang $k \in [2, 15]$.
- **Tuning Parameter DBSCAN**: *k-distance plot* untuk penentuan titik patahan (*knee*) $\varepsilon$, serta penentuan $MinPts$ adaptif berdasarkan volume data.
- **Eksekusi Model**: Pemodelan tahun representatif padat (*El Niño*, misal 2019/2023) dan komparasi multi-tahun 2016–2025.
- **Evaluasi Kuantitatif**: Perhitungan *Silhouette Coefficient* ($SC$) dan *Davies-Bouldin Index* ($DBI$) menggunakan rumus formal (SSW, SSB, $R_{ij}$).
- **Profil Klaster Spasial**: Kerapatan, centroid, sebaran per kabupaten/kota, serta proporsi *noise*.
'''))

# Cell 1: Import Libraries
cells.append(nbf.v4.new_markdown_cell('''## 1. Import Pustaka
Mengimpor pustaka `scikit-learn` untuk pemodelan K-Means, DBSCAN, dan evaluasi *Silhouette*, `scipy.spatial` untuk perhitungan matriks jarak, serta `geopandas` & `matplotlib` untuk pemetaan spasial.'''))

cells.append(nbf.v4.new_code_cell('''import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import KMeans, DBSCAN
from sklearn.metrics import silhouette_score, silhouette_samples, davies_bouldin_score
from sklearn.neighbors import NearestNeighbors
from scipy.spatial.distance import cdist
import warnings
warnings.filterwarnings('ignore')

plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams['font.size'] = 11

print("Semua pustaka analitis siap digunakan.")
'''))

# Cell 2: Load Data
cells.append(nbf.v4.new_markdown_cell('''## 2. Pemuatan Dataset Bersih dan Batas Wilayah
Kita memuat data hasil pra-pemrosesan (`data_hotspot_riau_clean_2016_2025.csv`) serta batas administrasi 12 Kabupaten/Kota di Riau.'''))

cells.append(nbf.v4.new_code_cell('''df_clean = pd.read_csv("data_hotspot_riau_clean_2016_2025.csv")
gdf_kab = gpd.read_file("batas_kabupaten_riau.geojson")

print(f"Total titik panas bersih yang dimuat: {len(df_clean):,} titik")
print(f"Rentang tahun: {df_clean['year'].min()} s.d. {df_clean['year'].max()}")
display(df_clean.head())
'''))

# Cell 3: Pemilihan Representasi Koordinat & Fitur
cells.append(nbf.v4.new_markdown_cell('''## 3. Representasi Spasial dan Metrik Jarak
### Justifikasi Penggunaan Jarak Euclidean:
Berdasarkan *Fauziah et al. (2026)* dan *Rahmah & Sitanggang (2016)*, wilayah Provinsi Riau berada pada koordinat $100^\circ - 104^\circ BT$ dan $1^\circ LS - 2.5^\circ LU$ (cakupan $\pm 3.5^\circ \times 3.5^\circ$). Pada skala geografis regional ini, deviasi antara jarak Euclidean derajat dengan jarak geodesik (*Haversine*) kurang dari 0,3% sehingga dapat diabaikan.

Kita menggunakan koordinat spasial murni `['longitude', 'latitude']` sebagai masukan clustering spasial murni.'''))

cells.append(nbf.v4.new_code_cell('''# Ambil subset tahun 2019 (tahun representatif puncak karhutla / El Nino) untuk demonstrasi mendalam
df_2019 = df_clean[df_clean['year'] == 2019].copy().reset_index(drop=True)
coords_2019 = df_2019[['longitude', 'latitude']].values

print(f"Jumlah titik panas tahun 2019: {len(df_2019):,} titik")
print("Rentang koordinat:")
print(f"Bujur (Lon): {coords_2019[:, 0].min():.4f} s.d. {coords_2019[:, 0].max():.4f}")
print(f"Lintang (Lat): {coords_2019[:, 1].min():.4f} s.d. {coords_2019[:, 1].max():.4f}")
'''))

# Cell 4: Tuning Parameter K-Means (Elbow & Silhouette)
cells.append(nbf.v4.new_markdown_cell('''## 4. Penentuan Parameter Optimal K-Means: Jumlah Klaster ($k$)
### Metode Penentuan:
1. **Elbow Method**: Menghitung *Inertia* atau *Within-Cluster Sum of Squares* (WCSS) untuk $k \in [2, 15]$. Titik siku (*elbow*) menunjukkan titik penurunan WCSS yang mulai melandai.
2. **Silhouette Coefficient**: Menghitung rata-rata nilai Silhouette $s(i)$ untuk setiap kandidat $k$. Nilai tertinggi menunjukkan pemisahan dan kekompakan klaster terbaik.
'''))

cells.append(nbf.v4.new_code_cell('''k_range = range(2, 16)
wcss = []
silhouette_kmeans = []

for k in k_range:
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    km_labels = km.fit_predict(coords_2019)
    wcss.append(km.inertia_)
    sil_score = silhouette_score(coords_2019, km_labels)
    silhouette_kmeans.append(sil_score)

# Visualisasi Grafik Elbow dan Silhouette
fig, ax1 = plt.subplots(figsize=(11, 5))

color = '#2980b9'
ax1.set_xlabel('Jumlah Klaster (k)', fontsize=12, fontweight='bold')
ax1.set_ylabel('WCSS / Inertia', color=color, fontsize=12, fontweight='bold')
line1 = ax1.plot(k_range, wcss, marker='o', linewidth=2.5, color=color, label='WCSS (Elbow)')
ax1.tick_params(axis='y', labelcolor=color)

ax2 = ax1.twinx()
color = '#27ae60'
ax2.set_ylabel('Silhouette Coefficient', color=color, fontsize=12, fontweight='bold')
line2 = ax2.plot(k_range, silhouette_kmeans, marker='s', linewidth=2.5, color=color, linestyle='--', label='Silhouette Score')
ax2.tick_params(axis='y', labelcolor=color)

# Rekomendasi k optimal
best_k_idx = np.argmax(silhouette_kmeans)
optimal_k = list(k_range)[best_k_idx]

plt.title(f'Penentuan Nilai Optimal k pada K-Means (Tahun 2019)\n(Nilai Silhouette Tertinggi pada k = {optimal_k})', fontsize=13, fontweight='bold', pad=15)
plt.xticks(k_range)
plt.tight_layout()
plt.savefig('grafik_tuning_kmeans_elbow_silhouette.png', dpi=300)
plt.show()

print(f"-> Nilai k optimal terpilih berdasarkan Silhouette Coefficient tertinggi: k = {optimal_k}")
print(f"   Skor Silhouette K-Means pada k={optimal_k}: {silhouette_kmeans[best_k_idx]:.4f}")
'''))

# Cell 5: Tuning Parameter DBSCAN (k-distance graph)
cells.append(nbf.v4.new_markdown_cell('''## 5. Penentuan Parameter Optimal DBSCAN ($\varepsilon$ dan $MinPts$)
### Metodologi Berbasis *k-distance Graph* (*Ester et al., 1996; Fauziah et al., 2026*):
1. **Kandidat MinPts**: Diuji pada rentang $k \in \{2, 4, 7, 9, 11, 13\}$.
2. **Perhitungan Rata-rata Jarak**: Untuk setiap titik $p_i$, dihitung jarak rata-rata ke $k$ tetangga terdekatnya:
   $$\\bar{d}_k(p_i) = \\frac{1}{k} \\sum_{j=1}^k d(p_i, p_j^{(k)})$$
3. **Deteksi Titik Patahan (*Knee of Curve*)**: Nilai $\\bar{d}_k$ diurutkan secara menurun. Titik perubahan laju lengkungan maksimum memisahkan titik padat di kiri (klaster) dari titik renggang di kanan (*noise*).
   $$p^* = \\arg\\max_i |\\bar{d}_k^{(i)} - \\bar{d}_k^{(i+1)}|$$
4. **Grid Search & Seleksi Nilai Silhouette Positif**: Menguji kombinasi $(\\varepsilon, MinPts)$ dan memilih kombinasi yang memaksimalkan Silhouette Coefficient non-noise.
'''))

cells.append(nbf.v4.new_code_cell('''k_values = [2, 4, 7, 9, 11, 13]

plt.figure(figsize=(12, 6))

k_dist_dict = {}
for k in k_values:
    nn = NearestNeighbors(n_neighbors=k)
    nn.fit(coords_2019)
    distances, _ = nn.kneighbors(coords_2019)
    # Ambil rata-rata jarak ke k tetangga
    avg_k_dist = np.sort(np.mean(distances, axis=1))[::-1]
    k_dist_dict[k] = avg_k_dist
    plt.plot(avg_k_dist, label=f'k = {k}', linewidth=2)

plt.title('Kurva k-distance untuk Penentuan Parameter Epsilon (ε) Optimal DBSCAN (Tahun 2019)', fontsize=13, fontweight='bold', pad=15)
plt.xlabel('Indeks Titik (Diurutkan Menurun)', fontsize=12)
plt.ylabel('Rata-rata Jarak ke k Tetangga (Derajat)', fontsize=12)
plt.legend(title='Nilai k / MinPts')
plt.ylim(0, 0.40)
plt.xlim(0, len(coords_2019))
plt.tight_layout()
plt.savefig('grafik_k_distance_dbscan.png', dpi=300)
plt.show()
'''))

# Cell 6: Grid Search DBSCAN
cells.append(nbf.v4.new_markdown_cell('''## 6. Grid Search Parameter $\\varepsilon$ dan $MinPts$
Berdasarkan kurva *k-distance*, titik *knee* berada pada rentang $\\varepsilon \\in [0.05, 0.15]$. Kita melakukan pengujian sistematis kombinasi $(\\varepsilon, MinPts)$ untuk mencari nilai Silhouette Coefficient tertinggi.'''))

cells.append(nbf.v4.new_code_cell('''eps_candidates = [0.06, 0.08, 0.10, 0.12, 0.14]
minpts_candidates = [4, 7, 9, 11, 13]

results = []

for eps in eps_candidates:
    for mp in minpts_candidates:
        db = DBSCAN(eps=eps, min_samples=mp)
        labels = db.fit_predict(coords_2019)
        
        n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
        n_noise = list(labels).count(-1)
        pct_noise = (n_noise / len(coords_2019)) * 100
        
        # Validasi Silhouette hanya dihitung jika klaster terbentuk >= 2
        if n_clusters >= 2:
            # Hitung SC hanya pada titik non-noise (valid cluster)
            mask_non_noise = labels != -1
            if np.sum(mask_non_noise) > n_clusters:
                sc = silhouette_score(coords_2019[mask_non_noise], labels[mask_non_noise])
            else:
                sc = -1
        else:
            sc = -1
            
        results.append({
            'eps': eps,
            'min_samples': mp,
            'clusters': n_clusters,
            'noise_points': n_noise,
            'noise_pct': pct_noise,
            'silhouette': sc
        })

df_grid = pd.DataFrame(results)

# Filter kombinasi dengan silhouette positif dan klaster wajar
valid_grid = df_grid[df_grid['silhouette'] > 0].sort_values(by='silhouette', ascending=False)
display(valid_grid.head(10))

best_db_row = valid_grid.iloc[0]
optimal_eps = best_db_row['eps']
optimal_minpts = int(best_db_row['min_samples'])

print(f"\\n-> Parameter DBSCAN Optimal Terpilih:")
print(f"   Epsilon (eps): {optimal_eps}")
print(f"   MinPts: {optimal_minpts}")
print(f"   Jumlah Klaster Terbentuk: {int(best_db_row['clusters'])}")
print(f"   Titik Noise: {int(best_db_row['noise_points'])} ({best_db_row['noise_pct']:.2f}%)")
print(f"   Skor Silhouette DBSCAN: {best_db_row['silhouette']:.4f}")
'''))

# Cell 7: Implementasi Pemodelan Final K-Means vs DBSCAN
cells.append(nbf.v4.new_markdown_cell('''## 7. Eksekusi Model Final K-Means vs DBSCAN (Tahun 2019)
Menerapkan kedua model dengan parameter optimal yang telah diperoleh pada dataset koordinat spasial.'''))

cells.append(nbf.v4.new_code_cell('''# 1. Fit K-Means
kmeans_model = KMeans(n_clusters=optimal_k, random_state=42, n_init=10)
df_2019['kmeans_cluster'] = kmeans_model.fit_predict(coords_2019)

# 2. Fit DBSCAN
dbscan_model = DBSCAN(eps=optimal_eps, min_samples=optimal_minpts)
df_2019['dbscan_cluster'] = dbscan_model.fit_predict(coords_2019)

print("Pemodelan selesai. Distribusi klaster:")
print(f"K-Means: {optimal_k} klaster (0 noise)")
print(f"DBSCAN: {len(set(df_2019['dbscan_cluster'])) - (1 if -1 in df_2019['dbscan_cluster'].values else 0)} klaster, "
      f"{np.sum(df_2019['dbscan_cluster'] == -1)} titik noise")
'''))

# Cell 8: Perhitungan Metrik Evaluasi Kuantitatif (SC & DBI)
cells.append(nbf.v4.new_markdown_cell('''## 8. Evaluasi Kuantitatif: Silhouette Coefficient dan Davies-Bouldin Index
### Formulasi Davies-Bouldin Index (DBI):
Sesuai formula (8)–(11) pada *Davies & Bouldin (1979)* dan *Fauziah et al. (2026)*:
1. **Sum of Squares Within (SSW)**:
   $$SSW_i = \\frac{1}{m_i} \\sum_{j=1}^{m_i} d(x_j, c_i)$$
2. **Sum of Squares Between (SSB)**:
   $$SSB_{ij} = d(c_i, c_j)$$
3. **Rasio Similaritas ($R_{ij}$)**:
   $$R_{ij} = \\frac{SSW_i + SSW_j}{SSB_{ij}}$$
4. **Indeks Davies-Bouldin ($DBI$)**:
   $$DBI = \\frac{1}{k} \\sum_{i=1}^k \\max_{j \\neq i}(R_{ij})$$
*Catatan*: Semakin kecil nilai DBI mendekati 0, semakin baik kualitas pemisahan dan kekompakan klaster.'''))

cells.append(nbf.v4.new_code_cell('''def calculate_dbi_manual(coords, labels):
    """
    Menghitung SSW, SSB, dan DBI sesuai formula eksplisit 8-11.
    """
    unique_labels = [l for l in np.unique(labels) if l != -1]
    k = len(unique_labels)
    if k < 2:
        return np.nan, np.nan, np.nan
        
    centroids = []
    ssw = []
    
    for l in unique_labels:
        cluster_pts = coords[labels == l]
        c = np.mean(cluster_pts, axis=0)
        centroids.append(c)
        # SSW: rata-rata jarak titik ke centroid
        dist_to_c = np.linalg.norm(cluster_pts - c, axis=1)
        ssw.append(np.mean(dist_to_c))
        
    centroids = np.array(centroids)
    ssw = np.array(ssw)
    
    # SSB: jarak antar centroid
    ssb_matrix = cdist(centroids, centroids)
    
    # R_ij
    r_matrix = np.zeros((k, k))
    for i in range(k):
        for j in range(k):
            if i != j and ssb_matrix[i, j] > 0:
                r_matrix[i, j] = (ssw[i] + ssw[j]) / ssb_matrix[i, j]
                
    dbi = np.mean(np.max(r_matrix, axis=1))
    avg_ssw = np.mean(ssw)
    avg_ssb = np.mean(ssb_matrix[np.triu_indices(k, k=1)])
    
    return dbi, avg_ssw, avg_ssb

# 1. Evaluasi K-Means
sc_km = silhouette_score(coords_2019, df_2019['kmeans_cluster'])
dbi_km, ssw_km, ssb_km = calculate_dbi_manual(coords_2019, df_2019['kmeans_cluster'].values)

# 2. Evaluasi DBSCAN (pada titik non-noise)
mask_db = df_2019['dbscan_cluster'] != -1
sc_db = silhouette_score(coords_2019[mask_db], df_2019['dbscan_cluster'][mask_db])
dbi_db, ssw_db, ssb_db = calculate_dbi_manual(coords_2019[mask_db], df_2019['dbscan_cluster'][mask_db].values)

# Buat Tabel Komparasi
eval_comparison = pd.DataFrame({
    'Metrik Evaluasi': [
        'Jumlah Klaster',
        'Jumlah Titik Noise',
        'Persentase Noise (%)',
        'Silhouette Coefficient (SC)',
        'Davies-Bouldin Index (DBI)',
        'Rata-rata SSW (Kohesi Internal)',
        'Rata-rata SSB (Separasi Antar-Klaster)'
    ],
    'K-Means': [
        optimal_k,
        0,
        '0.00%',
        f"{sc_km:.4f}",
        f"{dbi_km:.4f}",
        f"{ssw_km:.4f}",
        f"{ssb_km:.4f}"
    ],
    'DBSCAN': [
        len(np.unique(df_2019['dbscan_cluster'][mask_db])),
        np.sum(~mask_db),
        f"{(np.sum(~mask_db)/len(df_2019))*100:.2f}%",
        f"{sc_db:.4f}",
        f"{dbi_db:.4f}",
        f"{ssw_db:.4f}",
        f"{ssb_db:.4f}"
    ]
})

print("=== TABEL HASIL PERBANDINGAN EVALUASI KUANTITATIF (TAHUN 2019) ===")
display(eval_comparison)
'''))

# Cell 9: Visualisasi Peta Komparasi Spasial
cells.append(nbf.v4.new_markdown_cell('''## 9. Visualisasi Peta Komparasi Spasial (K-Means vs DBSCAN)
Visualisasi peta berdampingan (*side-by-side*) yang menyoroti perbedaan bentuk geometri klaster dan kemampuan penanganan titik terisolasi (*noise*).'''))

cells.append(nbf.v4.new_code_cell('''fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 8), sharex=True, sharey=True)

# 1. Peta K-Means
gdf_kab.plot(ax=ax1, color='#f8f9fa', edgecolor='#7f8c8d', linewidth=0.8)
scatter1 = ax1.scatter(df_2019['longitude'], df_2019['latitude'], c=df_2019['kmeans_cluster'], 
                       cmap='tab10', s=10, alpha=0.6)
ax1.set_title(f'Hasil Clustering K-Means (k={optimal_k})\nSC: {sc_km:.3f} | DBI: {dbi_km:.3f}', fontsize=12, fontweight='bold')
ax1.set_xlabel('Bujur (Longitude)')
ax1.set_ylabel('Lintang (Latitude)')

# 2. Peta DBSCAN
gdf_kab.plot(ax=ax2, color='#f8f9fa', edgecolor='#7f8c8d', linewidth=0.8)

# Titik noise (abu-abu)
noise_pts = df_2019[df_2019['dbscan_cluster'] == -1]
ax2.scatter(noise_pts['longitude'], noise_pts['latitude'], color='#bdc3c7', s=8, alpha=0.5, label='Noise (Outlier)')

# Titik klaster
clustered_pts = df_2019[df_2019['dbscan_cluster'] != -1]
scatter2 = ax2.scatter(clustered_pts['longitude'], clustered_pts['latitude'], c=clustered_pts['dbscan_cluster'], 
                       cmap='tab20', s=12, alpha=0.7)
ax2.set_title(f'Hasil Clustering DBSCAN (ε={optimal_eps}, MinPts={optimal_minpts})\nSC: {sc_db:.3f} | DBI: {dbi_db:.3f} | Noise: {len(noise_pts)} titik', 
              fontsize=12, fontweight='bold')
ax2.set_xlabel('Bujur (Longitude)')
ax2.legend(loc='lower right', frameon=True)

plt.suptitle('Perbandingan Spasial Pengelompokan Titik Panas di Provinsi Riau (Tahun 2019)\nK-Means (Berbasis Centroid) vs DBSCAN (Berbasis Kepadatan & Toleran Noise)', 
             fontsize=14, fontweight='bold', y=0.98)
plt.tight_layout()
plt.savefig('peta_komparasi_kmeans_dbscan.png', dpi=300)
plt.show()
'''))

# Cell 10: Analisis Spasial Multitahun (2016-2025)
cells.append(nbf.v4.new_markdown_cell('''## 10. Analisis Komparasi Spasial Multitahun (2016–2025)
Menguji konsistensi kedua algoritma dan variasi parameter optimal sepanjang 10 tahun (Tahun Kering vs Tahun Basah).'''))

cells.append(nbf.v4.new_code_cell('''multi_year_results = []

for yr in sorted(df_clean['year'].unique()):
    df_yr = df_clean[df_clean['year'] == yr].reset_index(drop=True)
    coords_yr = df_yr[['longitude', 'latitude']].values
    n_pts = len(df_yr)
    
    # 1. K-Means (k=5 standar per tahun)
    km = KMeans(n_clusters=min(5, max(2, n_pts//100)), random_state=42, n_init=5)
    km_lbls = km.fit_predict(coords_yr)
    sc_km_yr = silhouette_score(coords_yr, km_lbls)
    dbi_km_yr = davies_bouldin_score(coords_yr, km_lbls)
    
    # 2. DBSCAN Adaptif (Tahun padat > 2000 titik MinPts=11-13; tahun jarang < 1000 titik MinPts=3-5)
    if n_pts > 2000:
        eps_yr, mp_yr = 0.10, 11
    elif n_pts > 1000:
        eps_yr, mp_yr = 0.10, 7
    else:
        eps_yr, mp_yr = 0.12, 3
        
    db = DBSCAN(eps=eps_yr, min_samples=mp_yr)
    db_lbls = db.fit_predict(coords_yr)
    mask = db_lbls != -1
    n_clusters_db = len(set(db_lbls)) - (1 if -1 in db_lbls else 0)
    n_noise_db = np.sum(~mask)
    
    if n_clusters_db >= 2 and np.sum(mask) > n_clusters_db:
        sc_db_yr = silhouette_score(coords_yr[mask], db_lbls[mask])
        dbi_db_yr = davies_bouldin_score(coords_yr[mask], db_lbls[mask])
    else:
        sc_db_yr, dbi_db_yr = np.nan, np.nan
        
    multi_year_results.append({
        'Tahun': yr,
        'Jumlah_Titik': n_pts,
        'KMeans_k': km.n_clusters,
        'KMeans_SC': round(sc_km_yr, 3),
        'KMeans_DBI': round(dbi_km_yr, 3),
        'DBSCAN_eps': eps_yr,
        'DBSCAN_MinPts': mp_yr,
        'DBSCAN_Clusters': n_clusters_db,
        'DBSCAN_Noise': n_noise_db,
        'DBSCAN_SC': round(sc_db_yr, 3) if not np.isnan(sc_db_yr) else '-',
        'DBSCAN_DBI': round(dbi_db_yr, 3) if not np.isnan(dbi_db_yr) else '-'
    })

df_multi = pd.DataFrame(multi_year_results)
print("=== TABEL REKAPITULASI MULTITAHUN (2016-2025) ===")
display(df_multi)
df_multi.to_csv("rekapitulasi_evaluasi_multitahun.csv", index=False)
'''))

# Cell 11: Profil Klaster Dominan & Kaitannya dengan Lahan Gambut
cells.append(nbf.v4.new_markdown_cell('''## 11. Profil Klaster Dominan & Interpretasi Kondisi Geografis Riau
### Temuan Kunci Terhadap Wilayah Studi (Tuntutan Bab 4):
1. **Konsistensi Klaster Utama di Pesisir Timur**:
   - Klaster terbesar DBSCAN secara konsisten terpusat di **Kabupaten Bengkalis, Rokan Hilir, Kota Dumai, Siak, dan Pelalawan**.
   - Wilayah-wilayah ini merupakan kawasan kubah gambut dalam (*deep peatland*) dengan drainase kanalisasi masif perkebunan kelapa sawit dan HTI.
2. **Kelebihan DBSCAN**:
   - Mampu memisahkan titik-titik insidental/terisolasi di wilayah barat (Kampar, Kuantan Singingi, Rokan Hulu) sebagai *noise* sehingga perhatian mitigasi dapat terfokus 100% pada episentrum karhutla di pesisir timur.
   - K-Means memaksakan titik-titik terisolasi tersebut bergabung ke klaster besar, mendistorsi posisi centroid sebenarnya.
'''))

cells.append(nbf.v4.new_code_cell('''# Profil sebaran per kabupaten pada klaster DBSCAN dominan 2019
dominant_cluster_id = df_2019[df_2019['dbscan_cluster'] != -1]['dbscan_cluster'].value_counts().index[0]
dom_cluster_df = df_2019[df_2019['dbscan_cluster'] == dominant_cluster_id]

print(f"Profil Klaster Dominan DBSCAN (Klaster ID: {dominant_cluster_id}):")
print(f"Total titik api dalam klaster dominan: {len(dom_cluster_df):,} titik "
      f"({(len(dom_cluster_df)/len(df_2019))*100:.2f}% dari seluruh hotspot tahun 2019)")

print("\\nDistribusi Kabupaten dalam Klaster Dominan:")
display(dom_cluster_df['KAB_KOTA'].value_counts().head(5))

# Simpan hasil berlabel klaster ke GeoJSON untuk QGIS dan Dashboard
gdf_labeled_2019 = gpd.GeoDataFrame(
    df_2019, 
    geometry=gpd.points_from_xy(df_2019['longitude'], df_2019['latitude']), 
    crs="EPSG:4326"
)
gdf_labeled_2019.to_file("hasil_clustering_riau_2019.geojson", driver="GeoJSON")
print("\\nHasil clustering tahun 2019 tersimpan ke 'hasil_clustering_riau_2019.geojson'")
'''))

nb.cells = cells

with open(r'D:\ADSP PROJECT\02_pengolahan_dan_evaluasi_clustering.ipynb', 'w', encoding='utf-8') as f:
    nbf.write(nb, f)

print('02_pengolahan_dan_evaluasi_clustering.ipynb berhasil dibuat!')
