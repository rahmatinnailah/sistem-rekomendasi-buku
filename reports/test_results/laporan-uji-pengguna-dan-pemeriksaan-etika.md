# LAPORAN UJI COBA PENGGUNA DAN PEMERIKSAAN ETIKA

**Proyek:** Sistem Rekomendasi Buku  
**Tanggal:** 17 Desember 2026  
**Pelaksana:** Shofiyah Tria Desni dan Ratu Fitria 
**Peran:** QA dan Pemeriksaan Etika

## 1. Pendahuluan

Laporan ini disusun sebagai dokumentasi kegiatan uji coba aplikasi dan pemeriksaan aspek etika pada Sistem Rekomendasi Buku. Pemeriksaan dilakukan untuk mengetahui fungsionalitas aplikasi, memastikan bagaimana ID mahasiswa digunakan dalam proses rekomendasi, memeriksa ketersediaan pilihan untuk menonaktifkan personalisasi, serta menilai potensi risiko filter bubble dan bias popularitas.

Kegiatan ini mencakup pengujian aplikasi secara langsung, pemeriksaan kode program, pemeriksaan database pencatatan aktivitas, dan analisis hasil evaluasi model rekomendasi.

## 2. Tujuan Pengujian

Tujuan kegiatan ini adalah:

1. Menguji fungsi rekomendasi buku menggunakan beberapa ID mahasiswa.
2. Memeriksa akses terhadap rekomendasi dan penggunaan ID mahasiswa sebagai identitas samaran.
3. Memeriksa ketersediaan opsi untuk menonaktifkan personalisasi rekomendasi.
4. Menilai potensi risiko filter bubble dan bias popularitas berdasarkan hasil evaluasi model.
5. Menyusun dokumentasi hasil pengujian dan pemeriksaan etika sebagai bahan evaluasi pengembangan aplikasi.

## 3. Metode Pengujian

Pengujian dilakukan melalui beberapa metode berikut:

- **Pengujian fungsional:** mencoba fitur rekomendasi menggunakan ID mahasiswa yang berbeda.
- **Pemeriksaan kode program:** meninjau file HTML dan Python untuk mengetahui mekanisme rekomendasi dan pengaturan personalisasi.
- **Pemeriksaan database:** memeriksa tabel `request_log` untuk mengetahui aktivitas yang tersimpan.
- **Analisis evaluasi model:** membandingkan hasil evaluasi beberapa model berdasarkan HitRate@5, Precision@5 topik, Topik unik/5, dan Coverage.

## 4. Hasil Pengujian dan Pemeriksaan

### 4.1 Uji Coba Aplikasi dengan Pengguna

Pengujian dilakukan secara langsung melalui aplikasi web pada alamat lokal `http://127.0.0.1:5000`.

Hasil pengujian:

| No. | Skenario | Hasil yang Diperoleh | Status |
|---|---|---|---|
| 1 | Memasukkan ID M001 | Sistem menampilkan 5 rekomendasi buku | Berhasil |
| 2 | Memasukkan ID M002 | Sistem menampilkan 5 rekomendasi buku | Berhasil |
| 3 | Memasukkan ID M999 | Sistem menampilkan pesan ID mahasiswa tidak ditemukan | Berhasil |

**Analisis:**

Berdasarkan pengujian awal oleh pelaksana QA, fitur rekomendasi berhasil memberikan hasil untuk ID mahasiswa yang dikenali. Sementara itu, ID yang tidak dikenali ditolak dengan pesan bahwa ID mahasiswa tidak ditemukan.

Selain pengujian oleh pelaksana QA, dilakukan juga uji coba langsung dengan lima pengguna. Setiap pengguna mencoba aplikasi menggunakan ID mahasiswa yang berbeda, yaitu M001, M002, M003, M004, dan M005.

**Hasil Uji Coba Lima Pengguna:**

| No. | Aspek yang Diuji | Hasil |
|---|---|---|
| 1 | Penggunaan ID mahasiswa | Lima pengguna menggunakan ID M001–M005 |
| 2 | Pencarian buku | Berhasil |
| 3 | Menampilkan rekomendasi | Berhasil, lima rekomendasi muncul |
| 4 | Fitur buku serupa | Berhasil dicoba |
| 5 | Penilaian rekomendasi | Menarik dan beragam |
| 6 | Kendala penggunaan | Tidak ada kendala yang dilaporkan |

**Analisis Hasil Uji Pengguna:**

Berdasarkan rangkuman jawaban dari lima pengguna, seluruh pengguna berhasil mencoba fitur pencarian buku, menampilkan rekomendasi, dan melihat buku serupa. Mereka juga memberikan penilaian positif terhadap rekomendasi yang ditampilkan karena dianggap menarik dan beragam. Selama pengujian, tidak ada kendala yang dilaporkan.

Hasil ini menunjukkan bahwa fitur utama aplikasi dapat digunakan oleh pengguna yang mencoba secara langsung.

### 4.2 Pemeriksaan Akses Rekomendasi dan Privasi ID Nama Samaran

Pemeriksaan dilakukan terhadap kode `app.py` dan `database.py`, serta database `app/logs.db`.

Hasil pemeriksaan:

1. Sistem menggunakan ID mahasiswa seperti M001 dan M002 dalam proses permintaan rekomendasi.
2. Endpoint rekomendasi mengembalikan informasi `id_mhs` bersama hasil rekomendasi.
3. Tabel `request_log` menyimpan waktu permintaan, jenis operasi, kode status, dan jumlah hasil.
4. Tabel `request_log` tidak menyimpan ID mahasiswa maupun nama mahasiswa secara langsung.

Contoh aktivitas yang ditemukan dalam database:

| Aktivitas | Kode Status | Jumlah Hasil |
|---|---:|---:|
| student_recommendations | 200 | 5 |
| student_recommendations | 404 | 0 |
| similar_books | 200 | 5 |
| book_search | 200 | 20 |

**Analisis:**

Penggunaan ID samaran dapat mengurangi paparan identitas langsung mahasiswa. Selain itu, pencatatan aktivitas tidak menyimpan ID mahasiswa atau nama secara langsung.

Namun, ID samaran tetap dapat menjadi pengenal yang memungkinkan data dikaitkan dengan mahasiswa apabila tersedia data pemetaan ID. Respons endpoint yang mengembalikan ID mahasiswa juga perlu diperhatikan.

Pemeriksaan kode yang dilakukan belum membuktikan adanya mekanisme autentikasi dan pembatasan akses yang memadai. Oleh karena itu, aspek kontrol akses masih perlu ditinjau lebih lanjut.

### 4.3 Pemeriksaan Opsi Menonaktifkan Personalisasi

Pemeriksaan dilakukan terhadap file HTML dan Python dalam proyek menggunakan pencarian kata kunci yang berkaitan dengan personalisasi, opt-out, dan penonaktifan fitur.

Hasil pemeriksaan:

- Belum ditemukan tombol atau pengaturan untuk menonaktifkan personalisasi pada halaman aplikasi.
- Belum ditemukan mekanisme opt-out pada file program yang diperiksa.
- Pengguna belum terlihat memiliki pilihan untuk menggunakan rekomendasi tanpa personalisasi.

**Analisis:**

Belum tersedianya opsi menonaktifkan personalisasi menjadi salah satu kekurangan dari sisi kendali pengguna. Pengguna sebaiknya diberikan pilihan untuk menggunakan rekomendasi yang dipersonalisasi atau rekomendasi umum.

**Rekomendasi:**

Menambahkan pengaturan yang memungkinkan pengguna memilih untuk menonaktifkan personalisasi sehingga pengguna memiliki kendali lebih besar terhadap penggunaan riwayat peminjaman dalam menghasilkan rekomendasi.

### 4.4 Penilaian Risiko Filter Bubble dan Bias Popularitas

Penilaian dilakukan menggunakan hasil evaluasi model versi 2 dengan membandingkan empat konfigurasi model rekomendasi.

Hasil evaluasi:

| Model | HitRate@5 | Precision@5 Topik | Topik Unik/5 | Coverage |
|---|---:|---:|---:|---:|
| Populer (fixed) | 0,155 | 0,142 | 4,00 | 0,036 |
| TF-IDF unigram | 0,035 | 0,874 | 1,48 | 0,730 |
| TF-IDF n-gram (1,2) | 0,060 | 0,865 | 1,57 | 0,730 |
| TF-IDF judul x2 | 0,040 | 0,806 | 1,94 | 0,743 |

**A. Risiko Filter Bubble**

Berdasarkan nilai topik unik, model TF-IDF unigram menghasilkan rata-rata 1,48 topik unik dari lima rekomendasi, sedangkan TF-IDF n-gram menghasilkan 1,57 dan TF-IDF judul x2 menghasilkan 1,94.

Sebagai perbandingan, model populer menghasilkan rata-rata 4 topik unik.

Hasil tersebut menunjukkan bahwa model berbasis konten cenderung menghasilkan rekomendasi dengan variasi topik lebih rendah. Kondisi ini berpotensi menimbulkan filter bubble karena pengguna dapat lebih sering menerima rekomendasi dari topik yang serupa.

**B. Risiko Bias Popularitas**

Model populer memiliki nilai Coverage sebesar 0,036 atau 3,6%. Sementara itu, model TF-IDF memiliki Coverage antara 73% hingga 74,3%.

Perbedaan tersebut menunjukkan bahwa model populer memiliki cakupan katalog yang jauh lebih rendah dibandingkan model TF-IDF. Hal ini mengindikasikan bahwa rekomendasi berbasis popularitas cenderung terkonsentrasi pada sebagian kecil katalog buku.

**Kesimpulan analisis:**

Hasil evaluasi menunjukkan adanya potensi risiko filter bubble pada model berbasis konten karena keragaman topiknya lebih rendah. Sementara itu, model populer menunjukkan cakupan katalog yang rendah sehingga terdapat potensi konsentrasi rekomendasi pada buku tertentu.

Perlu diperhatikan bahwa hasil ini merupakan indikator teknis berdasarkan metrik evaluasi, bukan bukti langsung bahwa pengguna telah mengalami filter bubble atau ketidakpuasan terhadap rekomendasi.

Selain itu, hasil evaluasi versi 2 membandingkan beberapa konfigurasi model dan tidak secara langsung mengukur seluruh perilaku model hybrid yang digunakan dalam aplikasi.

## 5. Ringkasan Temuan

Berdasarkan seluruh kegiatan pengujian dan pemeriksaan, diperoleh ringkasan berikut:

| No. | Aspek Pemeriksaan | Hasil |
|---|---|---|
| 1 | Uji coba rekomendasi | Berhasil untuk ID M001–M005; ID M999 ditolak |
| 2 | Uji coba lima pengguna | Seluruh pengguna berhasil mencoba pencarian, rekomendasi, dan buku serupa |
| 3 | Penilaian pengguna | Rekomendasi dinilai menarik dan beragam; tidak ada kendala yang dilaporkan |
| 4 | Privasi ID dan pencatatan aktivitas | ID tidak disimpan langsung dalam tabel request_log, tetapi masih muncul pada respons endpoint |
| 5 | Opsi menonaktifkan personalisasi | Belum ditemukan |
| 6 | Risiko filter bubble | Terdapat indikasi keragaman topik yang lebih rendah pada model TF-IDF |
| 7 | Risiko bias popularitas | Model populer memiliki cakupan katalog yang rendah |

## 6. Rekomendasi Perbaikan

Berdasarkan hasil pemeriksaan, beberapa rekomendasi yang dapat dipertimbangkan adalah:

1. Menambahkan opsi untuk menonaktifkan personalisasi agar pengguna memiliki kendali terhadap penggunaan riwayat peminjaman.
2. Meninjau kembali mekanisme autentikasi dan pembatasan akses terhadap endpoint rekomendasi.
3. Mempertimbangkan strategi peningkatan keragaman topik agar rekomendasi tidak terlalu berulang.
4. Memperhatikan pemerataan kesempatan buku untuk muncul dalam hasil rekomendasi.
5. Melakukan uji coba lanjutan dengan melibatkan pengguna secara langsung untuk memperoleh masukan mengenai kemudahan penggunaan dan kualitas rekomendasi.

## 7. Kesimpulan

Berdasarkan hasil pengujian dan pemeriksaan etika, aplikasi Sistem Rekomendasi Buku telah berhasil menjalankan fungsi rekomendasi untuk ID mahasiswa yang dikenali dan menolak ID yang tidak ditemukan.

Uji coba juga telah dilakukan terhadap lima pengguna menggunakan ID M001–M005. Seluruh pengguna berhasil mencoba fitur pencarian buku, rekomendasi, dan buku serupa. Mereka memberikan tanggapan positif terhadap rekomendasi yang ditampilkan dan tidak melaporkan kendala selama pengujian.

Pencatatan aktivitas melalui database `request_log` juga telah berjalan. Namun, masih terdapat beberapa aspek yang perlu diperhatikan, yaitu belum ditemukannya opsi untuk menonaktifkan personalisasi, perlunya pemeriksaan lebih lanjut terhadap kontrol akses, serta adanya indikasi risiko filter bubble dan konsentrasi rekomendasi berdasarkan popularitas.

Secara keseluruhan, pengujian lima pengguna memberikan masukan positif terhadap penggunaan aplikasi. Hasil pemeriksaan etika tetap menjadi bahan evaluasi untuk meningkatkan kualitas, transparansi, privasi, dan keadilan sistem rekomendasi buku.

---

**Catatan:** Laporan ini disusun berdasarkan pengujian aplikasi oleh pelaksana QA, uji coba langsung dengan lima pengguna, pemeriksaan kode serta data evaluasi yang tersedia sampai 17 Desember 2026.