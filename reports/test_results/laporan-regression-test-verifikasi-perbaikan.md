# LAPORAN REGRESSION TEST DAN VERIFIKASI PERBAIKAN

**Proyek:** Sistem Rekomendasi Buku  
**Tanggal:** 17 Desember 2026  
**Pelaksana:** Ratu Fitria  dan Shofiyah Tria Desni
**Peran:** Quality Assurance (QA)

## 1. Tujuan Pengujian

Pengujian ini dilakukan untuk memastikan fitur utama sistem rekomendasi buku masih berjalan dengan baik setelah perubahan dan pengembangan sebelumnya. Pengujian juga bertujuan memeriksa apakah sistem dapat memberikan respons yang sesuai ketika menerima data yang valid maupun ID yang tidak ditemukan.

## 2. Metode Pengujian

Pengujian dilakukan menggunakan dua metode:

1. **Automated Testing**, yaitu menjalankan seluruh pengujian otomatis menggunakan Pytest.
2. **Manual Regression Testing**, yaitu menguji endpoint aplikasi menggunakan Flask Test Client dengan model rekomendasi yang tersedia pada proyek.

Pengujian dilakukan pada aplikasi lokal menggunakan database pengujian agar tidak mengubah database utama proyek.

## 3. Hasil Automated Testing

Pengujian otomatis dilakukan dengan perintah:

```powershell
python -m pytest -q
```

Hasil pengujian:

```text
19 passed in 3.64s
```

Berdasarkan hasil tersebut, seluruh 19 pengujian otomatis berhasil dijalankan tanpa ada pengujian yang gagal.

## 4. Verifikasi Model Rekomendasi

Sebelum melakukan pengujian endpoint, dilakukan pemeriksaan terhadap file model pada folder `models`.

Hasil pemeriksaan menunjukkan bahwa file `recommender_model.joblib` tersedia dengan ukuran 151.504 byte.

Model tersebut kemudian digunakan melalui aplikasi Flask untuk menguji fitur pencarian, rekomendasi buku, dan buku serupa.

## 5. Hasil Manual Regression Testing

### 5.1 Pengujian Fitur Pencarian Buku

Pengujian dilakukan menggunakan dua kata kunci:

| Kata Kunci | Status HTTP | Jumlah Hasil | Keterangan |
|---|---:|---:|---|
| diagram | 200 | 20 buku | Berhasil menampilkan hasil pencarian |
| python | 200 | 0 buku | Tidak ditemukan buku yang cocok |

Hasil pengujian menunjukkan bahwa endpoint pencarian dapat memberikan respons dengan baik. Kata kunci `python` tidak menghasilkan buku, tetapi endpoint tetap memberikan status 200. Hal ini dicatat sebagai hasil pencarian tanpa kecocokan, bukan sebagai kegagalan endpoint.

### 5.2 Pengujian Rekomendasi Buku

Pengujian dilakukan menggunakan ID mahasiswa `M001`.

Hasil pengujian:

- Status HTTP: 200.
- Jumlah rekomendasi: 5 buku.
- Jumlah kategori berbeda: 3 kategori.
- Maksimal buku dari satu kategori: 3 buku.

Daftar rekomendasi yang dihasilkan:

| ID Buku | Judul | Kategori | Skor |
|---|---|---|---:|
| B171 | Ringkas Panduan Seri 19 | Rekayasa Perangkat Lunak | 0.8589 |
| B189 | Dasar Ringkas Seri 37 | Rekayasa Perangkat Lunak | 0.6895 |
| B170 | Panduan Ringkas Seri 18 | Rekayasa Perangkat Lunak | 0.6735 |
| B148 | Panduan Ringkas Seri 34 | Pemrograman Web | 0.5765 |
| B214 | Kajian Panduan Seri 24 | Keamanan Siber | 0.5345 |

Hasil tersebut menunjukkan bahwa sistem berhasil memberikan lima rekomendasi buku untuk mahasiswa yang diuji. Rekomendasi juga terdiri dari tiga kategori berbeda dan tidak melebihi batas maksimal tiga buku untuk satu kategori.

### 5.3 Pengujian Fitur Buku Serupa

Pengujian dilakukan menggunakan ID buku `B001`.

Hasil pengujian:

- Status HTTP: 200.
- Jumlah buku serupa: 5 buku.
- Buku sumber `B001` tidak muncul kembali dalam hasil rekomendasi.

Fitur buku serupa berhasil memberikan lima hasil rekomendasi tanpa memasukkan kembali buku yang sedang dijadikan acuan.

### 5.4 Pengujian ID yang Tidak Dikenal

Pengujian dilakukan untuk memastikan sistem dapat menangani ID yang tidak tersedia.

| Skenario | Status HTTP | Hasil |
|---|---:|---|
| Mahasiswa `M999` | 404 | Sesuai harapan |
| Buku `B999` | 404 | Sesuai harapan |

Untuk mahasiswa `M999`, sistem memberikan respons bahwa mahasiswa tidak ditemukan. Sementara itu, untuk buku `B999`, sistem memberikan respons `unknown_book` dengan pesan bahwa ID buku tidak ditemukan.

Kedua skenario tersebut menunjukkan bahwa sistem dapat menangani ID yang tidak dikenal dengan respons yang sesuai.

## 6. Rekapitulasi Hasil Pengujian

| No. | Skenario Pengujian | Hasil |
|---|---|---|
| 1 | Automated Testing | 19 pengujian berhasil |
| 2 | Pencarian buku dengan kata kunci `diagram` | Berhasil |
| 3 | Pencarian buku dengan kata kunci `python` | Berhasil, tidak ada hasil yang cocok |
| 4 | Rekomendasi buku mahasiswa M001 | Berhasil, 5 rekomendasi |
| 5 | Buku serupa B001 | Berhasil, 5 hasil |
| 6 | ID mahasiswa M999 | Berhasil, respons 404 |
| 7 | ID buku B999 | Berhasil, respons 404 |

## 7. Kesimpulan

Berdasarkan hasil regression test, seluruh 19 pengujian otomatis berhasil dijalankan. Pengujian manual juga menunjukkan bahwa fitur pencarian, rekomendasi buku, dan buku serupa dapat memberikan respons sesuai dengan skenario yang diuji.

Sistem juga dapat menangani ID mahasiswa dan buku yang tidak dikenal dengan memberikan respons 404.

Secara keseluruhan, fitur-fitur yang diuji berjalan dengan baik pada saat pengujian. Namun, hasil ini hanya membuktikan skenario yang telah diperiksa dan belum dapat dijadikan bukti bahwa seluruh kemungkinan bug telah diperbaiki.

## 8. Catatan dan Rekomendasi

1. Pengujian otomatis perlu tetap dijalankan setiap kali terdapat perubahan pada kode program.
2. Pengujian menggunakan model nyata perlu dilakukan agar hasilnya tidak hanya bergantung pada pengujian dengan model simulasi.
3. Pencarian dengan kata kunci yang tidak menghasilkan buku perlu tetap diperhatikan agar pengguna memahami bahwa tidak ada buku yang cocok.
4. Jika terdapat perbaikan kode baru, pengujian ulang perlu dilakukan untuk memastikan perbaikan tersebut tidak menyebabkan masalah pada fitur lainnya.

**Status Pengujian:** Regression test berhasil untuk seluruh skenario yang telah diuji.