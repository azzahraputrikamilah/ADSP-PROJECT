@echo off
chcp 65001 > nul
title Menyiapkan Environment Proyek ADSP Karhutla Riau

echo ==============================================================================
echo   MENYIAPKAN ENVIRONMENT PYTHON (VIRTUAL ENVIRONMENT)
echo   Proyek ADSP: Clustering Hotspot Riau 2016-2025 (K-Means vs DBSCAN)
echo ==============================================================================
echo.

:: 1. Cek ketersediaan Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python tidak terdeteksi di sistem PATH!
    echo Silakan install Python 3.10+ terlebih dahulu dan centang 'Add Python to PATH'.
    pause
    exit /b 1
)

echo [1/4] Memeriksa virtual environment (venv)...
if not exist "venv" (
    echo       Membuat folder virtual environment baru 'venv'...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo [ERROR] Gagal membuat venv. Pastikan modul venv terpasang.
        pause
        exit /b 1
    )
    echo       Virtual environment berhasil dibuat.
) else (
    echo       Folder 'venv' sudah ada. Menggunakan venv yang tersedia.
)

echo.
echo [2/4] Mengaktifkan virtual environment...
call venv\Scripts\activate.bat

echo.
echo [3/4] Meng-upgrade pip dan menginstall library dari requirements.txt...
python -m pip install --upgrade pip
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo.
    echo [PERINGATAN] Ada library yang gagal diunduh via pip.
    echo Jika geopandas terkendala di Windows, Anda juga bisa menggunakan Conda:
    echo 'conda env create -f environment.yml'
)

echo.
echo [4/4] Mendaftarkan kernel Jupyter Notebook...
python -m ipykernel install --user --name=adsp_karhutla --display-name="Python (ADSP Karhutla)"

echo.
echo ==============================================================================
echo   PENYIAPAN SELESAI!
echo   Untuk menjalankan notebook, cukup klik dua kali berkas: 'run_jupyter.bat'
echo   Untuk membuka dashboard interaktif, klik dua kali: 'open_dashboard.bat'
echo ==============================================================================
pause
