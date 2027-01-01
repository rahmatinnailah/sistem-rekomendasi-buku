# Model Card – Sistem Rekomendasi Buku Perpustakaan Informatika

## 1. Informasi Model

- **Nama proyek:** Sistem Rekomendasi Buku Perpustakaan Informatika
- **Kelompok:** 5
- **Jenis model:** Sistem rekomendasi berbasis konten dan popularitas (Hybrid).
- **Model yang dipilih berdasarkan evaluasi:** Hybrid + reranking.
- **Versi data:** Dataset v2 (data utama). Dataset v3 dipakai sebagai benchmark sintetis tambahan (lihat bagian 5).
- **Artefak model:** dibangun dengan `python src/train.py` dari `data/datasetv2/` dan dimuat aplikasi dari `models/recommender_model.joblib`.
- **Penanggung jawab model:** Model Engineer. **Terakhir diperbarui:** 17 Des 2026.

## 2. Tujuan Model

Model ini dibuat untuk membantu mahasiswa menemukan buku yang sesuai dengan minat dan riwayat peminjaman mereka. Sistem memberikan rekomendasi hingga 5 buku yang belum pernah dipinjam oleh mahasiswa.

## 3. Data yang Digunakan

Dataset yang digunakan merupakan data sintetis, dengan rincian:

- Dataset v2: 200 mahasiswa, 304 buku, 1.558 transaksi peminjaman.
- Data katalog berisi ID buku, topik, judul, dan deskripsi.
- Data riwayat berisi ID mahasiswa, urutan peminjaman, ID buku, dan topik favorit.
- Benchmark v3 (tambahan): 250 mahasiswa, 240 buku dengan taksonomi 8 topik, 24 sub-topik, dan 120 fokus (Jilid 1 dan 2); berisi pola kelanjutan seri dan pergeseran minat.

ID mahasiswa menggunakan kode anonim. Kolom topik dan topik favorit tidak dipakai untuk membentuk vektor TF-IDF maupun skor kemiripan. Label `topik` dipakai pada aturan keberagaman (reranking), pada tampilan kategori buku, dan pada evaluasi; topik favorit hanya dipakai untuk evaluasi.

## 4. Cara Kerja Model

Model Hybrid menggabungkan dua pendekatan:

1. **Content-based filtering:** Menggunakan TF-IDF dan cosine similarity antara profil riwayat mahasiswa (rata-rata vektor buku yang pernah dipinjam) dan setiap buku.
2. **Popularity-based:** Menambahkan popularitas buku berdasarkan riwayat peminjaman, dinormalisasi dan dikalikan bobot 0,3.

Model Hybrid + reranking menambahkan aturan keberagaman, yaitu membatasi maksimal 3 buku dari topik yang sama dalam 5 rekomendasi. Aturan ini hanya berlaku untuk rekomendasi personal, bukan untuk pencarian atau buku serupa.

Perilaku lain:

- Mahasiswa terdaftar tanpa riwayat peminjaman mendapat rekomendasi populer.
- ID mahasiswa atau ID buku yang tidak dikenal ditolak (kode 404).
- Setiap rekomendasi menyertakan alasan singkat (misalnya "mirip dengan buku yang pernah Anda pinjam").
- Bobot popularitas (0,3) dan batas 3 buku per topik ditetapkan di awal dan belum dituning.

## 5. Hasil Evaluasi

Pengujian dilakukan menggunakan 5 seed dengan metode leave-one-out (peminjaman terakhir setiap mahasiswa disembunyikan).

**Dataset v2, rata-rata 5 seed:**

| Model                                     | HitRate@5 | Precision@5 topik | Topik unik/5 |  Coverage |
| ----------------------------------------- | --------: | ----------------: | -----------: | --------: |
| Populer                                   |     0,154 |             0,135 |         3,78 |      3,6% |
| TF-IDF                                    |     0,044 |             0,892 |         1,42 |     73,2% |
| Hybrid                                    |     0,111 |             0,842 |         1,67 |     68,0% |
| **Hybrid + reranking (dipakai aplikasi)** | **0,112** |         **0,688** |     **2,49** | **66,6%** |

Target proyek:

- HitRate@5 ≥ 0,20: belum tercapai.
- Topik unik/5 ≥ 1,5: tercapai.
- Coverage ≥ 30%: tercapai.

**Analisis kesalahan (v2, model aplikasi):** 23 dari 200 mahasiswa mendapat hit. Hampir semua hit (21 dari 23) mengenai buku di kuartil peminjaman tertinggi.

**Benchmark v3 (5 seed):** HitRate@5 sebesar 0,41 (Hybrid + reranking) sampai 0,48 (dengan peluruhan riwayat 0,8). Karena pola kelanjutan seri ditanam di generator dan menyumbang sekitar 50% hit, angka ini menunjukkan model dapat memanfaatkan sinyal bila tersedia, bukan akurasi pada koleksi nyata.

## 6. Kelebihan Model

- Menggabungkan kemiripan isi buku dan popularitas.
- Dapat memberikan rekomendasi untuk mahasiswa terdaftar tanpa riwayat peminjaman.
- Menghindari rekomendasi buku yang sudah pernah dipinjam.
- Reranking meningkatkan keberagaman topik (1,67 menjadi 2,49 topik unik per 5 rekomendasi pada v2).
- Sudah terintegrasi dengan aplikasi Flask dan diuji secara otomatis (kontrak provider dan skenario aplikasi).

## 7. Keterbatasan Model

- Dataset berupa data sintetis sehingga belum tentu mewakili perilaku peminjaman sebenarnya.
- Target HitRate@5 ≥ 0,20 belum tercapai pada dataset v2 (0,112).
- **Bias popularitas:** pada v2, 34% buku tidak pernah direkomendasikan kepada siapa pun dan 10 buku teratas menempati sekitar 34% dari seluruh slot rekomendasi.
- **Filter bubble sisa:** reranking mengurangi keterpusatan topik tetapi tidak menghilangkannya. Pada v2, 43,5% daftar rekomendasi hanya berisi dua topik atau kurang, hanya 11,9% rekomendasi berasal dari topik yang belum pernah dipinjam mahasiswa, dan 59% daftar tidak memuat satu pun topik baru. Ini ukuran statis; efek yang menumpuk dari waktu ke waktu belum diukur.
- **Parameter tetap:** bobot popularitas 0,3 dan peluruhan riwayat 1,0 (tanpa peluruhan) tidak optimal untuk semua karakteristik data. Pada benchmark v3, bobot 0,3 menurunkan HitRate bila tanpa peluruhan; pada v2 bobot yang lebih besar tampak lebih baik (eksplorasi pada data uji).
- **Cold start satu buku:** untuk mahasiswa dengan satu buku riwayat, popularitas memberi HitRate lebih tinggi (0,20 vs 0,06) tetapi dengan relevansi topik dan coverage yang jauh lebih rendah. Hal ini belum ditangani.
- Pencarian buku terbatas pada kecocokan kata di judul dan deskripsi.
- Pengujian dengan pengguna eksternal belum dilakukan; uji manual baru oleh tim.

## 8. Pertimbangan Etika

- Menggunakan ID mahasiswa berbentuk pseudonim dan tidak menggunakan nama asli. ID berurutan (M001 dan seterusnya) mudah ditebak, dan tidak ada autentikasi, sehingga siapa pun dapat meminta rekomendasi untuk ID tertentu. Ini dapat diterima untuk prototipe lokal dengan data sintetis, tetapi tidak untuk data nyata.
- Artefak model menyimpan seluruh riwayat peminjaman. Pada data nyata, artefak harus diperlakukan sebagai data pribadi dan tidak dibagikan atau disimpan di repository.
- Label topik tidak dipakai sebagai fitur kemiripan; penggunaannya terbatas pada aturan keberagaman, tampilan kategori, dan evaluasi.
- Logging aplikasi dirancang hanya menyimpan metadata (waktu, jenis operasi, kode status, jumlah hasil), bukan identitas atau judul buku.
- Risiko bias popularitas dan filter bubble tercatat pada bagian 7. Rekomendasi masih dapat berpusat pada buku atau topik tertentu.
- Kendali pengguna: belum ada opsi menonaktifkan personalisasi. Pencarian dan buku serupa dapat dipakai tanpa riwayat, tetapi belum ada daftar rekomendasi umum yang dapat dipilih pengguna.

## 9. Penggunaan yang Disarankan

Model ditujukan sebagai prototipe sistem rekomendasi buku untuk lingkungan pembelajaran Informatika. Model belum ditujukan untuk penggunaan produksi atau pengambilan keputusan penting tanpa pengujian lebih lanjut, dan tidak boleh dipakai dengan data peminjaman nyata tanpa izin pengelola perpustakaan.

## 10. Rencana Pengembangan

- Menambahkan opsi menonaktifkan personalisasi (rekomendasi umum dengan batas per topik) dan menyepakatinya dalam kontrak aplikasi.
- Memilih bobot popularitas dan peluruhan riwayat secara otomatis lewat data validasi.
- Menguji alternatif keberagaman (batas 2 buku per topik, satu slot eksplorasi) dan mengukur biayanya terhadap akurasi.
- Mensimulasikan efek rekomendasi dari waktu ke waktu untuk menilai filter bubble yang sesungguhnya.
- Menguji model menggunakan data peminjaman yang lebih realistis dan memiliki izin penggunaan.
- Menambahkan autentikasi dan pembatasan akses sebelum dipakai di luar prototipe.
- Melakukan uji coba dengan pengguna eksternal.
