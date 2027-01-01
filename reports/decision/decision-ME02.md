# Catatan Keputusan ME02: Provider Model, Re-ranking, dan Penataan Data

**Kelompok 5 | Sistem Rekomendasi Buku Perpustakaan Informatika**
**PIC Model Engineer:** Rafael | **Branch:** `ME-A` | **Tanggal:** 13 Des 2026
**Melanjutkan:** [decision-ME01.md](decision-ME01.md)

---

## 1. Ringkasan

Model sekarang tersedia sebagai provider yang dapat dipanggil aplikasi Flask sesuai kontrak `app/README.md`. Model utama adalah Hybrid + re-ranking keberagaman (sesuai keputusan di ME01), dan artefaknya dibangun lewat `src/train.py`. Pada commit ini data juga ditata ulang: sumber data model dipindah ke `data/datasetv2/`.

---

## 2. Perubahan

### 2.1 Kode (`model`)

| File                                   | Perubahan                                                                                                                                                                                                          |
| -------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `src/recommender.py`                   | Ditulis ulang menjadi provider: `create_recommender(model_path)`, `search_books`, `recommend_for_student`, `similar_books`; tambah `build_bundle` dan `simpan_bundle`; tambah re-ranking maksimal 3 buku per topik |
| `src/train.py`                         | Baru. Membangun dan menyimpan artefak ke `models/recommender_model.joblib`; folder data dan keluaran bisa diatur lewat `--data` dan `--out`                                                                        |
| `tests/test_recommender.py`            | Diganti dengan 10 uji sesuai kontrak (termasuk cold start, ID tak dikenal, dan batas re-ranking)                                                                                                                   |
| `reports/test_results/test_result.txt` | Hasil pytest                                                                                                                                                                                                       |

### 2.2 Data dan struktur folder

| Perubahan                                                                      | Keterangan                                                                                                            |
| ------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------- |
| `data/datasetv2/`                                                              | Sumber data untuk training (304 buku, 200 mahasiswa, 1.558 transaksi)                                                 |
| `data/katalog_buku.csv`, `data/riwayat_pinjam.csv`, `data/data_dictionary.csv` | Dihapus dari lokasi lama agar tidak ada salinan ganda                                                                 |
| `data/raw_dataset/`                                                            | Dipertahankan sebagai arsip data awal; tidak dipakai model. Menerima `data_dictionary.csv` dan `katalog_bukuv1.1.csv` |
| `.gitignore`                                                                   | Diperbarui agar artefak model (`models/*.joblib`) tidak ikut ter-commit                                               |

---

## 3. Keputusan

| No  | Keputusan                                                                      | Alasan                                                                                                            |
| --- | ------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------- |
| 1   | Provider mengikuti kontrak `app/README.md` apa adanya                          | Menghindari perubahan di sisi Flask; ID tak dikenal menghasilkan `UnknownStudentError` / `UnknownBookError` (404) |
| 2   | Mahasiswa "dikenal" = ID yang muncul di riwayat (atau terdaftar tanpa riwayat) | Membedakan cold start (mahasiswa terdaftar tanpa riwayat, mendapat populer) dari ID yang tidak ada (error)        |
| 3   | Re-ranking hanya untuk `recommend_for_student`                                 | `similar_books` dan `search_books` memang harus mengembalikan yang paling mirip dan paling cocok                  |
| 4   | Re-ranking tidak dipakai pada jalur cold start                                 | Jalur ini adalah baseline populer, sama seperti yang dievaluasi                                                   |
| 5   | `MAKS_PER_TOPIK = 3` dan bobot popularitas `0,3` ditetapkan di awal            | Belum dituning; tidak boleh disetel pada data uji yang sama                                                       |
| 6   | Artefak model tidak di-commit                                                  | File biner bergantung versi library; bisa dibangun ulang dengan `python src/train.py`                             |
| 7   | `DATA_DIR` default menunjuk ke `data/datasetv2/`                               | Sebelumnya menunjuk ke folder lama sehingga `train.py` gagal (riwayat 0 byte)                                     |
| 8   | Folder pengujian memakai `tests/`                                              | Disepakati; test berbasis pytest                                                                                  |

---

## 4. Verifikasi

| Pemeriksaan                                  | Hasil                                                    |
| -------------------------------------------- | -------------------------------------------------------- |
| `python src/train.py --data data/datasetv2`  | 304 buku, 200 mahasiswa, 1.558 transaksi; artefak 148 KB |
| `pytest tests/` (komputer ME, Python 3.14.8) | 19 passed (10 uji model + 9 skenario Flask)              |
| `GET /rekomendasi/M001`                      | 200, 5 buku                                              |
| `GET /rekomendasi/X999`                      | 404, `unknown_student`                                   |
| `GET /buku/B001/mirip`                       | 200, 5 buku                                              |
| `GET /buku/X999/mirip`                       | 404, `unknown_book`                                      |
| `GET /buku?q=enkripsi`                       | 200, hasil dari kategori keamanan siber                  |

Pemeriksaan endpoint dilakukan sebelum re-ranking ditambahkan. Perilaku re-ranking pada endpoint perlu dicek ulang setelah Flask dijalankan ulang.

---

## 5. Batasan dan tugas terbuka

- HitRate@5 terbaik (0,112) masih di bawah target minimal 0,20; hasil evaluasi tetap dilaporkan apa adanya (lihat ME01).
- Kualitas `search_books` terbatas karena judul pada data sintetis bersifat generik.
- Skrip evaluasi (`evaluasi_k5.py`, `evaluasi_k5_lanjut.py`) belum digabung menjadi `src/evaluate.py` dengan path relatif.
- Panduan menyebut `src/train_export.py`; file ini bernama `src/train.py`. Nama perlu diseragamkan di README.
- `data/` adalah wilayah Data Engineer menurut panduan; perubahan struktur di sini perlu diberi tahu ke DE.
- Uji end-to-end dengan lima pengguna menunggu QA.

---

## 6. Riwayat perubahan

| Tanggal     | Perubahan                                                                 | Oleh        |
| ----------- | ------------------------------------------------------------------------- | ----------- |
| 13 Des 2026 | Provider sesuai kontrak, `train.py`, re-ranking, dan penataan folder data | ME (Rafael) |
| 13 Des 2026 | Hasil pytest diperbarui: 19 passed di komputer ME                         | ME (Rafael) |
