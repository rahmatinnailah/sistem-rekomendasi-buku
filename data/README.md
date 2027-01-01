# Dokumentasi Data

Seluruh data dalam folder ini bersifat sintetis. ID mahasiswa menggunakan kode anonim dan tidak merujuk pada identitas mahasiswa sebenarnya.

## Dataset

| Folder | Mahasiswa | Buku | Transaksi | Keterangan |
| --- | ---: | ---: | ---: | --- |
| `raw_dataset/` | 40 | 120 | 295 | Arsip data awal, tidak dipakai oleh model utama |
| `datasetv2/` | 200 | 304 | 1.558 | Data utama untuk training, evaluasi, dan aplikasi |
| `datasetv3/` | 250 | 240 | 2.146 | Benchmark sintetis dengan taksonomi subtopik dan pola kelanjutan seri |

## Kolom `katalog_buku.csv`

| Kolom | Tipe | Keterangan |
| --- | --- | --- |
| `id_buku` | string | Kode unik buku, misalnya `B001` |
| `topik` | string | Salah satu dari delapan topik utama |
| `subtopik` | string | Hanya ada di dataset v3 |
| `judul` | string | Judul buku sintetis |
| `deskripsi` | string | Ringkasan isi buku sintetis |

## Kolom `riwayat_pinjam.csv`

| Kolom | Tipe | Keterangan |
| --- | --- | --- |
| `id_mhs` | string | Kode anonim mahasiswa, misalnya `M001` |
| `urutan` | integer | Urutan peminjaman mahasiswa |
| `id_buku` | string | Kode buku yang dipinjam |
| `topik_favorit` | string | Topik favorit sintetis, dipisahkan dengan `|` |

## Topik

Dataset memakai delapan topik: kecerdasan buatan, basis data, jaringan komputer, pemrograman web, rekayasa perangkat lunak, keamanan siber, grafika multimedia, dan matematika komputasi.

## Catatan Privasi

- Tidak ada nama, NIM, email, nomor telepon, atau data pribadi lain di dalam dataset.
- Kolom `topik` hanya dipakai untuk aturan keberagaman dan tampilan kategori.
- Kolom `topik_favorit` hanya dipakai untuk evaluasi, bukan fitur model.
- File database lokal `app/logs.db` tidak disimpan di repositori.
