# Laporan Pengujian Enam Skenario Aplikasi Sistem Rekomendasi Buku

**PIC QA:** Ratu dan Sopi  
**Tanggal pengujian Ratu:** 16 Desember 2026  
**Lingkungan:** Windows, Python 3.14.7, Flask, SQLite  
**Dataset:** Dataset v2

## 1. Tujuan Pengujian

Pengujian dilakukan untuk memastikan fitur utama aplikasi Sistem Rekomendasi Buku berjalan sesuai fungsinya. Pengujian mencakup rekomendasi mahasiswa aktif, cold start, penanganan ID tidak dikenal, rekomendasi buku serupa, keberagaman rekomendasi, dan penyimpanan request log.

Pengujian dilakukan oleh Ratu dan Sopi pada lingkungan lokal masing-masing. Hasil keduanya kemudian dibandingkan untuk melihat konsistensi sistem.

## 2. Persiapan Pengujian

Pengujian menggunakan Dataset v2 yang tersedia pada repository.

Hasil pemeriksaan dataset:
 
| Komponen | Jumlah |
|---|---:|
| Buku | 304 |
| Mahasiswa unik | 200 |
| Transaksi peminjaman | 1.558 |
| Kategori buku | 8 |

Ratu melakukan pelatihan model secara lokal menggunakan perintah:

`python src/train.py --data data/datasetv2 --out models/recommender_model.joblib`

Hasil pelatihan menunjukkan bahwa model berhasil dibuat dan disimpan secara lokal. Provider aplikasi juga berhasil dimuat.

Model hasil pelatihan lokal tidak dimasukkan ke repository.

## 3. Hasil Pengujian Ratu

Pengujian dilakukan melalui Flask Test Client menggunakan database pengujian lokal.

| No. | Skenario | Hasil Aktual | Status |
|---|---|---|---|
| 1 | Mahasiswa aktif M001 | HTTP 200, menghasilkan 5 rekomendasi. | PASS |
| 2 | Cold start M999 | HTTP 200, menghasilkan 5 rekomendasi berdasarkan popularitas. | PASS |
| 3 | ID mahasiswa tidak dikenal M999 | HTTP 404, pesan ID mahasiswa tidak ditemukan. | PASS |
| 4 | Buku serupa B001 | HTTP 200, menghasilkan 5 rekomendasi buku serupa. | PASS |
| 5 | Keberagaman rekomendasi | 5 buku terdiri dari 3 kategori berbeda. | PASS |
| 6 | Penyimpanan request log | 6 permintaan tercatat saat pemeriksaan database dilakukan. | PASS |

### 3.1 Detail Pengujian Ratu

**Mahasiswa aktif M001**

- Status HTTP: 200
- Jumlah rekomendasi: 5 buku.
- Sistem berhasil memberikan rekomendasi berdasarkan riwayat peminjaman.

**Cold start**

- Status HTTP: 200
- Jumlah rekomendasi: 5 buku.
- Alasan rekomendasi: populer di kalangan mahasiswa.

Pengujian menggunakan M999 yang didaftarkan sementara sebagai mahasiswa tanpa riwayat melalui provider pengujian.

Catatan: Seluruh 200 mahasiswa pada dataset asli sudah memiliki riwayat peminjaman. Oleh karena itu, pengujian cold start dilakukan dengan data uji sementara, bukan mahasiswa tanpa riwayat dari dataset asli.

**ID mahasiswa tidak dikenal**

- ID pengujian: M999 pada model asli.
- Status HTTP: 404.
- Kode kesalahan: `unknown_student`.
- Pesan: ID mahasiswa tidak ditemukan.

**Buku serupa B001**

- Status HTTP: 200.
- Jumlah rekomendasi: 5 buku.
- Sistem berhasil menampilkan buku yang memiliki kemiripan judul dan deskripsi.

**Keberagaman rekomendasi M001**

| Kategori | Jumlah Buku |
|---|---:|
| Rekayasa perangkat lunak | 3 |
| Pemrograman web | 1 |
| Keamanan siber | 1 |
| **Total** | **5** |

Terdapat 3 kategori unik. Rekomendasi sudah mencakup beberapa kategori, tetapi masih didominasi oleh rekayasa perangkat lunak.

**Penyimpanan request log**

Pemeriksaan database `qa_test_endpoint.db` menghasilkan 6 catatan permintaan saat pemeriksaan dilakukan.

| Operasi | Jumlah |
|---|---:|
| student_recommendations | 4 |
| similar_books | 1 |
| book_search | 1 |
| **Total** | **6** |

Seluruh catatan tersebut memiliki informasi operasi, status HTTP, dan jumlah hasil.

## 4. Hasil Pengujian Sopi

Berdasarkan hasil pengujian yang dibagikan Sopi, pengujian dilakukan pada lingkungan Windows menggunakan Python 3.14.7, Flask 3.1.3, SQLite, dan Dataset v2.

| No. | Skenario | Hasil Aktual | Status |
|---|---|---|---|
| 1 | Mahasiswa aktif M001 | Menghasilkan 5 rekomendasi buku. | PASS |
| 2 | Cold start | Dikonfirmasi berhasil pada pengujian ulang bersama Ratu. | PASS* |
| 3 | ID mahasiswa tidak dikenal | ID MAHASISWA999 menghasilkan HTTP 404. | PASS |
| 4 | Buku serupa B001 | Menghasilkan 5 rekomendasi buku serupa. | PASS |
| 5 | Keberagaman rekomendasi | 5 buku terdiri dari 3 kategori, maksimal 3 buku per kategori. | PASS |
| 6 | Penyimpanan request log | Aktivitas permintaan berhasil dicatat dalam SQLite. | PASS |

### 4.1 Detail Pengujian Sopi

**Mahasiswa aktif M001**

Sopi memperoleh 5 rekomendasi yang sama dengan hasil Ratu.

| ID Buku | Kategori | Skor |
|---|---|---:|
| B171 | Rekayasa perangkat lunak | 0.8589 |
| B189 | Rekayasa perangkat lunak | 0.6895 |
| B170 | Rekayasa perangkat lunak | 0.6735 |
| B148 | Pemrograman web | 0.5765 |
| B214 | Keamanan siber | 0.5345 |

**Cold start**

Sopi mengonfirmasi bahwa pengujian ulang bersama Ratu menghasilkan PASS. Detail perintah dan output pengujian mandiri Sopi belum tersedia dalam bukti yang dibagikan.

**ID mahasiswa tidak dikenal**

- ID pengujian: MAHASISWA999.
- Status HTTP: 404.
- Kode kesalahan: `unknown_student`.
- Pesan: ID mahasiswa tidak ditemukan.

**Buku serupa B001**

Sistem menghasilkan lima buku serupa:
- B038
- B027
- B025
- B008
- B015

**Keberagaman rekomendasi**

Hasil rekomendasi M001 terdiri dari tiga kategori berbeda. Jumlah buku pada setiap kategori tidak melebihi tiga buku.

**Penyimpanan request log**

Sopi memeriksa database `app/logs.db` dan melaporkan adanya 9 catatan aktivitas.

Bukti yang dibagikan mencakup beberapa operasi `similar_books` dan `student_recommendations`, termasuk permintaan yang menghasilkan HTTP 404.

## 5. Perbandingan Hasil Pengujian Ratu dan Sopi

| No. | Skenario | Ratu | Sopi | Perbandingan |
|---|---|---|---|---|
| 1 | Mahasiswa aktif | 5 rekomendasi, HTTP 200 | 5 rekomendasi, HTTP 200 | Konsisten |
| 2 | Cold start | 5 rekomendasi, HTTP 200 | Dikonfirmasi PASS | Perlu bukti detail Sopi |
| 3 | ID tidak dikenal | HTTP 404 | HTTP 404 | Konsisten |
| 4 | Buku serupa | 5 rekomendasi, HTTP 200 | 5 rekomendasi | Konsisten |
| 5 | Keberagaman | 3 kategori unik | 3 kategori unik | Konsisten |
| 6 | Penyimpanan log | 6 catatan saat diperiksa | 9 catatan dilaporkan | Berhasil pada keduanya |

### 5.1 Analisis Perbandingan

Berdasarkan hasil yang tersedia, pengujian Ratu dan Sopi menunjukkan hasil yang cukup konsisten.

Pada pengujian mahasiswa aktif M001, keduanya memperoleh lima rekomendasi buku yang sama. Keberagaman rekomendasi juga menunjukkan tiga kategori berbeda dengan batas maksimal tiga buku per kategori.

Penanganan ID mahasiswa tidak dikenal dan endpoint buku serupa juga memberikan hasil sesuai fungsi yang diharapkan.

Jumlah log pada kedua laptop berbeda karena database dan aktivitas pengujian dilakukan secara terpisah. Perbedaan jumlah tersebut tidak langsung menunjukkan adanya kesalahan sistem.

Pengujian cold start berhasil pada pengujian Ratu melalui data uji sementara. Sopi juga mengonfirmasi hasil PASS, tetapi bukti output detailnya belum tersedia untuk dibandingkan secara langsung.

## 6. Pengujian Tambahan

Selain enam skenario utama, Ratu melakukan dua pengujian tambahan.

| No. | Pengujian | Hasil | Status |
|---|---|---|---|
| 1 | Pencarian buku | HTTP 200, menghasilkan 20 buku. | PASS |
| 2 | ID buku tidak dikenal B999 | HTTP 404, kode `unknown_book`. | PASS |

Pengujian tambahan ini menunjukkan bahwa fitur pencarian dan penanganan ID buku yang tidak ditemukan juga berjalan sesuai harapan.

## 7. Kesimpulan

Berdasarkan hasil pengujian yang dilakukan oleh Ratu dan Sopi, enam skenario utama telah diperiksa dan menunjukkan hasil PASS berdasarkan bukti yang tersedia.

Aplikasi berhasil memberikan rekomendasi kepada mahasiswa aktif, menangani kondisi cold start melalui pengujian, memberikan respons yang sesuai untuk ID tidak dikenal, menampilkan buku serupa, menghasilkan rekomendasi dari beberapa kategori, serta menyimpan aktivitas permintaan ke database.

Hasil rekomendasi untuk mahasiswa M001 juga menunjukkan konsistensi antara kedua penguji. Meskipun demikian, distribusi kategori masih didominasi oleh rekayasa perangkat lunak sehingga keberagaman rekomendasi tetap perlu diperhatikan.

Pengujian cold start menggunakan data uji sementara karena seluruh mahasiswa pada dataset asli telah memiliki riwayat peminjaman. Selain itu, bukti detail pengujian cold start mandiri Sopi masih perlu dilengkapi.

Secara keseluruhan, hasil pengujian memberikan bukti bahwa fitur-fitur utama aplikasi telah berjalan sesuai skenario yang diuji.

---

**Catatan dokumentasi:** Hasil Ratu dan Sopi dicatat berdasarkan output serta rekap pengujian yang dibagikan. Jumlah log merupakan hasil pemeriksaan database lokal masing-masing, bukan jumlah log gabungan.