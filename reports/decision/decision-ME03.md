# Catatan Keputusan ME03: Peluruhan Riwayat, Cold Start, dan Analisis Kesalahan

**Kelompok 5 | Sistem Rekomendasi Buku Perpustakaan Informatika**
**PIC Model Engineer:** Rafael | **Branch:** `ME-A` | **Tanggal:** 14 Des 2026
**Melanjutkan:** [decision-ME02.md](decision-ME02.md)

---

## 1. Ringkasan

Pada tahap ini diuji dua peningkatan yang tersisa di Trello task 4 (pembobotan riwayat terbaru dan penanganan cold start), lalu dilakukan analisis kesalahan untuk task 5. Hasilnya: pembobotan riwayat tidak memberi peningkatan yang konsisten sehingga **tidak diterapkan ke provider**; cold start 0 buku sudah tertangani, sedangkan cold start 1 buku menunjukkan trade-off antara akurasi dan bias popularitas yang **ditunda untuk diskusi tim**. Provider dan aplikasi Flask tidak berubah pada commit ini.

---

## 2. Perubahan

| File                                                                                                               | Perubahan                                                                                                             |
| ------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------- |
| `src/evaluate_improve.py`                                                                                          | Baru. Evaluasi peluruhan riwayat (decay dipilih di data validasi, dilaporkan di data uji) dan cold start 0 dan 1 buku |
| `src/analisis_kesalahan.py`                                                                                        | Baru. Analisis mahasiswa tanpa hit dan buku yang tidak pernah direkomendasikan                                        |
| `reports/evaluates/validasi_decay.csv`, `peningkatan_uji_datasetv2.csv`, `peningkatan_5seed.csv`, `cold_start.csv` | Hasil evaluasi peningkatan                                                                                            |
| `reports/evaluates/analisis_per_mahasiswa.csv`, `analisis_per_buku.csv`                                            | Data mentah analisis kesalahan                                                                                        |
| `reports/analisis-kesalahan.md`                                                                                    | Laporan analisis kesalahan                                                                                            |

---

## 3. Hasil

### 3.1 Pembobotan riwayat terbaru (peluruhan `decay^umur`)

Decay dipilih pada data validasi (peminjaman kedua dari terakhir), bukan pada data uji. Pilihan yang diuji: 1,0 (tanpa peluruhan), 0,9, 0,8, 0,6.

**Validasi (datasetv2), Hybrid + re-ranking**

| Decay | HitRate@5 | Precision@5 topik | Topik unik/5 | Coverage |
| ----- | --------: | ----------------: | -----------: | -------: |
| 1,0   |     0,160 |             0,660 |         2,55 |    0,694 |
| 0,9   | **0,170** |             0,652 |         2,56 |    0,704 |
| 0,8   |     0,165 |             0,644 |         2,57 |    0,727 |
| 0,6   |     0,130 |             0,604 |         2,47 |    0,793 |

Decay terpilih: **0,9**.

**Uji (peminjaman terakhir), datasetv2**

| Model                           | HitRate@5 | Precision@5 topik | Topik unik/5 | Coverage |
| ------------------------------- | --------: | ----------------: | -----------: | -------: |
| Hybrid (tanpa peluruhan)        |     0,120 |             0,815 |         1,79 |    0,681 |
| Hybrid + peluruhan 0,9          |     0,110 |             0,818 |         1,82 |    0,704 |
| Hybrid+rerank (tanpa peluruhan) |     0,115 |             0,680 |         2,60 |    0,664 |
| Hybrid+rerank + peluruhan 0,9   |     0,105 |             0,678 |         2,60 |    0,697 |

**Uji 5 seed (Zipf 0,9), Hybrid + re-ranking**

| Model           | HitRate@5 (±std) | Precision@5 topik | Topik unik/5 | Coverage |
| --------------- | ---------------- | ----------------: | -----------: | -------: |
| Tanpa peluruhan | 0,112 (±0,018)   |             0,688 |         2,49 |    0,666 |
| Peluruhan 0,9   | 0,117 (±0,018)   |             0,682 |         2,49 |    0,681 |

Pada 5 seed, peluruhan lebih tinggi di 4 seed dan lebih rendah di 1 seed, dengan selisih per seed paling besar 0,015. Pada datasetv2 selisihnya negatif (-0,010). Arahnya tidak konsisten dan besarnya berada dalam derau (std 0,018; satu mahasiswa = 0,005). Satu pola yang konsisten adalah Coverage naik sekitar 0,015 sampai 0,03.

### 3.2 Cold start (datasetv2)

| Skenario | Model                                   | HitRate@5 | Precision@5 topik | Topik unik/5 | Coverage |
| -------- | --------------------------------------- | --------: | ----------------: | -----------: | -------: |
| 0 buku   | Populer / Hybrid / Hybrid+rerank (sama) |      0,22 |             0,257 |         4,00 |    0,016 |
| 1 buku   | Populer                                 |  **0,20** |             0,239 |         3,96 |    0,023 |
| 1 buku   | Hybrid                                  |      0,06 |         **0,688** |         1,22 |    0,750 |
| 1 buku   | Hybrid+rerank                           |      0,06 |             0,503 |         2,30 |    0,720 |

Pada riwayat satu buku, kemiripan konten mendominasi skor dan menutupi bobot popularitas 0,3. Populer unggul di HitRate, tetapi hanya merekomendasikan sekitar tujuh buku (Coverage 0,023) dan lemah di relevansi topik.

### 3.3 Analisis kesalahan (ringkas; rincian di `reports/analisis-kesalahan.md`)

- 23 dari 200 mahasiswa mendapat hit (11,5%).
- Dari 177 mahasiswa tanpa hit: 35% meminjam buku acak di luar topik favorit, 20% topik benarnya tidak muncul, 45% topiknya muncul tetapi bukan buku yang tepat.
- 21 dari 23 hit mengenai kuartil buku paling populer (HitRate 44,7% di kuartil itu, 0 sampai 2% di kuartil lain).
- 102 dari 304 buku (34%) tidak pernah direkomendasikan; buku-buku itu rata-rata lebih jarang dipinjam (2,4 vs 4,5).
- 10 buku teratas menempati 34% dari seluruh slot rekomendasi.

---

## 4. Keputusan

| No  | Keputusan                                                                             | Alasan                                                                                                                                                                                              |
| --- | ------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Pembobotan riwayat terbaru **tidak diterapkan** ke provider; default tetap 1,0        | Efek pada HitRate kecil dan arahnya berbeda antara datasetv2 dan 5 seed. Generator data tidak punya pola urutan waktu, jadi hasil ini tidak membuktikan bahwa peluruhan tidak berguna di data nyata |
| 2   | Decay 0,9 dicatat sebagai nilai terpilih dari validasi untuk keperluan replikasi      | Pemilihan di data validasi mencegah tuning di data uji                                                                                                                                              |
| 3   | Penanganan cold start 0 buku dianggap selesai                                         | Provider mengembalikan ranking populer untuk mahasiswa terdaftar tanpa riwayat; sudah diuji unit dan diukur                                                                                         |
| 4   | Cold start 1 buku dicatat sebagai **keterbatasan terbuka**, bukan diperbaiki sekarang | Memperbaikinya (misalnya bobot popularitas adaptif) menguatkan bias popularitas dan perlu didiskusikan tim, termasuk QA & Ethics                                                                    |
| 5   | Bobot popularitas adaptif **ditunda**                                                 | Menunggu keputusan tim; jika disetujui, parameter dipilih di data validasi                                                                                                                          |
| 6   | Analisis kesalahan dipisah menjadi `reports/analisis-kesalahan.md`                    | Memudahkan QA & Ethics dan penyusun slide merujuk langsung                                                                                                                                          |
| 7   | Bobot popularitas 0,3 dan batas 3 buku per topik tidak diubah                         | Belum ada bukti yang cukup untuk mengubahnya                                                                                                                                                        |

---

## 5. Batasan dan tugas terbuka

- Semua hasil berasal dari data sintetis dan satu pembagian uji per dataset; pola yang sama pada data perpustakaan nyata belum terbukti.
- HitRate@5 terbaik masih di bawah target minimal 0,20 (lihat ME01 dan analisis kesalahan).
- `evaluate_improve.py` menyalin fungsi `buat_data` dari `evaluate_adv.py` karena file itu menjalankan eksperimen saat di-import. Perlu dirapikan dengan memindahkan `buat_data` ke modul tersendiri.
- Hasil di dokumen ini dihasilkan di lingkungan Model Engineer yang berbeda dari komputer utama; skrip baru perlu dijalankan ulang di repository sebelum angka dijadikan acuan akhir.
- Bobot popularitas adaptif menunggu diskusi tim.
- Temuan bias popularitas dan konsentrasi rekomendasi perlu disampaikan ke QA & Ethics untuk model card dan analisis bias.

---

## 6. Riwayat perubahan

| Tanggal     | Perubahan                                                                                      | Oleh        |
| ----------- | ---------------------------------------------------------------------------------------------- | ----------- |
| 14 Des 2026 | Evaluasi peluruhan riwayat dan cold start; analisis kesalahan; keputusan menunda bobot adaptif | ME (Rafael) |
