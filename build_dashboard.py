import json
import pandas as pd
import geopandas as gpd

print("1. Preparing data for interactive dashboard...")

# Load cleaned & clustered data
df_clustered = pd.read_csv("data_hotspot_riau_clean_2016_2025.csv")
gdf_kab = gpd.read_file("batas_kabupaten_riau.geojson")
df_multi = pd.read_csv("rekapitulasi_evaluasi_multitahun.csv")

# Load clustered geojson to extract clusters
gdf_all_clustered = gpd.read_file("data_hotspot_riau_clustered_2016_2025.geojson")

# Prepare lightweight points array for Leaflet visualization
# To keep HTML load instantaneous while having rich coverage, take all 2019 points + stratified samples from other years (total ~6,000 points)
df_2019 = gdf_all_clustered[gdf_all_clustered['year'] == 2019]
df_others = gdf_all_clustered[gdf_all_clustered['year'] != 2019].sample(frac=0.4, random_state=42)
df_display = pd.concat([df_2019, df_others]).sort_values(by=['year', 'acq_date'])

points_list = []
for _, row in df_display.iterrows():
    points_list.append([
        round(row['latitude'], 4),
        round(row['longitude'], 4),
        int(row['year']),
        int(row['confidence']),
        str(row['KAB_KOTA']),
        int(row['kmeans_cluster']),
        int(row['dbscan_cluster']),
        str(row['acq_date'])[:10]
    ])

print(f"Points selected for interactive map: {len(points_list):,}")

# Prepare GeoJSON polygons of 12 regencies (simplified for fast rendering)
kab_features = []
for _, row in gdf_kab.iterrows():
    kab_features.append({
        "type": "Feature",
        "properties": {
            "name": row['KAB_KOTA'],
            "code": row['KODE_KK']
        },
        "geometry": json.loads(gpd.GeoSeries([row.geometry.simplify(0.005)]).to_json())['features'][0]['geometry']
    })

kab_geojson = {
    "type": "FeatureCollection",
    "features": kab_features
}

# Multi-year stats summary
multi_stats = df_multi.to_dict(orient='records')

# Yearly counts and regency counts
yearly_counts = gdf_all_clustered['year'].value_counts().sort_index().to_dict()
kab_counts = gdf_all_clustered['KAB_KOTA'].value_counts().to_dict()

# HTML Dashboard Template
html_content = f'''<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dashboard Spasial Karhutla Riau (2016–2025) | DBSCAN vs K-Means</title>
    
    <!-- CSS Framework & Libraries -->
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;600;700;800&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    
    <style>
        body {{
            font-family: 'Plus Jakarta Sans', sans-serif;
            background-color: #f1f5f9;
            color: #1e293b;
        }}
        .navbar-brand {{
            font-weight: 800;
            letter-spacing: -0.5px;
        }}
        .card {{
            border: none;
            border-radius: 12px;
            box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.05), 0 2px 4px -2px rgb(0 0 0 / 0.05);
            background: #ffffff;
        }}
        .kpi-card {{
            transition: transform 0.2s ease, box-shadow 0.2s ease;
            border-left: 4px solid #3b82f6;
        }}
        .kpi-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 10px 15px -3px rgb(0 0 0 / 0.1);
        }}
        .kpi-val {{
            font-size: 1.75rem;
            font-weight: 800;
            color: #0f172a;
        }}
        .kpi-label {{
            font-size: 0.8rem;
            text-transform: uppercase;
            font-weight: 700;
            color: #64748b;
            letter-spacing: 0.5px;
        }}
        #map {{
            height: 580px;
            width: 100%;
            border-radius: 12px;
            z-index: 1;
        }}
        .nav-pills .nav-link {{
            color: #475569;
            font-weight: 600;
            border-radius: 8px;
            padding: 8px 16px;
        }}
        .nav-pills .nav-link.active {{
            background-color: #2563eb;
            color: #ffffff;
        }}
        .badge-dbscan {{
            background-color: #8b5cf6;
            color: white;
        }}
        .badge-kmeans {{
            background-color: #0ea5e9;
            color: white;
        }}
        .badge-noise {{
            background-color: #94a3b8;
            color: white;
        }}
        .legend-box {{
            padding: 10px;
            background: rgba(255,255,255,0.95);
            box-shadow: 0 0 15px rgba(0,0,0,0.2);
            border-radius: 8px;
            line-height: 22px;
            font-size: 12px;
        }}
        .legend-dot {{
            width: 12px;
            height: 12px;
            display: inline-block;
            border-radius: 50%;
            margin-right: 6px;
        }}
        .table-custom th {{
            background-color: #f8fafc;
            color: #475569;
            font-weight: 700;
            font-size: 0.85rem;
        }}
        .academic-quote {{
            border-left: 4px solid #f59e0b;
            background-color: #fffbeb;
            padding: 12px 16px;
            border-radius: 0 8px 8px 0;
            font-style: italic;
        }}
    </style>
</head>
<body>

    <!-- Header Navbar -->
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark py-3 px-4 shadow-sm">
        <div class="container-fluid">
            <a class="navbar-brand text-white" href="#">
                <i class="fa-solid fa-fire-flame-curved text-danger me-2"></i>
                KARHUTLA RIAU SPATIAL DASHBOARD (2016–2025)
            </a>
            <span class="badge bg-primary px-3 py-2 fs-7">
                <i class="fa-solid fa-graduation-cap me-1"></i> Proyek PBL ADSP: DBSCAN vs K-Means
            </span>
        </div>
    </nav>

    <!-- Main Container -->
    <div class="container-fluid py-4 px-4">

        <!-- Filter Controls Bar -->
        <div class="card p-3 mb-4">
            <div class="row align-items-center g-3">
                <div class="col-md-3">
                    <label class="form-label fw-bold small text-muted mb-1"><i class="fa-solid fa-calendar me-1"></i> FILTER TAHUN PENGAMATAN</label>
                    <select id="yearSelect" class="form-select fw-bold" onchange="updateDashboard()">
                        <option value="ALL">Semua Tahun (2016–2025) [23,206 Titik]</option>
                        <option value="2016">2016 (Pasca El Niño 2015) [2,334 Titik]</option>
                        <option value="2017">2017 (Tahun Normal) [729 Titik]</option>
                        <option value="2018">2018 (Tahun Sedang) [1,285 Titik]</option>
                        <option value="2019" selected>2019 (PUNCAK El Niño Ekstrem) [8,215 Titik]</option>
                        <option value="2020">2020 (Tahun Basah / La Niña) [537 Titik]</option>
                        <option value="2021">2021 (Tahun Basah / La Niña) [655 Titik]</option>
                        <option value="2022">2022 (Tahun Basah / La Niña) [498 Titik]</option>
                        <option value="2023">2023 (El Niño Kuat) [6,019 Titik]</option>
                        <option value="2024">2024 (Tahun Sedang) [1,571 Titik]</option>
                        <option value="2025">2025 (Tahun Pemantauan Terbaru) [1,363 Titik]</option>
                    </select>
                </div>
                <div class="col-md-3">
                    <label class="form-label fw-bold small text-muted mb-1"><i class="fa-solid fa-shapes me-1"></i> MODE VISUALISASI ALGORITMA</label>
                    <select id="algoSelect" class="form-select fw-bold" onchange="updateDashboard()">
                        <option value="DBSCAN">DBSCAN (Kepadatan & Toleransi Noise)</option>
                        <option value="KMEANS">K-Means (Centroid & Partisi Sferis)</option>
                    </select>
                </div>
                <div class="col-md-3">
                    <label class="form-label fw-bold small text-muted mb-1"><i class="fa-solid fa-map-location-dot me-1"></i> FILTER KABUPATEN/KOTA</label>
                    <select id="kabSelect" class="form-select fw-bold" onchange="updateDashboard()">
                        <option value="ALL">Seluruh Kabupaten/Kota Riau (12 Wilayah)</option>
                        <option value="Bengkalis">Bengkalis (Kawasan Gambut Terpadat)</option>
                        <option value="Pelalawan">Pelalawan</option>
                        <option value="Rokan Hilir">Rokan Hilir</option>
                        <option value="Siak">Siak</option>
                        <option value="Kota Dumai">Kota Dumai</option>
                        <option value="Indragiri Hilir">Indragiri Hilir</option>
                        <option value="Kepulauan Meranti">Kepulauan Meranti</option>
                        <option value="Kampar">Kampar</option>
                        <option value="Rokan Hulu">Rokan Hulu</option>
                        <option value="Indragiri Hulu">Indragiri Hulu</option>
                        <option value="Kuantan Singingi">Kuantan Singingi</option>
                        <option value="Kota Pekanbaru">Kota Pekanbaru</option>
                    </select>
                </div>
                <div class="col-md-3 text-end pt-3">
                    <button class="btn btn-outline-primary fw-bold" onclick="resetFilters()">
                        <i class="fa-solid fa-rotate-left me-1"></i> Reset Filter
                    </button>
                    <button class="btn btn-danger fw-bold ms-1" onclick="focusHotspotPeak()">
                        <i class="fa-solid fa-bullseye me-1"></i> Zoom Episentrum
                    </button>
                </div>
            </div>
        </div>

        <!-- KPI Summary Cards Row -->
        <div class="row g-3 mb-4">
            <div class="col-md-2">
                <div class="card kpi-card p-3 h-100" style="border-left-color: #ef4444;">
                    <div class="kpi-label">Total Hotspot Filter</div>
                    <div class="kpi-val" id="kpiHotspots">8,215</div>
                    <small class="text-muted"><i class="fa-solid fa-satellite me-1"></i>Confidence > 30%</small>
                </div>
            </div>
            <div class="col-md-2">
                <div class="card kpi-card p-3 h-100" style="border-left-color: #3b82f6;">
                    <div class="kpi-label">Klaster Terbentuk</div>
                    <div class="kpi-val" id="kpiClusters">14 Klaster</div>
                    <small class="text-muted" id="kpiClusterSub">DBSCAN (ε=0.10, MinPts=11)</small>
                </div>
            </div>
            <div class="col-md-2">
                <div class="card kpi-card p-3 h-100" style="border-left-color: #8b5cf6;">
                    <div class="kpi-label">Titik Noise (Outlier)</div>
                    <div class="kpi-val" id="kpiNoise">240 Titik</div>
                    <small class="text-muted" id="kpiNoisePct">2.92% Terisolasi</small>
                </div>
            </div>
            <div class="col-md-2">
                <div class="card kpi-card p-3 h-100" style="border-left-color: #10b981;">
                    <div class="kpi-label">Silhouette Score (SC)</div>
                    <div class="kpi-val" id="kpiSC">0.320</div>
                    <small class="text-muted">Kekompakan & Separasi</small>
                </div>
            </div>
            <div class="col-md-2">
                <div class="card kpi-card p-3 h-100" style="border-left-color: #f59e0b;">
                    <div class="kpi-label">Davies-Bouldin (DBI)</div>
                    <div class="kpi-val" id="kpiDBI">0.803</div>
                    <small class="text-muted">Makin kecil makin baik</small>
                </div>
            </div>
            <div class="col-md-2">
                <div class="card kpi-card p-3 h-100" style="border-left-color: #06b6d4;">
                    <div class="kpi-label">Episentrum Tertinggi</div>
                    <div class="kpi-val" style="font-size: 1.25rem; padding-top: 6px;">Bengkalis</div>
                    <small class="text-muted">Dominan ~26% Sebaran</small>
                </div>
            </div>
        </div>

        <!-- Main Workspace Tabs -->
        <div class="card p-4">
            <ul class="nav nav-pills mb-3" id="pills-tab" role="tablist">
                <li class="nav-item">
                    <button class="nav-link active" id="pills-map-tab" data-bs-toggle="pill" data-bs-target="#pills-map">
                        <i class="fa-solid fa-map me-1"></i> Peta Spasial Interaktif
                    </button>
                </li>
                <li class="nav-item">
                    <button class="nav-link" id="pills-chart-tab" data-bs-toggle="pill" data-bs-target="#pills-chart">
                        <i class="fa-solid fa-chart-column me-1"></i> Grafik Analisis & Evaluasi
                    </button>
                </li>
                <li class="nav-item">
                    <button class="nav-link" id="pills-table-tab" data-bs-toggle="pill" data-bs-target="#pills-table">
                        <i class="fa-solid fa-table-list me-1"></i> Rekapitulasi Multitahun (2016–2025)
                    </button>
                </li>
                <li class="nav-item">
                    <button class="nav-link" id="pills-interp-tab" data-bs-toggle="pill" data-bs-target="#pills-interp">
                        <i class="fa-solid fa-book-open-reader me-1"></i> Interpretasi Ilmiah & Rekomendasi
                    </button>
                </li>
            </ul>

            <div class="tab-content" id="pills-tabContent">
                
                <!-- Tab 1: Peta Spasial -->
                <div class="tab-pane fade show active" id="pills-map">
                    <div class="row">
                        <div class="col-lg-9">
                            <div id="map"></div>
                        </div>
                        <div class="col-lg-3">
                            <div class="card bg-light p-3 h-100 border">
                                <h6 class="fw-bold mb-3"><i class="fa-solid fa-circle-info text-primary me-2"></i>Informasi Layer & Klaster</h6>
                                <div id="layerDescription" class="small mb-3">
                                    Menampilkan hasil pengelompokan <b>DBSCAN</b>. Titik berwarna adalah anggota klaster spasial padat, sedangkan titik abu-abu adalah <b>Noise</b> (titik terisolasi non-karhutla masif).
                                </div>
                                
                                <h6 class="fw-bold small text-muted mb-2">LEGENDA SIMBOLOGI:</h6>
                                <div class="mb-2"><span class="legend-dot" style="background: #e74c3c;"></span> <span class="small fw-bold">Klaster Dominan (Episentrum)</span></div>
                                <div class="mb-2"><span class="legend-dot" style="background: #3498db;"></span> <span class="small fw-bold">Klaster Sekunder</span></div>
                                <div class="mb-2"><span class="legend-dot" style="background: #2ecc71;"></span> <span class="small fw-bold">Klaster Pesisir</span></div>
                                <div class="mb-2"><span class="legend-dot" style="background: #f39c12;"></span> <span class="small fw-bold">Klaster Pedalaman</span></div>
                                <div class="mb-3"><span class="legend-dot" style="background: #95a5a6;"></span> <span class="small fw-bold">Noise / Outlier (-1)</span></div>

                                <div class="academic-quote small mt-auto">
                                    "DBSCAN unggul membedakan kebakaran masif terorganisir pada kubah gambut dari titik api insidental pembukaan lahan sporadis."
                                    <div class="fw-bold text-end mt-1 text-muted" style="font-size: 10px;">— Fauziah et al., 2026</div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Tab 2: Grafik Analisis -->
                <div class="tab-pane fade" id="pills-chart">
                    <div class="row g-4">
                        <div class="col-md-6">
                            <div class="card p-3 border">
                                <h6 class="fw-bold"><i class="fa-solid fa-chart-line text-danger me-2"></i>Tren Hotspot Multi-Tahun (El Niño vs La Niña)</h6>
                                <canvas id="chartYearly" height="220"></canvas>
                            </div>
                        </div>
                        <div class="col-md-6">
                            <div class="card p-3 border">
                                <h6 class="fw-bold"><i class="fa-solid fa-chart-pie text-primary me-2"></i>Sebaran Titik Panas per Kabupaten/Kota di Riau</h6>
                                <canvas id="chartKab" height="220"></canvas>
                            </div>
                        </div>
                        <div class="col-md-6">
                            <div class="card p-3 border">
                                <h6 class="fw-bold"><i class="fa-solid fa-scale-balanced text-success me-2"></i>Perbandingan Davies-Bouldin Index (Makin Kecil Makin Baik)</h6>
                                <canvas id="chartDBI" height="220"></canvas>
                            </div>
                        </div>
                        <div class="col-md-6">
                            <div class="card p-3 border">
                                <h6 class="fw-bold"><i class="fa-solid fa-filter text-purple me-2"></i>Kemampuan Pemisahan Noise Titik Panas DBSCAN per Tahun</h6>
                                <canvas id="chartNoise" height="220"></canvas>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Tab 3: Tabel Rekapitulasi Multitahun -->
                <div class="tab-pane fade" id="pills-table">
                    <h5 class="fw-bold mb-3"><i class="fa-solid fa-table-list text-primary me-2"></i>Tabel Evaluasi Kuantitatif K-Means vs DBSCAN (2016–2025)</h5>
                    <div class="table-responsive">
                        <table class="table table-hover table-bordered table-custom align-middle">
                            <thead>
                                <tr class="text-center">
                                    <th>Tahun</th>
                                    <th>Volume Titik</th>
                                    <th>K-Means (k)</th>
                                    <th>K-Means SC</th>
                                    <th>K-Means DBI</th>
                                    <th>DBSCAN (ε)</th>
                                    <th>DBSCAN (MinPts)</th>
                                    <th>DBSCAN Klaster</th>
                                    <th>DBSCAN Noise</th>
                                    <th>DBSCAN SC</th>
                                    <th>DBSCAN DBI</th>
                                </tr>
                            </thead>
                            <tbody id="multiTableBody">
                                <!-- Populated dynamically by JS -->
                            </tbody>
                        </table>
                    </div>
                </div>

                <!-- Tab 4: Interpretasi Ilmiah & Rekomendasi -->
                <div class="tab-pane fade" id="pills-interp">
                    <div class="row g-4">
                        <div class="col-md-6">
                            <div class="card p-4 border h-100">
                                <h5 class="fw-bold text-primary mb-3"><i class="fa-solid fa-microscope me-2"></i>1. Perbandingan Paradigma: K-Means vs DBSCAN</h5>
                                <p class="text-muted" style="text-align: justify; line-height: 1.7;">
                                    <b>K-Means</b> mengasumsikan klaster berbentuk bola sferis/konveks dengan ukuran seragam. Pada kasus kebakaran hutan dan lahan (karhutla), bentuk persebaran api di lapangan bersifat memanjang tak beraturan mengikuti arah angin, kanal drainase gambut, dan batas konsesi. Kelemahan fatal K-Means adalah <b>ketidakmampuannya mendeteksi noise</b>, sehingga titik api tunggal di pedalaman terpencil dipaksa masuk ke dalam klaster besar dan menggeser pusat centroid.
                                </p>
                                <p class="text-muted" style="text-align: justify; line-height: 1.7;">
                                    Sebaliknya, <b>DBSCAN</b> bekerja berbasis konektivitas kepadatan (*density-connected*), mampu mendeteksi klaster berbentuk sembarang (*arbitrary shapes*), dan secara elegan melabeli <b>2.5% – 7.5% titik sebagai noise</b>. Hal ini memberikan gambaran spasial yang jauh lebih realistis bagi tim penanggulangan karhutla di lapangan.
                                </p>
                            </div>
                        </div>

                        <div class="col-md-6">
                            <div class="card p-4 border h-100">
                                <h5 class="fw-bold text-danger mb-3"><i class="fa-solid fa-mountain-sun me-2"></i>2. Geografi Spasial: Dominasi Gambut di Pesisir Riau</h5>
                                <p class="text-muted" style="text-align: justify; line-height: 1.7;">
                                    Analisis multi-tahun secara konsisten menempatkan <b>Kabupaten Bengkalis, Pelalawan, Rokan Hilir, Siak, dan Kota Dumai</b> sebagai klaster terpadat yang menyumbang lebih dari <b>80% total titik panas</b> di Provinsi Riau.
                                </p>
                                <p class="text-muted" style="text-align: justify; line-height: 1.7;">
                                    Hal ini berkorelasi langsung dengan letak kawasan hidrologis gambut dalam (*deep peat dome*) di pesisir timur Pulau Sumatera. Lahan gambut yang terdegradasi dan terkanalisasi memiliki muka air tanah yang sangat rendah saat musim kemarau, memicu pembakaran di bawah permukaan (*subsurface smoldering fires*) yang sangat sulit dipadamkan dan berulang setiap siklus El Niño (seperti 2016, 2019, dan 2023).
                                </p>
                            </div>
                        </div>

                        <div class="col-md-12">
                            <div class="card p-4 border bg-white">
                                <h5 class="fw-bold text-success mb-3"><i class="fa-solid fa-shield-halved me-2"></i>3. Implikasi Kebijakan Mitigasi & Peringatan Dini (BPBD & Manggala Agni)</h5>
                                <div class="row g-3">
                                    <div class="col-md-4">
                                        <div class="p-3 bg-light rounded border">
                                            <h6 class="fw-bold text-dark"><i class="fa-solid fa-helicopter text-primary me-2"></i>Alokasi Patroli & Water Bombing</h6>
                                            <p class="small text-muted mb-0">Prioritaskan pangkalan helikopter patroli udara dan *water bombing* di Bengkalis dan Dumai karena konsistensi pembentukan klaster terpadat lintas dekade.</p>
                                        </div>
                                    </div>
                                    <div class="col-md-4">
                                        <div class="p-3 bg-light rounded border">
                                            <h6 class="fw-bold text-dark"><i class="fa-solid fa-sliders text-warning me-2"></i>Sistem Penentuan Parameter Adaptif</h6>
                                            <p class="small text-muted mb-0">Pada tahun El Niño kering volume tinggi, gunakan MinPts 11–13 dengan ε=0.10. Pada tahun La Niña volume rendah, gunakan MinPts 3–5 dengan ε=0.12 agar klaster kecil tetap terdeteksi dini.</p>
                                        </div>
                                    </div>
                                    <div class="col-md-4">
                                        <div class="p-3 bg-light rounded border">
                                            <h6 class="fw-bold text-dark"><i class="fa-solid fa-water text-info me-2"></i>Restorasi Hidrologis Kubah Gambut</h6>
                                            <p class="small text-muted mb-0">Intervensi permanen wajib dilakukan melalui sekat kanal (*canal blocking*) untuk membasahi kembali kubah gambut di klaster dominan sebelum musim kering tiba.</p>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>

                    </div>
                </div>

            </div>
        </div>

        <!-- Footer -->
        <footer class="text-center py-4 text-muted small">
            <div>Project-Based Learning (PBL) Matakuliah <b>Analisis Data Spasial (ADSP)</b> &copy; 2026</div>
            <div>Institut Teknologi Sumatera (ITERA) | Data Source: NASA FIRMS (MODIS Terra/Aqua) & BIG Batas Wilayah</div>
        </footer>

    </div>

    <!-- JavaScript Libraries -->
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>

    <!-- Data Injection -->
    <script>
        const KAB_GEOJSON = {json.dumps(kab_geojson)};
        const HOTSPOT_POINTS = {json.dumps(points_list)};
        const MULTI_STATS = {json.dumps(multi_stats)};
        const YEARLY_COUNTS = {json.dumps(yearly_counts)};
        const KAB_COUNTS = {json.dumps(kab_counts)};
    </script>

    <!-- Dashboard Logic Script -->
    <script>
        let map;
        let regencyLayer;
        let pointsLayerGroup;
        let chartYearlyInstance, chartKabInstance, chartDBIInstance, chartNoiseInstance;

        // Cluster colors palette
        const clusterColors = [
            '#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6', 
            '#1abc9c', '#d35400', '#c0392b', '#2980b9', '#27ae60', 
            '#e67e22', '#8e44ad', '#16a085', '#7f8c8d'
        ];

        document.addEventListener('DOMContentLoaded', function() {{
            initMap();
            initCharts();
            populateTable();
            updateDashboard();
        }});

        function initMap() {{
            // Centered on Riau Province
            map = L.map('map').setView([0.5071, 101.4478], 8);

            // OpenStreetMap base tile
            const osm = L.tileLayer('https://{{s}}.basemaps.cartocdn.com/rastertiles/voyager/{{z}}/{{x}}/{{y}}{{r}}.png', {{
                maxZoom: 18,
                attribution: '&copy; OpenStreetMap contributors & CARTO'
            }}).addTo(map);

            const satellite = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{{z}}/{{y}}/{{x}}', {{
                maxZoom: 18,
                attribution: 'Tiles &copy; Esri'
            }});

            const baseMaps = {{
                "Peta Dasar Voyager": osm,
                "Citra Satelit Esri": satellite
            }};
            L.control.layers(baseMaps).addTo(map);

            // Add Regency Boundary Polygons
            regencyLayer = L.geoJSON(KAB_GEOJSON, {{
                style: function(feature) {{
                    return {{
                        color: "#334155",
                        weight: 1.5,
                        opacity: 0.8,
                        fillColor: "#e2e8f0",
                        fillOpacity: 0.15
                    }};
                }},
                onEachFeature: function(feature, layer) {{
                    layer.bindTooltip(feature.properties.name, {{
                        permanent: false,
                        direction: "center",
                        className: "fw-bold small"
                    }});
                }}
            }}).addTo(map);

            pointsLayerGroup = L.layerGroup().addTo(map);
        }}

        function updateDashboard() {{
            const selectedYear = document.getElementById('yearSelect').value;
            const selectedAlgo = document.getElementById('algoSelect').value;
            const selectedKab = document.getElementById('kabSelect').value;

            // Filter points
            const filteredPoints = HOTSPOT_POINTS.filter(p => {{
                const matchYear = (selectedYear === 'ALL') || (p[2] == selectedYear);
                const matchKab = (selectedKab === 'ALL') || (p[4] === selectedKab);
                return matchYear && matchKab;
            }});

            // Update KPI
            document.getElementById('kpiHotspots').innerText = filteredPoints.length.toLocaleString();
            
            // Stats lookup from table
            let statRow = MULTI_STATS.find(s => s.Tahun == selectedYear);
            if (!statRow) statRow = MULTI_STATS[3]; // default 2019

            if (selectedAlgo === 'DBSCAN') {{
                document.getElementById('kpiClusters').innerText = (statRow.DBSCAN_Clusters || 12) + " Klaster";
                document.getElementById('kpiClusterSub').innerText = `DBSCAN (ε=${{statRow.DBSCAN_eps}}, MinPts=${{statRow.DBSCAN_MinPts}})`;
                document.getElementById('kpiNoise').innerText = (statRow.DBSCAN_Noise || 240) + " Titik";
                document.getElementById('kpiNoisePct').innerText = `${{((statRow.DBSCAN_Noise/statRow.Jumlah_Titik)*100).toFixed(2)}}% Terisolasi`;
                document.getElementById('kpiSC').innerText = statRow.DBSCAN_SC || "0.320";
                document.getElementById('kpiDBI').innerText = statRow.DBSCAN_DBI || "0.803";
                document.getElementById('layerDescription').innerHTML = "Menampilkan hasil pengelompokan <b>DBSCAN</b>. Titik berwarna adalah anggota klaster spasial padat, sedangkan titik abu-abu adalah <b>Noise (-1)</b>.";
            }} else {{
                document.getElementById('kpiClusters').innerText = (statRow.KMeans_k || 4) + " Klaster";
                document.getElementById('kpiClusterSub').innerText = `K-Means (k=${{statRow.KMeans_k}}, Partisi Sferis)`;
                document.getElementById('kpiNoise').innerText = "0 Titik";
                document.getElementById('kpiNoisePct').innerText = "Tidak Memiliki Toleransi Noise";
                document.getElementById('kpiSC').innerText = statRow.KMeans_SC || "0.488";
                document.getElementById('kpiDBI').innerText = statRow.KMeans_DBI || "0.766";
                document.getElementById('layerDescription').innerHTML = "Menampilkan hasil pengelompokan <b>K-Means</b>. Seluruh titik tanpa terkecuali dipartisi ke dalam $k$ klaster berbasis centroid.";
            }}

            // Render Points on Map
            pointsLayerGroup.clearLayers();

            filteredPoints.forEach(p => {{
                const lat = p[0];
                const lon = p[1];
                const yr = p[2];
                const conf = p[3];
                const kab = p[4];
                const kmClust = p[5];
                const dbClust = p[6];
                const date = p[7];

                let fillColor = "#7f8c8d";
                let radius = 4;
                let stroke = true;

                if (selectedAlgo === 'DBSCAN') {{
                    if (dbClust === -1) {{
                        fillColor = "#95a5a6"; // Noise (Gray)
                        radius = 2.5;
                        stroke = false;
                    }} else {{
                        fillColor = clusterColors[dbClust % clusterColors.length];
                        radius = 4.5;
                    }}
                }} else {{
                    fillColor = clusterColors[kmClust % clusterColors.length];
                    radius = 4.5;
                }}

                const circleMarker = L.circleMarker([lat, lon], {{
                    radius: radius,
                    fillColor: fillColor,
                    color: "#ffffff",
                    weight: stroke ? 0.7 : 0,
                    opacity: 0.9,
                    fillOpacity: 0.75
                }});

                circleMarker.bindPopup(`
                    <div style="font-family: sans-serif; font-size: 12px; line-height: 1.5;">
                        <b style="color: #c0392b;">🔥 TITIK PANAS (MODIS)</b><hr style="margin: 4px 0;">
                        <b>Tanggal:</b> ${{date}}<br>
                        <b>Wilayah:</b> ${{kab}}<br>
                        <b>Confidence:</b> ${{conf}}%<br>
                        <b>Klaster DBSCAN:</b> ${{dbClust === -1 ? '<span class="badge bg-secondary">Noise / Outlier</span>' : '<span class="badge bg-primary">Klaster ' + dbClust + '</span>'}}<br>
                        <b>Klaster K-Means:</b> <span class="badge bg-info text-dark">Klaster ${{kmClust}}</span><br>
                        <b>Koordinat:</b> ${{lat.toFixed(4)}}, ${{lon.toFixed(4)}}
                    </div>
                `);

                pointsLayerGroup.addLayer(circleMarker);
            }});
        }}

        function focusHotspotPeak() {{
            // Focus on Bengkalis/Dumai peatland area
            map.flyTo([1.45, 101.8], 9, {{ duration: 1.5 }});
        }}

        function resetFilters() {{
            document.getElementById('yearSelect').value = '2019';
            document.getElementById('algoSelect').value = 'DBSCAN';
            document.getElementById('kabSelect').value = 'ALL';
            map.setView([0.5071, 101.4478], 8);
            updateDashboard();
        }}

        function initCharts() {{
            // Chart 1: Yearly
            const ctx1 = document.getElementById('chartYearly').getContext('2d');
            chartYearlyInstance = new Chart(ctx1, {{
                type: 'bar',
                data: {{
                    labels: Object.keys(YEARLY_COUNTS),
                    datasets: [{{
                        label: 'Total Hotspot Valid',
                        data: Object.values(YEARLY_COUNTS),
                        backgroundColor: Object.keys(YEARLY_COUNTS).map(y => (y == '2016' || y == '2019' || y == '2023') ? '#ef4444' : '#3b82f6'),
                        borderRadius: 6
                    }}]
                }},
                options: {{
                    responsive: true,
                    plugins: {{
                        legend: {{ display: false }},
                        tooltip: {{
                            callbacks: {{
                                afterLabel: function(ctx) {{
                                    const y = ctx.label;
                                    if (y == '2019' || y == '2023') return 'Puncak Anomali El Niño Kering';
                                    if (y == '2020' || y == '2021' || y == '2022') return 'Periode Basah La Niña';
                                    return '';
                                }}
                            }}
                        }}
                    }}
                }}
            }});

            // Chart 2: Regency
            const ctx2 = document.getElementById('chartKab').getContext('2d');
            chartKabInstance = new Chart(ctx2, {{
                type: 'bar',
                data: {{
                    labels: Object.keys(KAB_COUNTS).slice(0, 7),
                    datasets: [{{
                        label: 'Jumlah Titik Panas',
                        data: Object.values(KAB_COUNTS).slice(0, 7),
                        backgroundColor: '#8b5cf6',
                        borderRadius: 6
                    }}]
                }},
                options: {{
                    indexAxis: 'y',
                    responsive: true,
                    plugins: {{ legend: {{ display: false }} }}
                }}
            }});

            // Chart 3: DBI
            const ctx3 = document.getElementById('chartDBI').getContext('2d');
            chartDBIInstance = new Chart(ctx3, {{
                type: 'line',
                data: {{
                    labels: MULTI_STATS.map(s => s.Tahun),
                    datasets: [
                        {{
                            label: 'K-Means DBI',
                            data: MULTI_STATS.map(s => s.KMeans_DBI),
                            borderColor: '#0ea5e9',
                            backgroundColor: '#0ea5e9',
                            tension: 0.2
                        }},
                        {{
                            label: 'DBSCAN DBI',
                            data: MULTI_STATS.map(s => s.DBSCAN_DBI),
                            borderColor: '#8b5cf6',
                            backgroundColor: '#8b5cf6',
                            tension: 0.2
                        }}
                    ]
                }},
                options: {{
                    responsive: true,
                    scales: {{ y: {{ min: 0.4, max: 1.0 }} }}
                }}
            }});

            // Chart 4: Noise
            const ctx4 = document.getElementById('chartNoise').getContext('2d');
            chartNoiseInstance = new Chart(ctx4, {{
                type: 'bar',
                data: {{
                    labels: MULTI_STATS.map(s => s.Tahun),
                    datasets: [{{
                        label: 'Titik Noise Terisolasi (DBSCAN)',
                        data: MULTI_STATS.map(s => s.DBSCAN_Noise),
                        backgroundColor: '#f59e0b',
                        borderRadius: 6
                    }}]
                }},
                options: {{
                    responsive: true,
                    plugins: {{ legend: {{ display: false }} }}
                }}
            }});
        }}

        function populateTable() {{
            const tbody = document.getElementById('multiTableBody');
            tbody.innerHTML = '';
            MULTI_STATS.forEach(s => {{
                const tr = document.createElement('tr');
                tr.className = 'text-center';
                tr.innerHTML = `
                    <td class="fw-bold">${{s.Tahun}}</td>
                    <td><span class="badge bg-light text-dark border">${{s.Jumlah_Titik.toLocaleString()}}</span></td>
                    <td>${{s.KMeans_k}}</td>
                    <td>${{s.KMeans_SC}}</td>
                    <td>${{s.KMeans_DBI}}</td>
                    <td>${{s.DBSCAN_eps}}</td>
                    <td>${{s.DBSCAN_MinPts}}</td>
                    <td><span class="badge bg-primary">${{s.DBSCAN_Clusters}}</span></td>
                    <td><span class="badge bg-secondary">${{s.DBSCAN_Noise}} (${{((s.DBSCAN_Noise/s.Jumlah_Titik)*100).toFixed(1)}}%)</span></td>
                    <td class="fw-bold text-success">${{s.DBSCAN_SC}}</td>
                    <td class="fw-bold text-primary">${{s.DBSCAN_DBI}}</td>
                `;
                tbody.appendChild(tr);
            }});
        }}
    </script>
</body>
</html>
'''

with open("dashboard_karhutla_riau.html", "w", encoding="utf-8") as f:
    f.write(html_content)

print("dashboard_karhutla_riau.html created successfully!")
