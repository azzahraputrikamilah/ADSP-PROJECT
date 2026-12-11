"""
Script Akuisisi Data Titik Panas (Hotspot) via Google Earth Engine (GEE)
Proyek Analisis Data Spasial: Perbandingan K-Means dan DBSCAN di Provinsi Riau (2016-2025)
"""

import os
import json
import pandas as pd
import geopandas as gpd

def init_gee(project_id=None):
    import ee
    try:
        ee.Initialize(project=project_id)
        print("Earth Engine berhasil diinisialisasi.")
        return True
    except Exception as e:
        print("Inisialisasi GEE gagal. Jalankan 'ee.Authenticate()' terlebih dahulu:", e)
        return False

def load_riau_roi():
    geojson_path = "batas_provinsi_riau.geojson"
    if not os.path.exists(geojson_path):
        raise FileNotFoundError(f"{geojson_path} tidak ditemukan.")
    gdf = gpd.read_file(geojson_path)
    geom_json = gdf.geometry.iloc[0].__geo_interface__
    import ee
    return ee.Geometry(geom_json)

def main():
    print("=== PENGUNDUHAN DATA HOTSPOT RIAU 2016-2025 VIA GEE ===")
    PROJECT_ID = input("Masukkan GEE Project ID Anda (atau tekan Enter jika default): ").strip()
    if not PROJECT_ID:
        PROJECT_ID = None
    
    if init_gee(PROJECT_ID):
        roi = load_riau_roi()
        print("Region of Interest (ROI) Provinsi Riau berhasil disiapkan.")
        print("Siap melakukan ekstraksi data ImageCollection 'FIRMS'.")
    else:
        print("\nJika belum memiliki akses GEE langsung, dataset simulasi/raw telah tersedia:")
        print("-> data_hotspot_riau_raw_2016_2025.csv")

if __name__ == "__main__":
    main()
