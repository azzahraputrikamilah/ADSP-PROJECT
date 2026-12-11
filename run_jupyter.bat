@echo off
chcp 65001 > nul
title Menjalankan Jupyter Notebook - ADSP Karhutla Riau (adsp-tubes)

echo ==============================================================================
echo   MEMULAI JUPYTER NOTEBOOK (adsp-tubes)
echo ==============================================================================
echo.

if exist "adsp-tubes\Scripts\activate.bat" (
    echo Mengaktifkan environment adsp-tubes...
    call adsp-tubes\Scripts\activate.bat
) else if exist "venv\Scripts\activate.bat" (
    echo Mengaktifkan environment venv...
    call venv\Scripts\activate.bat
)

echo Membuka Jupyter Notebook di browser Anda...
jupyter notebook --NotebookApp.token='' --NotebookApp.password=''
pause
