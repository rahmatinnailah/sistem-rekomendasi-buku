# Catatan Keputusan dan Perubahan: Data Engineer & Model Engineer

**Kelompok 5 | Sistem Rekomendasi Buku Perpustakaan Informatika**
**PIC Model Engineer:** Rafael | **Dokumen ini untuk:** checkpoint CP2 (7 Des 2026) dan laporan teknis

---

## 1. Ringkasan

Kode awal (v1) menghasilkan angka yang tidak valid karena dua masalah: (a) kebocoran label di data sintetis, dan (b) bug pada baseline populer. Keduanya diperbaiki. Hasil evaluasi sekarang dapat dipertanggungjawabkan, meskipun target minimal HitRate@5 ≥ 0,20 belum tercapai.

---

## 2. Bagian Data Engineer

### 2.1 Masalah pada data v1

| No  | Masalah                                  | Dampak                                                 |
| --- | ---------------------------------------- | ------------------------------------------------------ |
| 1   | Nama topik muncul di judul dan deskripsi | TF-IDF menebak label, Precision@5 = 1,000 semu         |
| 2   | Hanya 3 kata inti per topik, tanpa noise | Sinyal konten terlalu mudah                            |
| 3   | Popularitas buku merata                  | Baseline populer tidak punya sinyal nyata              |
| 4   | 40 mahasiswa, 295 transaksi              | HitRate berresolusi 0,025 per mahasiswa, terlalu noisy |
| 5   | Minat mahasiswa 80% favorit              | Pola terlalu mudah dipelajari                          |

### 2.2 Keputusan dan perubahan (v2)

| Aspek                   | v1                        | v2                                                 | Alasan                                               |
| ----------------------- | ------------------------- | -------------------------------------------------- | ---------------------------------------------------- |
| Ukuran                  | 40 mhs, 120 buku, 295 trx | 200 mhs, 304 buku, 1.558 trx                       | Stabilkan metrik                                     |
| Nama topik di teks      | Ada                       | Tidak ada                                          | Hindari kebocoran label (diverifikasi: 0 buku bocor) |
| Isi deskripsi           | 3 kata inti               | 10–14 kata: 55% inti, 25% umum, 20% topik tetangga | Tambah noise realistis                               |
| Popularitas             | Merata                    | Zipf (s = 0,9)                                     | Meniru pola peminjaman nyata                         |
| Minat mahasiswa         | 80% favorit               | 65% favorit, 35% acak                              | Minat campuran                                       |
| Transaksi per mahasiswa | 8 tetap                   | 4–12, tanpa peminjaman ganda                       | Sesuai skema leave-one-out                           |

### 2.3 Pemeriksaan kualitas data (lolos)

- Nama topik tidak bocor ke teks: **0 buku**
- Peminjaman ganda (mahasiswa + buku sama): **0**
- Transaksi per mahasiswa: minimal **4**, maksimal **12**
- Buku pernah dipinjam: **275 dari 304 (90%)**
- 10% buku teratas menyumbang **48%** peminjaman

### 2.4 Catatan dan batasan data untuk tim

- Kalimat template "Buku ini membahas ... untuk mahasiswa." sama di semua buku, sehingga bobotnya rendah pada TF-IDF.
- Kolom `topik` dan `topik_favorit` hanya untuk evaluasi, **tidak boleh** menjadi fitur model.
- Data sintetis: hasil tidak bisa digeneralisasi ke perpustakaan nyata tanpa validasi tambahan.

### 2.5 Tanggung jawab yang masih terbuka (DE)

- [ ] Pseudonimisasi `id_mhs` (sudah M001–M200, perlu dicatat di kamus data)
- [ ] Perbarui `data_dictionary.csv` sesuai kolom v2 (`id_buku`, `topik`, `judul`, `deskripsi`, `id_mhs`, `urutan`, `id_buku`, `topik_favorit`)
- [ ] Hapus `katalog_buku.csv` dan `riwayat_pinjam.csv` lama dari repository agar tidak tertukar dengan v2
- [ ] Simpan `generate_data.py` sebagai sumber kebenaran data (seed = 5)

---

## 3. Bagian Model Engineer

### 3.1 Bug yang diperbaiki

| Bug                                                     | Lokasi (v1)                                 | Perbaikan                                                                        |
| ------------------------------------------------------- | ------------------------------------------- | -------------------------------------------------------------------------------- |
| Buku uji dibuang dari popularitas **seluruh** mahasiswa | `populer = riwayat[riwayat.id_buku != uji]` | Popularitas dihitung dari transaksi latih semua mahasiswa; uji tidak pernah ikut |
| HitRate populer selalu 0 secara struktural              | Akibat bug di atas                          | Sekarang 0,154 (rata-rata 5 seed)                                                |
| `groupby.apply` membuang kolom `id_mhs` (pandas baru)   | Saat memisahkan latih/uji                   | Diganti dengan mask `urutan < max`                                               |

### 3.2 Model yang dibandingkan

| Model               | Keterangan                                                                |
| ------------------- | ------------------------------------------------------------------------- |
| Populer             | Top-5 buku terpopuler dari data latih, tanpa yang sudah dipinjam          |
| TF-IDF              | Profil = rata-rata vektor buku latih; kemiripan cosine; judul + deskripsi |
| Hybrid              | Skor = cosine + 0,3 × popularitas ternormalisasi                          |
| Hybrid + re-ranking | Hybrid, dengan maksimal 3 buku per topik dalam 5 rekomendasi              |

Varian TF-IDF yang juga diuji: unigram, n-gram (1,2), judul ×2 (lihat `hasil_evaluasi_v2.csv`).

### 3.3 Hasil utama (data v2, 200 mahasiswa, leave-one-out, rata-rata 5 seed)

| Model               | HitRate@5 (±std) | Precision@5 topik | Topik unik/5 | Coverage  |
| ------------------- | ---------------- | ----------------- | ------------ | --------- |
| Populer             | 0,154 (±0,016)   | 0,135             | 3,78         | 0,036     |
| TF-IDF              | 0,044 (±0,007)   | **0,892**         | 1,42         | **0,732** |
| Hybrid              | 0,111 (±0,020)   | 0,842             | 1,67         | 0,680     |
| Hybrid + re-ranking | 0,112 (±0,018)   | 0,688             | **2,49**     | 0,666     |

### 3.4 Sensitivitas bobot Zipf (HitRate@5, rata-rata 3 seed)

| Zipf s | Populer | TF-IDF | Hybrid | Hybrid + re-rank |
| ------ | ------- | ------ | ------ | ---------------- |
| 0,0    | 0,023   | 0,043  | 0,040  | 0,032            |
| 0,5    | 0,075   | 0,040  | 0,088  | 0,098            |
| 0,9    | 0,150   | 0,043  | 0,105  | 0,110            |
| 1,2    | 0,235   | 0,030  | 0,090  | 0,105            |

### 3.5 Keputusan Model Engineer

1. **Model utama aplikasi: Hybrid + re-ranking.** Alasan: keseimbangan terbaik antara HitRate, keberagaman (2,49), dan coverage (0,67).
2. **Populer dipakai sebagai baseline dan fallback** untuk mahasiswa baru (cold start).
3. **Bobot popularitas 0,3 belum dituning.** Nilai ini dipilih di awal, bukan hasil optimasi. Tidak boleh dituning pada data uji yang sama.
4. **Tidak menyetel data agar model tertentu menang.** Temuan bahwa populer unggul pada Zipf tinggi dilaporkan apa adanya sebagai batasan data sintetis.

### 3.6 Target rubrik

| Indikator    | Target minimal | Hasil                 | Status         |
| ------------ | -------------- | --------------------- | -------------- |
| HitRate@5    | ≥ 0,20         | 0,112 (hybrid+rerank) | Belum tercapai |
| Topik unik/5 | ≥ 1,5          | 2,49                  | Tercapai       |
| Coverage     | ≥ 30%          | 66,6%                 | Tercapai       |

Analisis penyebab HitRate rendah: setiap topik berisi ±38 buku dengan deskripsi serupa, sehingga memprediksi buku spesifik yang dipinjam berikutnya sangat sulit. Ini dijelaskan sebagai batasan, bukan disetel.

### 3.7 Tanggung jawab yang masih terbuka (ME)

- [ ] Integrasi hybrid + re-ranking ke Flask `/rekomendasi/<id_mhs>` (koordinasi dengan App Engineer)
- [ ] Analisis kesalahan: mahasiswa tanpa hit dan buku yang tidak pernah direkomendasikan
- [ ] Grafik sebelum-sesudah dan grafik sensitivitas Zipf untuk slide CP2
- [ ] Masukkan angka ke `model card` (QA & Ethics)

---

## 4. Berkas terkait

| Berkas                                   | Isi                                           |
| ---------------------------------------- | --------------------------------------------- |
| `generate_data.py`                       | Generator data v2 (seed 5)                    |
| `katalog_buku.csv`, `riwayat_pinjam.csv` | Data v2                                       |
| `evaluate.py`                            | Evaluasi awal (populer fixed + TF-IDF varian) |
| `evaluasi_adv.py`                        | Hybrid, re-ranking, 5 seed, sensitivitas Zipf |
| `hasil_evaluasi_v2.csv`                  | Hasil evaluasi awal                           |
| `hasil_utama_5seed.csv`                  | Hasil per seed                                |
| `sensitivitas_zipf.csv`                  | Tabel sensitivitas Zipf                       |

---

## 5. Riwayat perubahan

| Tanggal     | Perubahan                                                                                                                                                                    | Oleh             |
| ----------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------- |
| 10 Des 2026 | Data v1 diganti v2; bug populer diperbaiki; hybrid dan re-ranking ditambahkan                                                                                                | DE & ME (Rafael) |
| 13 Des 2026 | Koreksi angka baseline populer (HitRate 0,154; Precision 0,135; topik 3,78; kolom populer pada sensitivitas Zipf) sesuai `hasil_utama_5seed.csv` dan `sensitivitas_zipf.csv` | ME (Rafael)      |
