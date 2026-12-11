# Daftar Pustaka (APA 7) dan Matriks Penelitian Terdahulu

Berkas ini mendokumentasikan seluruh rujukan literatur yang disitasi pada laporan akhir proyek ([Laporan_PBL_ADSP_Kelompok_1_RA.pdf](./Laporan_PBL_ADSP_Kelompok_1_RA.pdf)). Berkas PDF artikel jurnal di folder lokal `referensi/` dikecualikan dari pelacakan Git melalui `.gitignore` untuk menjaga efisiensi ukuran repositori dan kepatuhan hak cipta, sementara metadata sitasi lengkap beserta tautan DOI tercantum di bawah ini.

---

## Ringkasan Penelitian Terdahulu yang Relevan (Tabel 2.1 Laporan)

| Peneliti (Tahun) | Wilayah & Data | Metode | Temuan Utama & Evaluasi |
| :--- | :--- | :--- | :--- |
| El Faraouk et al. (2023) | Riau (2015–2022), MODIS | ST-DBSCAN (`Eps1=0,7; Eps2=2; MinPts=2`) | Teridentifikasi pola *Regular*, *Tracks*, *Irregular*, dan *Stationary*. |
| Muhima et al. (2023) | Riau (2021, 3.244 data) | GAP K-Means vs K-Means (`k=5`) | K-Means standar `SC=0,430`, `DBI=0,804`; GAP mempercepat konvergensi. |
| Utami et al. (2023) | Kubu Raya (2017–2022) | DBSCAN (`ε=10, MinPts=5`) | Klaster LST–NBR mencapai `SC` hingga `0,876` (*strong structure*). |
| Otafyani & Ramadhani (2024) | Pontianak & Mempawah | K-Means (`k=2`) | Evaluasi DBI menempatkan `k=2` terbaik (`DBI=0,528`). |
| Aziz (2025) | Riau (2019, 9.484 data) | DBSCAN (`ε=1,5, MinPts=6`) | Terbentuk 4 klaster pada data terstandarisasi; `SC` tertinggi `0,846`. |
| Lay et al. (2025) | Jawa Barat (2015–2024) | K-Means (`k=2`) vs DBSCAN | K-Means `SC` lebih tinggi (`0,502` vs `0,468`) namun ada `SC` negatif lokal. |
| Fauziah et al. (2026) | Sumsel (2019–2023, 17.353) | DBSCAN adaptif (*k-distance*) | `SC=0,296–0,670`; `DBI=0,273–0,595`; dominan di gambut OKI. |
| Nas et al. (2026) | Riau (2020–2024, 840 data) | DBSCAN + SIG | Rata-rata `SC=0,683`, 57 *noise*; pusat di Bengkalis, Rohil, Dumai. |

---

## Daftar Pustaka Lengkap (Gaya Sitasi APA Edisi ke-7)

1. Aziz, S. (2025). Implementasi DBSCAN untuk pengendalian karhutla di Provinsi Riau. *JEKIN - Jurnal Teknik Informatika*, *5*(2), 500–507. https://doi.org/10.58794/jekin.v5i2.1365
2. Davies, D. L., & Bouldin, D. W. (1979). A cluster separation measure. *IEEE Transactions on Pattern Analysis and Machine Intelligence*, *PAMI-1*(2), 224–227. https://doi.org/10.1109/TPAMI.1979.4766909
3. El Faraouk, K., Witriyono, H., Deslianti, D., & Veronika, N. D. M. (2023). Implementasi algoritma ST-DBSCAN pada titik api kebakaran hutan Provinsi Riau (2015–2022). *Jurnal Komputer, Informasi dan Teknologi (KOMITEK)*, *3*(1), 97–104. https://doi.org/10.53697/jkomitek.v3i1.1191
4. Ester, M., Kriegel, H.-P., Sander, J., & Xu, X. (1996). A density-based algorithm for discovering clusters in large spatial databases with noise. Dalam *Proceedings of the Second International Conference on Knowledge Discovery and Data Mining (KDD-96)* (hlm. 226–231). AAAI Press.
5. Fauziah, N. F., Irawati, F. D., & Hasibuan, M. (2026). Pengelompokan titik panas menggunakan algoritma DBSCAN di Provinsi Sumatera Selatan. *Journal of Artificial Intelligence and Technology Information (JAITI)*, *4*(2), 300–313. https://doi.org/10.58602/jaiti.v4i2.269
6. Firman, M. F. Z., Taufiq, A. A., Andayani, D. D., Surianto, D. F., & Suhardi, I. (2026). Spatio-temporal clustering of land fire hotspots using HDBSCAN with Haversine distance and temporal proximity for pattern analysis in Sulawesi. *Jurnal Teknik Informatika (JUTIF)*, *7*(5), 4840–4852. https://doi.org/10.52436/1.jutif.2026.7.5.5765
7. Gao, X., Wang, T., & Xie, K. (2025). Density-based spatial clustering of vegetation fire points based on genetic optimization of threshold values. *Fire*, *8*(11), 431. https://doi.org/10.3390/fire8110431
8. Hidayati, R., Zubair, A., Pratama, A. H., & Indana, L. (2021). Analisis Silhouette Coefficient pada 6 perhitungan jarak K-Means clustering. *Techno.Com*, *20*(2), 186–197. https://doi.org/10.33633/tc.v20i2.4556
9. Lay, N. K., Arisandi, D., & Christanto, H. J. (2025). Analisa perbandingan algoritma K-Means dan DBSCAN untuk klastering wilayah rawan bencana. *Building of Informatics, Technology and Science (BITS)*, *7*(3), 1875–1886. https://doi.org/10.47065/bits.v7i3.8727
10. Lukman, Y., Sitanggang, I. S., & Hardhienata, M. K. D. (2025). Analisis spasial-temporal titik panas dan PM2.5 di Riau, Jambi, dan Sumatera Selatan. *JIKA (Jurnal Ilmu Komputer dan Agri-Informatika)*, *12*(2), 212–227. https://doi.org/10.29244/jika.12.2.212-227
11. Muhima, R. R., Kurniawan, M., Wardhana, S. R., Yudhana, A., Sunardi, & Adhimukti, M. (2023). An improved clustering based on K-means for hotspots data. *Indonesian Journal of Electrical Engineering and Computer Science (IJEECS)*, *31*(2), 1109–1117. https://doi.org/10.11591/ijeecs.v31.i2.pp1109-1117
12. Nas, C., Ilahi, K. F., & Nugraha, B. S. D. (2026). Integrasi algoritma DBSCAN dengan sistem informasi geografis untuk mengidentifikasi cluster wilayah rawan kebakaran Provinsi Riau. *Jurnal Ilmu Komputer dan Sistem Informasi (JIRSI)*, *5*(2), 359–374. https://doi.org/10.70340/jirsi.v5i2.386
13. Nurjanah, R. S., Iryanti, M., & Rusdiana, D. (2025). Hotspot distribution in West Kalimantan using K-Means and SOM clustering. *Aceh International Journal of Science and Technology (AIJST)*, *14*(2), 120–127. https://doi.org/10.13170/aijst.14.2.44065
14. Otafyani, M., & Ramadhani, M. (2024). Implementasi clustering dengan algoritma K-Means pada titik panas kebakaran hutan Kabupaten Pontianak dan Mempawah. *COBIT (Computer Science and Informatics Journal)*, *1*(1), 1–6. https://doi.org/10.29406/cobit.v1i01.6640
15. Rousseeuw, P. J. (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics*, *20*, 53–65. https://doi.org/10.1016/0377-0427(87)90125-7
16. Utami, P. Y., Hudjimartsu, S. A., Viona, T. A., & Sharfina, H. (2023). Optimasi parameter algoritma DBSCAN untuk mendeteksi titik panas kebakaran hutan dan lahan. *Jurnal Edukasi dan Penelitian Informatika (JEPIN)*, *9*(3), 355–361. https://doi.org/10.26418/jp.v9i3.61714
17. Yin, L., Hu, H., Li, K., Zheng, G., Qu, Y., & Chen, H. (2023). Improvement of DBSCAN algorithm based on K-dist graph for adaptive determining parameters. *Electronics*, *12*(15), 3213. https://doi.org/10.3390/electronics12153213
