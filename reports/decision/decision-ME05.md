# Catatan Keputusan ME05: Filter Bubble Sisa, Tanggapan Laporan QA, dan Pembaruan Model Card

**Kelompok 5 | Sistem Rekomendasi Buku Perpustakaan Informatika**
**PIC Model Engineer:** Rafael | **Tanggal:** 17 Des 2026
**Melanjutkan:** [decision-ME04.md](decision-ME04.md)

---

## 1. Ringkasan

Laporan uji coba dan pemeriksaan etika dari QA (17 Des 2026) memuat penilaian filter bubble yang bersumber dari evaluasi awal v2, bukan dari model yang dipakai aplikasi (Hybrid + reranking). Pada tahap ini risiko filter bubble diukur ulang langsung pada model aplikasi, hasilnya dicatat sebagai keterbatasan yang diketahui, dan `MODEL_CARD.md` diperbarui. Model dan aplikasi tidak diubah.

---

## 2. Perubahan

| File                                                             | Perubahan                                                                                                                                                        |
| ---------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `src/ukur_filter_bubble.py`                                      | Baru. Mengukur keterpusatan topik dan konsentrasi buku pada empat model                                                                                          |
| `reports/evaluates/filter_bubble_v2.csv`, `filter_bubble_v3.csv` | Hasil pengukuran                                                                                                                                                 |
| `MODEL_CARD.md`                                                  | Diperbarui: fakta penggunaan label `topik`, hasil evaluasi lengkap, analisis kesalahan, benchmark v3, keterbatasan, pertimbangan etika, dan rencana pengembangan |

---

## 3. Hasil pengukuran filter bubble

**Data v2 (datasetv2, 200 mahasiswa)**

| Model                             | Topik unik/5 | Daftar ≤2 topik | Porsi dari topik baru | Daftar memuat topik baru | Coverage | 10 buku teratas (porsi slot) | Buku tak pernah direkomendasikan |
| --------------------------------- | -----------: | --------------: | --------------------: | -----------------------: | -------: | ---------------------------: | -------------------------------: |
| Populer                           |         3,95 |            0,0% |                 63,6% |                    99,5% |     3,6% |                        99,9% |                            96,4% |
| TF-IDF                            |         1,48 |           93,0% |                  0,9% |                     3,0% |    73,0% |                        17,1% |                            27,0% |
| Hybrid                            |         1,79 |           81,0% |                  3,5% |                    15,0% |    68,1% |                        25,1% |                            31,9% |
| **Hybrid + reranking (aplikasi)** |         2,60 |           43,5% |                 11,9% |                    41,0% |    66,4% |                        33,6% |                            33,6% |

**Data v3 (rata-rata 5 seed), Hybrid + reranking:** topik unik 3,15; daftar ≤2 topik 18,9%; porsi dari topik baru 19,6%; daftar memuat topik baru 62,4%; coverage 69,4%; 10 buku teratas 34,0%; buku tak pernah direkomendasikan 30,6%.

**Pembacaan:**

- Reranking mengurangi keterpusatan topik (daftar ≤2 topik turun dari 81,0% ke 43,5% pada v2) tetapi tidak menghilangkannya. Paparan topik yang belum pernah dipinjam tetap rendah.
- Terdapat konsentrasi di tingkat buku yang terpisah dari soal topik: sepertiga katalog tidak pernah muncul dan sepuluh buku menempati sepertiga slot.
- Populer tidak menimbulkan keterpusatan topik tetapi hanya mencakup 3,6% katalog.
- Ukuran "topik baru" dihitung terhadap riwayat mahasiswa; riwayat yang sudah luas (35% peminjaman acak pada v2) menurunkan angkanya. Sebagian keterpusatan pada topik dominan adalah personalisasi yang memang diinginkan.
- Pengukuran bersifat statis pada data sintetis. Efek filter bubble yang menumpuk dari waktu ke waktu tidak terukur.

---

## 4. Tanggapan terhadap laporan QA

| Bagian laporan QA                      | Tanggapan ME                                                                                                                                                                                                       |
| -------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 4.1 Uji aplikasi (M001, M002, M999)    | Sesuai perilaku provider. Laporan belum mencatat branch, commit, artefak model, dan dataset yang diuji; perlu ditambahkan                                                                                          |
| 4.2 Privasi dan log                    | Sesuai. Tambahan dari sisi model: ID berurutan mudah ditebak tanpa autentikasi, dan artefak model memuat riwayat peminjaman                                                                                        |
| 4.3 Opt-out personalisasi              | Benar, belum ada. Lihat keputusan 4                                                                                                                                                                                |
| 4.4 Filter bubble dan bias popularitas | Angka bersumber dari `hasil_evaluasi_v2.csv` (evaluasi awal, satu pembagian, model TF-IDF dan populer), bukan model aplikasi. Gunakan `hasil_utama_5seed.csv`, `filter_bubble_v2.csv`, dan `analisis-kesalahan.md` |

---

## 5. Keputusan

| No  | Keputusan                                                                                                               | Alasan                                                                                                                                             |
| --- | ----------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Filter bubble sisa dan bias popularitas dicatat sebagai keterbatasan yang diketahui; model tidak diubah                 | Belum ada angka biaya untuk alternatif (batas 2 per topik, slot eksplorasi); mengubah model sekarang menggeser metrik yang sudah dilaporkan        |
| 2   | Sumber angka resmi untuk model aplikasi: `hasil_utama_5seed.csv`, `filter_bubble_v2.csv`, `analisis-kesalahan.md`       | `hasil_evaluasi_v2.csv` tidak mewakili Hybrid + reranking                                                                                          |
| 3   | `MODEL_CARD.md` diperbarui sesuai kondisi saat ini                                                                      | Beberapa pernyataan lama sudah tidak akurat (status integrasi Flask, penggunaan label `topik`, tidak ada analisis kesalahan)                       |
| 4   | Opt-out personalisasi belum diimplementasikan; usulan daftar umum = populer dengan batas per topik, bukan populer murni | Populer murni hanya mencakup 3,6% katalog. Butuh perubahan kontrak provider dan endpoint bersama Integration Engineer, jadi menunggu keputusan tim |
| 5   | Alternatif keberagaman diuji dahulu sebelum dipilih                                                                     | Perlu angka trade-off terhadap HitRate dan Precision                                                                                               |
| 6   | Artefak model diperlakukan sebagai data pribadi bila dilatih dengan data nyata                                          | Artefak memuat seluruh riwayat peminjaman                                                                                                          |

---

## 6. Batasan dan tugas terbuka

- `MODEL_CARD.md` adalah dokumen QA & Etika menurut pembagian peran; perubahan ini perlu ditinjau dan disetujui QA sebelum digabung.
- QA perlu mencantumkan versi yang diuji (branch, commit, tanggal artefak, dataset) dan memperbarui bagian 4.4.
- Pengukuran filter bubble statis; simulasi longitudinal belum ada.
- Opt-out personalisasi: keputusan dan perubahan kontrak bersama Integration Engineer.
- Pengujian dengan pengguna eksternal belum dilakukan.

---

## 7. Riwayat perubahan

| Tanggal     | Perubahan                                                                 | Oleh        |
| ----------- | ------------------------------------------------------------------------- | ----------- |
| 17 Des 2026 | Pengukuran filter bubble, tanggapan laporan QA, pembaruan `MODEL_CARD.md` | ME (Rafael) |
