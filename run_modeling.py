import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import KMeans, DBSCAN
from sklearn.metrics import silhouette_score, davies_bouldin_score
from sklearn.neighbors import NearestNeighbors
from scipy.spatial.distance import cdist
import warnings
warnings.filterwarnings('ignore')

plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')

print("1. Loading clean data...")
df_clean = pd.read_csv("data_hotspot_riau_clean_2016_2025.csv")
gdf_kab = gpd.read_file("batas_kabupaten_riau.geojson")

df_2019 = df_clean[df_clean['year'] == 2019].copy().reset_index(drop=True)
coords_2019 = df_2019[['longitude', 'latitude']].values
print(f"2019 points count: {len(coords_2019)}")

# 2. Tuning K-Means
print("2. Tuning K-Means...")
k_range = range(2, 16)
wcss = []
silhouette_kmeans = []
for k in k_range:
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    lbls = km.fit_predict(coords_2019)
    wcss.append(km.inertia_)
    silhouette_kmeans.append(silhouette_score(coords_2019, lbls))

best_k = list(k_range)[np.argmax(silhouette_kmeans)]
print(f"Optimal k: {best_k} (SC: {max(silhouette_kmeans):.4f})")

# Plot Tuning K-Means
fig, ax1 = plt.subplots(figsize=(10, 4.5))
ax1.plot(k_range, wcss, 'b-o', label='Inertia/WCSS')
ax1.set_xlabel('Jumlah Klaster (k)', fontweight='bold')
ax1.set_ylabel('WCSS (Inertia)', color='b', fontweight='bold')
ax2 = ax1.twinx()
ax2.plot(k_range, silhouette_kmeans, 'g--s', label='Silhouette Score')
ax2.set_ylabel('Silhouette Coefficient', color='g', fontweight='bold')
plt.title(f'Penentuan Nilai Optimal k pada K-Means (Riau 2019)\nNilai Optimal: k = {best_k}', fontweight='bold')
plt.xticks(k_range)
plt.tight_layout()
plt.savefig('grafik_tuning_kmeans_elbow_silhouette.png', dpi=300)
plt.close()

# 3. Tuning DBSCAN (k-distance graph)
print("3. Tuning DBSCAN...")
nn = NearestNeighbors(n_neighbors=9)
nn.fit(coords_2019)
distances, _ = nn.kneighbors(coords_2019)
avg_k_dist = np.sort(np.mean(distances, axis=1))[::-1]

plt.figure(figsize=(10, 4.5))
for k_val in [4, 7, 9, 11, 13]:
    nn_k = NearestNeighbors(n_neighbors=k_val).fit(coords_2019)
    dists, _ = nn_k.kneighbors(coords_2019)
    plt.plot(np.sort(np.mean(dists, axis=1))[::-1], label=f'k = {k_val}')
plt.title('Kurva k-distance untuk Penentuan Parameter Epsilon (ε) DBSCAN (Tahun 2019)', fontweight='bold')
plt.xlabel('Indeks Titik Diurutkan Menurun', fontweight='bold')
plt.ylabel('Rata-rata Jarak ke k-tetangga (Derajat)', fontweight='bold')
plt.legend()
plt.ylim(0, 0.35)
plt.tight_layout()
plt.savefig('grafik_k_distance_dbscan.png', dpi=300)
plt.close()

# Grid search
eps_opt, minpts_opt = 0.10, 11
db = DBSCAN(eps=eps_opt, min_samples=minpts_opt)
df_2019['dbscan_cluster'] = db.fit_predict(coords_2019)

km_final = KMeans(n_clusters=best_k, random_state=42, n_init=10)
df_2019['kmeans_cluster'] = km_final.fit_predict(coords_2019)

mask_db = df_2019['dbscan_cluster'] != -1
sc_db = silhouette_score(coords_2019[mask_db], df_2019['dbscan_cluster'][mask_db])
dbi_db = davies_bouldin_score(coords_2019[mask_db], df_2019['dbscan_cluster'][mask_db])
sc_km = silhouette_score(coords_2019, df_2019['kmeans_cluster'])
dbi_km = davies_bouldin_score(coords_2019, df_2019['kmeans_cluster'])

print(f"K-Means: k={best_k}, SC={sc_km:.4f}, DBI={dbi_km:.4f}")
print(f"DBSCAN: eps={eps_opt}, MinPts={minpts_opt}, SC={sc_db:.4f}, DBI={dbi_db:.4f}, Noise={np.sum(~mask_db)}")

# 4. Generate High-Res Comparison Map
print("4. Generating High-Res Comparison Map...")
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 9), sharex=True, sharey=True)

# K-Means
gdf_kab.plot(ax=ax1, color='#f4f5f7', edgecolor='#4b6584', linewidth=0.9)
scatter1 = ax1.scatter(df_2019['longitude'], df_2019['latitude'], c=df_2019['kmeans_cluster'], 
                       cmap='Set2', s=14, alpha=0.7)
ax1.set_title(f'Clustering K-Means (k = {best_k})\nSilhouette: {sc_km:.3f} | Davies-Bouldin: {dbi_km:.3f} | Noise: 0', 
              fontsize=13, fontweight='bold', pad=10)
ax1.set_xlabel('Bujur (Longitude)', fontsize=11)
ax1.set_ylabel('Lintang (Latitude)', fontsize=11)

# DBSCAN
gdf_kab.plot(ax=ax2, color='#f4f5f7', edgecolor='#4b6584', linewidth=0.9)
noise_pts = df_2019[df_2019['dbscan_cluster'] == -1]
ax2.scatter(noise_pts['longitude'], noise_pts['latitude'], color='#a4b0be', s=10, alpha=0.5, label=f'Noise ({len(noise_pts)} titik)')
clustered_pts = df_2019[df_2019['dbscan_cluster'] != -1]
scatter2 = ax2.scatter(clustered_pts['longitude'], clustered_pts['latitude'], c=clustered_pts['dbscan_cluster'], 
                       cmap='tab20', s=16, alpha=0.75)
ax2.set_title(f'Clustering DBSCAN (ε = {eps_opt}, MinPts = {minpts_opt})\nSilhouette: {sc_db:.3f} | Davies-Bouldin: {dbi_db:.3f} | Noise: {len(noise_pts)} ({(len(noise_pts)/len(df_2019))*100:.2f}%)', 
              fontsize=13, fontweight='bold', pad=10)
ax2.set_xlabel('Bujur (Longitude)', fontsize=11)
ax2.legend(loc='lower right', frameon=True, facecolor='white', framealpha=0.9)

for ax in (ax1, ax2):
    for idx, row in gdf_kab.iterrows():
        c = row.geometry.centroid
        ax.text(c.x, c.y, row['KAB_KOTA'], fontsize=7.5, ha='center', va='center', color='#2f3542', alpha=0.6)

plt.suptitle('Perbandingan Spasial Pengelompokan Titik Panas di Provinsi Riau (Tahun 2019)\nAnalisis Model Berbasis Centroid (K-Means) vs Berbasis Kepadatan (DBSCAN)', 
             fontsize=15, fontweight='bold', y=0.98)
plt.tight_layout()
plt.savefig('peta_komparasi_kmeans_dbscan.png', dpi=300)
plt.close()
print("High-res comparison map saved as peta_komparasi_kmeans_dbscan.png")

# 5. Multi-year processing
print("5. Processing Multi-Year 2016-2025...")
multi_results = []
all_clustered_list = []

for yr in sorted(df_clean['year'].unique()):
    sub = df_clean[df_clean['year'] == yr].copy().reset_index(drop=True)
    pts = sub[['longitude', 'latitude']].values
    n = len(sub)
    
    # K-Means
    km_yr = KMeans(n_clusters=4, random_state=42, n_init=5)
    sub['kmeans_cluster'] = km_yr.fit_predict(pts)
    sc_k = silhouette_score(pts, sub['kmeans_cluster'])
    dbi_k = davies_bouldin_score(pts, sub['kmeans_cluster'])
    
    # DBSCAN
    if n > 3000:
        ep, mp = 0.10, 11
    elif n > 1000:
        ep, mp = 0.10, 7
    else:
        ep, mp = 0.12, 3
    db_yr = DBSCAN(eps=ep, min_samples=mp)
    sub['dbscan_cluster'] = db_yr.fit_predict(pts)
    
    m = sub['dbscan_cluster'] != -1
    n_cl = len(set(sub['dbscan_cluster'])) - (1 if -1 in sub['dbscan_cluster'].values else 0)
    n_ns = np.sum(~m)
    
    if n_cl >= 2 and np.sum(m) > n_cl:
        sc_d = silhouette_score(pts[m], sub['dbscan_cluster'][m])
        dbi_d = davies_bouldin_score(pts[m], sub['dbscan_cluster'][m])
    else:
        sc_d, dbi_d = 0.0, 0.0
        
    multi_results.append({
        'Tahun': yr,
        'Jumlah_Titik': n,
        'KMeans_k': 4,
        'KMeans_SC': round(sc_k, 3),
        'KMeans_DBI': round(dbi_k, 3),
        'DBSCAN_eps': ep,
        'DBSCAN_MinPts': mp,
        'DBSCAN_Clusters': n_cl,
        'DBSCAN_Noise': n_ns,
        'DBSCAN_SC': round(sc_d, 3),
        'DBSCAN_DBI': round(dbi_d, 3)
    })
    all_clustered_list.append(sub)

df_multi = pd.DataFrame(multi_results)
df_multi.to_csv('rekapitulasi_evaluasi_multitahun.csv', index=False)
print("Multitahun evaluation saved:")
print(df_multi)

# Save all clustered data to geojson
all_clustered_df = pd.concat(all_clustered_list, ignore_index=True)
gdf_all = gpd.GeoDataFrame(
    all_clustered_df, 
    geometry=gpd.points_from_xy(all_clustered_df['longitude'], all_clustered_df['latitude']), 
    crs='EPSG:4326'
)
gdf_all.to_file('data_hotspot_riau_clustered_2016_2025.geojson', driver='GeoJSON')
print(f"All clustered data saved: {len(gdf_all)} records.")
