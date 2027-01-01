# Analisis Kesalahan Model Rekomendasi

**Kelompok 5 | PIC Model Engineer:** Rafael | **Tanggal:** 13 Des 2026
**Model yang dianalisis:** Hybrid + re-ranking (maks 3 buku per topik), konfigurasi provider
**Data:** `data/datasetv2/` (304 buku, 200 mahasiswa); uji = peminjaman terakhir tiap mahasiswa
**Skrip:** `src/analisis_kesalahan.py` | **Hasil mentah:** `reports/evaluates/analisis_per_mahasiswa.csv`, `analisis_per_buku.csv`

---

## 1. Ringkasan temuan

1. Dari 200 mahasiswa, **23 mendapat hit (11,5%)** dan 177 tidak.
2. **Hampir semua hit berasal dari buku populer**: 21 dari 23 hit (91%) mengenai buku di kuartil peminjaman tertinggi. Pada buku yang jarang dipinjam, HitRate hanya 0 sampai 2%.
3. **34% buku (102 dari 304) tidak pernah direkomendasikan** kepada siapa pun, dan buku-buku itu rata-rata lebih jarang dipinjam.
4. Sebagian besar kegagalan **tidak bisa diperbaiki oleh model** pada data sintetis ini: 35% kasus tanpa hit adalah peminjaman acak di luar topik favorit.

---

## 2. Mahasiswa yang tidak mendapat hit (177 orang)

### 2.1 Penyebab

| Kategori                                                                    | Jumlah | Persentase | Arti                                                                                                                  |
| --------------------------------------------------------------------------- | -----: | ---------: | --------------------------------------------------------------------------------------------------------------------- |
| A. Buku uji di luar topik favorit                                           |     62 |        35% | Peminjaman acak (35% peminjaman pada generator bersifat acak); tidak dapat diprediksi dari riwayat                    |
| B. Buku uji di topik favorit, tetapi topiknya tidak muncul di 5 rekomendasi |     36 |        20% | Profil rata-rata riwayat dan re-ranking tidak menyertakan topik tersebut                                              |
| C. Topik benar muncul, tetapi bukan buku yang tepat                         |     79 |        45% | Ada sekitar 38 buku per topik dengan deskripsi serupa; model tidak bisa membedakan buku mana yang dipinjam berikutnya |

Kategori A dan C berjumlah 80% dari seluruh kegagalan. Keduanya bersumber dari **sifat data**, bukan dari kesalahan implementasi.

### 2.2 Perbedaan antara yang hit dan tidak

|                                             | Hit (23) | Tanpa hit (177) |
| ------------------------------------------- | -------: | --------------: |
| Target berada di topik favorit              |      87% |             65% |
| Popularitas buku uji (median jumlah pinjam) |       50 |               5 |
| Popularitas buku uji (rata-rata)            |     50,4 |             8,9 |
| Rata-rata panjang riwayat                   |      6,4 |             6,8 |

### 2.3 HitRate menurut popularitas buku uji

| Kuartil jumlah pinjam | Mahasiswa | HitRate@5 |
| --------------------- | --------: | --------: |
| 0–2                   |        56 |      1,8% |
| 3–6                   |        54 |      1,9% |
| 7–14                  |        43 |      0,0% |
| 15–80                 |        47 | **44,7%** |

Model hampir hanya berhasil menebak buku yang sudah populer. Ini konsisten dengan temuan sensitivitas Zipf: tanpa sinyal popularitas, HitRate turun mendekati tebakan acak.

### 2.4 HitRate menurut panjang riwayat

| Jumlah buku riwayat | Mahasiswa | HitRate@5 |
| ------------------- | --------: | --------: |
| 1–3                 |        29 |     17,2% |
| 4–6                 |        68 |     11,8% |
| 7+                  |       103 |      9,7% |

HitRate cenderung turun ketika riwayat bertambah. Dugaan penyebab: profil rata-rata dari banyak buku lintas topik menjadi kabur. Jumlah sampel kelompok pertama kecil (29), sehingga tren ini belum pasti dan perlu diperiksa pada data lain.

---

## 3. Buku yang tidak pernah direkomendasikan

| Ukuran                                                               |                                                   Nilai |
| -------------------------------------------------------------------- | ------------------------------------------------------: |
| Buku tidak pernah direkomendasikan                                   |                                      102 dari 304 (34%) |
| Rata-rata jumlah pinjam: tidak pernah direkomendasikan vs semua buku |                                              2,4 vs 4,5 |
| Buku tidak pernah dipinjam sama sekali                               | 36 (17 di antaranya juga tidak pernah direkomendasikan) |
| Rata-rata panjang deskripsi: tidak pernah direkomendasikan vs semua  |                                       16,5 vs 17,0 kata |
| Konsentrasi: 10 buku teratas                                         |                 34% dari seluruh 1.000 slot rekomendasi |
| Tiga buku teratas (B171, B214, B148)                                 |                                        176 slot (17,6%) |

Distribusi buku yang tidak pernah direkomendasikan **merata antartopik** (11 sampai 16 buku per topik), dan panjang deskripsinya hampir sama dengan buku lain. Artinya penyebab utamanya bukan topik atau kualitas teks, melainkan **popularitas rendah**: buku yang jarang dipinjam kalah bersaing dengan buku populer pada skor hybrid.

Catatan: 19 buku yang tidak pernah dipinjam tetap sempat direkomendasikan lewat kemiripan konten, jadi komponen konten membantu menjangkau sebagian buku ekor panjang.

---

## 4. Kesimpulan dan implikasi

1. **Batas atas HitRate** pada data ini rendah karena peminjaman acak (sekitar 35%) tidak dapat ditebak dan 38 buku per topik berdeskripsi serupa tidak bisa dibedakan.
2. **Model bias ke buku populer.** Hampir semua keberhasilan terjadi pada buku populer, dan sepertiga katalog tidak pernah terlihat oleh mahasiswa. Ini perlu disampaikan di laporan sebagai risiko ketimpangan eksposur.
3. **Re-ranking sudah membantu keberagaman topik, tetapi belum keberagaman buku**: rekomendasi tetap terkonsentrasi pada sedikit buku.
4. Seluruh angka berasal dari data sintetis dan satu pembagian uji; pola serupa pada data perpustakaan nyata belum terbukti.

## 5. Tindak lanjut yang mungkin (belum dikerjakan)

| Usulan                                                  | Tujuan                                             | Risiko                                             |
| ------------------------------------------------------- | -------------------------------------------------- | -------------------------------------------------- |
| Penalti popularitas ringan pada skor                    | Memperluas paparan buku ekor panjang               | HitRate dapat turun                                |
| Pelaporan HitRate per kuartil popularitas di model card | Menunjukkan bias secara terbuka                    | Tidak ada                                          |
| Evaluasi pada data nyata atau wawancara pustakawan      | Menguji apakah pola ini juga muncul di dunia nyata | Butuh akses data                                   |
| Bobot popularitas adaptif untuk riwayat pendek          | Memperbaiki cold start 1 buku                      | Menguatkan bias popularitas; ditunda untuk diskusi |
