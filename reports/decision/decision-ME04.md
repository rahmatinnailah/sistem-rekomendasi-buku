# Catatan Keputusan ME04: Benchmark Sintetis v3, Ablasi Peluruhan, dan Keterbatasan Parameter Provider

**Kelompok 5 | Sistem Rekomendasi Buku Perpustakaan Informatika**
**PIC Model Engineer:** Rafael | **Tanggal:** 16 Des 2026
**Melanjutkan:** [decision-ME03.md](decision-ME03.md)

---

## 1. Ringkasan

Dataset sintetis v2 tidak memuat struktur yang dapat dipelajari di dalam topik (isi buku acak, tanpa urutan waktu). Untuk menguji apakah rendahnya `HitRate@5` pada v2 berasal dari data atau dari model, dibuat dataset v3 yang memuat taksonomi hierarkis, kelanjutan seri, dan pergeseran minat. Pada v3, `HitRate@5` berada di kisaran 0,41 sampai 0,48 dengan kode model yang sama. Karena pola yang diuji ditanam sendiri ke generator, hasil ini dibaca sebagai bukti bahwa model dapat memanfaatkan sinyal bila tersedia, bukan sebagai akurasi pada koleksi nyata. Provider dan aplikasi Flask tidak berubah pada tahap ini.

---

## 2. Perubahan

| File                                                                                                                                           | Perubahan                                                                                         |
| ---------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| `src/generate_v3.py`                                                                                                                           | Baru. Generator `buat_data_v3` (240 buku, 250 mahasiswa) dengan audit frasa penuh topik/sub-topik |
| `src/evaluate_v3.py`                                                                                                                           | Baru. Audit teks, evaluasi 5 seed, ablasi pola data, grid bobot popularitas, dekomposisi hit      |
| `reports/evaluates/v3_validasi_decay.csv`, `v3_uji_ringkas.csv`, `v3_uji_per_seed.csv`, `v3_ablasi_decay.csv`, `v3_grid_bobot_popularitas.csv` | Hasil evaluasi v3                                                                                 |

---

## 3. Desain dataset v3 dan kebersihan teks

**Skema.** 240 buku (8 topik, 24 sub-topik, 120 fokus spesifik, masing-masing Jilid 1 dan Jilid 2), 250 mahasiswa dengan 7 sampai 10 transaksi per mahasiswa (2.146 transaksi pada `seed = 2026`). Evaluasi multi-seed memakai seed 101, 202, 303, 404, 505. Seluruh hasil v3 dipisahkan penamaannya dari data v2 (acak di dalam topik).

**Pola yang ditanam di generator:** kelanjutan Jilid 1 ke Jilid 2 pada fokus yang sama (peluang 45%), pergeseran minat dari topik favorit pertama ke kedua selama riwayat, popularitas moderat, dan sekitar 10% peminjaman eksplorasi di luar topik favorit.

**Kriteria kebocoran label.** Frasa penuh nama topik dan sub-topik tidak ada di judul maupun deskripsi (0 dari 240 buku). Irisan kata tunggal dengan topik atau sub-topik buku itu sendiri tetap ada pada 42 buku (21 fokus unik), misalnya "data", "jaringan", "pengujian", "dokumen". Irisan itu dipertahankan karena merupakan kosakata wajar pada literatur.

**Penggunaan kolom label.** Kolom `topik` dan `subtopik` pada katalog adalah metadata/label evaluasi. Keduanya tidak dipakai untuk membentuk vektor TF-IDF maupun skor kemiripan. Label `topik` dipakai pada tahap re-ranking keberagaman (maksimal 3 buku per topik), pada tampilan `kategori`, dan pada metrik `Precision@5`. Kolom `subtopik` tidak dipakai oleh provider.

**Pengali `sub_pop_mult` (2,2 : 1,3 : 0,8).** Pengali ini terhapus oleh normalisasi pada pool satu sub-topik, dan hanya berpengaruh pada pemilihan tingkat topik dan eksplorasi. Hasilnya porsi peminjaman yang bergradasi sedang: 38%, 34%, dan 28% untuk sub-topik 1, 2, dan 3.

---

## 4. Hasil

### 4.1 Uji 5 seed (rata-rata; std = simpangan baku HitRate antarseed)

| Model                     | HitRate@5 |   Std | Precision@5 topik | Topik unik/5 | Coverage |
| ------------------------- | --------: | ----: | ----------------: | -----------: | -------: |
| Populer                   |     0,048 | 0,017 |             0,196 |         4,06 |    0,038 |
| TF-IDF unigram            |     0,440 | 0,029 |             0,845 |         2,38 |    0,919 |
| TF-IDF n-gram (1,2)       |     0,475 | 0,037 |             0,862 |         2,43 |    0,918 |
| Hybrid n-gram (bobot 0,3) |     0,404 | 0,030 |             0,714 |         3,07 |    0,698 |
| Hybrid+rerank             |     0,408 | 0,029 |             0,701 |         3,15 |    0,694 |
| Hybrid+rerank + decay 0,8 | **0,484** | 0,035 |             0,684 |         3,09 |    0,753 |

Decay 0,8 dipilih di data validasi (rata-rata 5 seed): 1,0 = 0,373; 0,9 = 0,406; **0,8 = 0,414**; 0,7 = 0,409; 0,6 = 0,400; 0,5 = 0,392.

### 4.2 Ablasi pola data (HitRate Hybrid+rerank, decay 0,8 vs 1,0)

| Varian data                    | Decay 1,0 | Decay 0,8 |    Selisih | Seed yang naik |
| ------------------------------ | --------: | --------: | ---------: | -------------: |
| Penuh (drift + kelanjutan)     |     0,408 |     0,484 | **+0,076** |       5 dari 5 |
| Tanpa drift (hanya kelanjutan) |     0,377 |     0,418 |     +0,042 |       5 dari 5 |
| Tanpa kelanjutan (hanya drift) |     0,312 |     0,282 |     −0,030 |       0 dari 5 |
| Tanpa keduanya                 |     0,326 |     0,297 |     −0,030 |       0 dari 5 |

Decay 0,8 dipilih pada varian penuh dan tidak dituning ulang untuk tiap varian.

### 4.3 Grid bobot popularitas (Hybrid+rerank, 5 seed)

| Decay |          Bobot | HitRate validasi | HitRate uji |
| ----- | -------------: | ---------------: | ----------: |
| 1,0   |            0,0 |            0,407 |       0,481 |
| 1,0   |            0,1 |        **0,418** |       0,493 |
| 1,0   |            0,2 |            0,411 |       0,474 |
| 1,0   | 0,3 (provider) |            0,373 |       0,408 |
| 1,0   |            0,6 |            0,239 |       0,246 |
| 0,8   |            0,0 |            0,427 |       0,492 |
| 0,8   |            0,1 |            0,435 |       0,510 |
| 0,8   |            0,2 |        **0,438** |       0,501 |
| 0,8   | 0,3 (provider) |            0,414 |       0,484 |
| 0,8   |            0,6 |            0,335 |       0,370 |

### 4.4 Dekomposisi hit (Hybrid+rerank tanpa decay)

50% dari seluruh hit berasal dari kasus kelanjutan Jilid 1 ke Jilid 2, dan model menangkap 73% kasus kelanjutan tersebut.

---

## 5. Interpretasi

- **Peluruhan riwayat.** Pada data v2 (tanpa pola urutan waktu), selisih peluruhan tidak dapat dibedakan dari nol (−0,010 pada `datasetv2`; rata-rata +0,005 pada simulasi 5 seed). Pada v3, peluruhan memberi kenaikan konsisten +0,076 (5 dari 5 seed). Peluruhan hanya bermanfaat bila ada pola kelanjutan seri; pergeseran minat memperkuat manfaatnya hanya ketika hadir bersama pola kelanjutan itu (+0,042 menjadi +0,076).
- **Makna HitRate@5 pada v3.** Karena 50% hit berasal dari pola kelanjutan seri yang ditanam di generator, angka 0,41 sampai 0,48 menunjukkan bahwa model mampu menangkap sinyal konten dan urutan ketika tersedia. Angka ini bukan klaim akurasi pada koleksi perpustakaan nyata.
- **Bobot popularitas.** Konfigurasi provider (0,3) menurunkan HitRate pada v3 terutama tanpa peluruhan (0,408 dibanding 0,481 pada bobot 0,0); bersama decay 0,8 selisihnya kecil (0,484 dibanding 0,492). Validasi memilih bobot kecil tetapi positif (0,1 pada decay 1,0; 0,2 pada decay 0,8). Pada v2, nilai optimum sekitar 1,0, tetapi angka itu diperoleh dengan melihat data uji sehingga bersifat eksploratif, bukan hasil seleksi validasi.

---

## 6. Keputusan

| No  | Keputusan                                                                                           | Alasan                                                                                        |
| --- | --------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| 1   | Usulan ke tim: v2 tetap dataset utama; v3 menjadi benchmark tambahan (lampiran atau bab pembahasan) | Menjaga konsistensi `decision-ME01` sampai `ME03`, analisis kesalahan, dan skenario uji Flask |
| 2   | Teks v3 dibersihkan dengan kriteria frasa penuh; irisan kata tunggal dipertahankan                  | Mencegah label evaluasi bocor ke fitur tanpa membuat teks tidak wajar                         |
| 3   | Peluruhan dan bobot popularitas tidak diubah di provider                                            | Parameter tergantung karakteristik data; pemilihan otomatis belum dibangun                    |
| 4   | Parameter pada v3 dipilih di data validasi, dilaporkan di data uji                                  | Menghindari tuning pada data uji                                                              |
| 5   | Klaim pada laporan dirumuskan sebagai kemampuan memanfaatkan sinyal, bukan akurasi nyata            | Pola uji ditanam sendiri di generator                                                         |

---

## 7. Keterbatasan dan tugas terbuka

- **Tidak ada nilai bobot popularitas dan peluruhan tunggal yang optimal** untuk semua karakteristik data. Pemilihan otomatis melalui data validasi belum diimplementasikan di provider dan dicatat sebagai pengembangan lanjutan agar sistem dapat menyesuaikan diri terhadap distribusi transaksi perpustakaan nyata.
- Seluruh hasil berasal dari data sintetis; belum ada validasi pada data peminjaman nyata.
- Kamus data perlu diperbarui: tambah kolom `subtopik`, dan ganti keterangan `topik` agar sesuai penggunaan sebenarnya (label evaluasi, tidak dipakai untuk skor kemiripan; dipakai untuk re-ranking dan tampilan kategori). Tugas Data Engineer.
- Aturan ablasi pada `evaluate_v3.py` memodifikasi teks sumber generator lewat penggantian string. Sebaiknya generator diberi parameter eksplisit untuk menonaktifkan drift dan kelanjutan.
- Jika file CSV v3 dimasukkan ke repository, bangkitkan ulang dengan `buat_data_v3(seed=2026, n_mhs=250)`. File CSV v3 dari generator versi sebelumnya tidak konsisten dengan dokumen ini.

---

## 8. Riwayat perubahan

| Tanggal     | Perubahan                                                                                          | Oleh        |
| ----------- | -------------------------------------------------------------------------------------------------- | ----------- |
| 16 Des 2026 | Benchmark sintetis v3, ablasi peluruhan, grid bobot popularitas, dan catatan keterbatasan provider | ME (Rafael) |
