# Sistem Rekomendasi Buku Perpustakaan Informatika

Prototipe sistem rekomendasi buku berbasis content-based filtering dan popularitas untuk perpustakaan program studi Informatika. Proyek ini dibuat untuk mata kuliah Kecerdasan Buatan, Program Studi S1 Informatika, Fakultas Teknik, Universitas Negeri Padang.

Sistem memberikan lima rekomendasi buku yang belum pernah dipinjam oleh mahasiswa, menampilkan buku serupa, dan menyediakan pencarian buku berdasarkan judul atau deskripsi. Seluruh dataset yang digunakan bersifat sintetis dengan ID mahasiswa anonim.

## Fitur

- Rekomendasi personal berbasis TF-IDF, cosine similarity, dan popularitas buku.
- Re-ranking keberagaman dengan batas maksimal tiga buku per topik.
- Cold start untuk mahasiswa terdaftar yang belum memiliki riwayat peminjaman.
- Pencarian buku dan rekomendasi buku serupa.
- Aplikasi web Flask dengan log permintaan SQLite yang tidak menyimpan ID mahasiswa maupun judul buku.
- Pengujian otomatis untuk provider model dan skenario aplikasi.

## Cara Kerja Model

Model Hybrid menggabungkan dua sinyal:

1. Content-based filtering: TF-IDF dari judul dan deskripsi buku, lalu cosine similarity terhadap profil riwayat peminjaman mahasiswa.
2. Popularitas buku: frekuensi peminjaman yang dinormalisasi, dikalikan bobot 0,3.

Saat inference, buku yang sudah pernah dipinjam dikeluarkan dari kandidat. Untuk jalur hybrid, re-ranking membatasi maksimal tiga buku dari topik yang sama dalam lima rekomendasi. Detail lengkap ada di [MODEL_CARD.md](MODEL_CARD.md).

## Dataset

| Dataset | Mahasiswa | Buku | Transaksi | Kegunaan |
| --- | ---: | ---: | ---: | --- |
| raw_dataset | 40 | 120 | 295 | Arsip data awal |
| datasetv2 | 200 | 304 | 1.558 | Data utama untuk model dan aplikasi |
| datasetv3 | 250 | 240 | 2.146 | Benchmark sintetis tambahan |

Data utama terdiri dari delapan topik: kecerdasan buatan, basis data, jaringan komputer, pemrograman web, rekayasa perangkat lunak, keamanan siber, grafika multimedia, dan matematika komputasi. Penjelasan kolom tersedia di [data/README.md](data/README.md).

## Hasil Evaluasi

Evaluasi leave-one-out pada dataset v2, rata-rata lima seed:

| Model | HitRate@5 | Precision@5 topik | Topik unik/5 | Coverage |
| --- | ---: | ---: | ---: | ---: |
| Populer | 0,154 | 0,135 | 3,78 | 3,6% |
| TF-IDF | 0,044 | 0,892 | 1,42 | 73,2% |
| Hybrid | 0,111 | 0,842 | 1,67 | 68,0% |
| Hybrid + reranking | 0,112 | 0,688 | 2,49 | 66,6% |

Model yang dipakai aplikasi adalah Hybrid + reranking. Target HitRate@5 sebesar 0,20 belum tercapai, sedangkan target keberagaman topik dan coverage sudah tercapai. Keterbatasan dan pertimbangan etika dijelaskan di [MODEL_CARD.md](MODEL_CARD.md).

## Menjalankan Proyek

Prasyarat: Python 3.11 atau lebih baru.

```bash
python -m venv .venv
```

Aktifkan virtual environment:

```bash
# Windows
.venv\Scripts\activate

# Linux atau macOS
source .venv/bin/activate
```

Pasang dependensi dan jalankan aplikasi:

```bash
pip install -r requirements.txt
python src/train.py
python -m app.app
```

Buka `http://127.0.0.1:5000`. Artefak model ditulis ke `models/recommender_model.joblib` dan tidak disimpan di Git. Jika artefak belum ada, aplikasi akan membangun model dari dataset v2 saat pertama kali dibutuhkan.

## Endpoint

| Metode | Endpoint | Keterangan |
| --- | --- | --- |
| GET | `/` | Halaman web pencarian dan rekomendasi |
| GET | `/buku?q=kata+kunci` | Pencarian buku dari judul dan deskripsi |
| GET | `/rekomendasi/<id_mhs>` | Lima rekomendasi untuk mahasiswa, misalnya `M001` |
| GET | `/buku/<id_buku>/mirip` | Lima buku serupa, misalnya `B001` |

ID mahasiswa dan ID buku yang tidak dikenal menghasilkan HTTP 404. Jika model belum tersedia, endpoint mengembalikan HTTP 503.

## Pengujian

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

Hasil pengujian QA sebelumnya tercatat di folder [reports/test_results](reports/test_results).

## Struktur Proyek

```text
app/        Aplikasi Flask, API, template, dan aset tampilan
data/       Dataset v2, dataset v3, dan arsip data awal
docs/       Project charter dan dokumen identifikasi kebutuhan pengguna
models/     Lokasi artefak model hasil training (tidak di-commit)
reports/    Hasil evaluasi, analisis, keputusan model, dan laporan QA
src/        Generator data, provider model, training, dan skrip evaluasi
tests/      Pengujian provider model dan skenario aplikasi
```

## Tim

Kelompok 5:

- Project Manager: Naila
- Data Engineer: Naura dan Rendy
- Model Engineer: Rafael
- Integration Engineer: Fikri dan Fadel
- Quality Assurance dan Ethics: Ratu dan Sopi

## Dokumen Pendukung

- [Project Charter Kelompok 5](docs/Project_Charter_Kelompok_5.pdf)
- [Simulasi Wawancara dan Identifikasi Kebutuhan Pengguna](docs/SimulasiWawancaradanIdentifikasiKebutuhanPengguna_Kelompok_5.pdf)
- [Model Card](MODEL_CARD.md)
- [Laporan QA Bagian 2](reports/laporan-qa-bagian-2.md)
- [Laporan QA Bagian 3](reports/laporan-qa-bagian-3.md)

## Catatan Penggunaan

Proyek ini adalah prototipe pembelajaran dan belum ditujukan untuk penggunaan produksi. Dataset bersifat sintetis sehingga hasil evaluasi belum mewakili perilaku peminjaman nyata.
