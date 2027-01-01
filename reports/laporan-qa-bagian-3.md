Laporan QA Bagian 3: Pemeriksaan dan Dokumentasi Model Card



Proyek: Sistem Rekomendasi Buku Perpustakaan Informatika  

PIC: Ratu dan Sopi  

Tanggal: 14 Desember 2026



1\. Tujuan Pemeriksaan



Pada bagian ini, kami memeriksa dokumentasi Model Card untuk memastikan informasi mengenai model rekomendasi buku sudah dijelaskan dengan lengkap.



Pemeriksaan dilakukan terhadap tujuan model, data yang digunakan, cara kerja, hasil evaluasi, keterbatasan, risiko bias, dan penggunaan model yang disarankan.



2\. Informasi Model



Berdasarkan file `MODEL\_CARD.md`, model yang digunakan adalah sistem rekomendasi berbasis Hybrid dengan reranking. Model ini dibuat untuk membantu mahasiswa menemukan buku yang sesuai dengan minat dan riwayat peminjaman mereka.



Sistem memberikan maksimal lima rekomendasi buku yang belum pernah dipinjam oleh mahasiswa. Dataset yang digunakan adalah Dataset v2.



3\. Data yang Digunakan



Model menggunakan dataset sintetis dengan rincian:



\- 200 mahasiswa.

\- 304 buku.

\- 1.558 transaksi peminjaman.



Data terdiri dari katalog buku dan riwayat peminjaman. ID mahasiswa menggunakan kode anonim. Informasi topik dan topik favorit digunakan untuk evaluasi, bukan sebagai fitur model.



4\. Cara Kerja Model



Model menggunakan pendekatan Hybrid yang menggabungkan:



1\. Content-based filtering, menggunakan TF-IDF dan cosine similarity untuk menghitung kemiripan isi buku.

2\. Popularity-based, menggunakan popularitas buku berdasarkan riwayat peminjaman.



Model juga menggunakan reranking dengan batas maksimal tiga buku dari topik yang sama dalam lima rekomendasi. Untuk mahasiswa yang belum memiliki riwayat peminjaman, sistem menggunakan rekomendasi berdasarkan popularitas buku.



5\. Hasil Evaluasi



Berdasarkan dokumentasi Model Card, pengujian dilakukan menggunakan lima seed dengan metode leave-one-out.



Hasil rata-rata model Hybrid + Reranking adalah:



| Metrik | Hasil |

|---|---:|

| HitRate@5 | 0,112 |

| Precision@5 | 0,688 |

| Topik unik/5 | 2,49 |

| Coverage | 66,65% |



Target HitRate@5 sebesar 0,20 belum tercapai. Sementara itu, target keberagaman topik minimal 1,5 dan coverage minimal 30% sudah tercapai.



6\. Kelebihan dan Keterbatasan Model



Beberapa kelebihan model yang tercantum dalam dokumentasi adalah:



\- Menggabungkan kemiripan isi buku dan popularitas.

\- Dapat memberikan rekomendasi untuk mahasiswa yang belum memiliki riwayat peminjaman.

\- Tidak merekomendasikan buku yang sudah pernah dipinjam.

\- Reranking membantu meningkatkan keberagaman topik.



Adapun keterbatasannya adalah:



\- Dataset masih berupa data sintetis.

\- HitRate@5 belum mencapai target.

\- Rekomendasi masih dapat dipengaruhi distribusi popularitas buku.

\- Integrasi model dengan aplikasi Flask belum dapat dipastikan sepenuhnya.



7\. Risiko Bias dan Pertimbangan Etika



Model memiliki risiko bias popularitas karena buku yang sering dipinjam dapat lebih berpengaruh terhadap hasil rekomendasi.



Risiko filter bubble juga perlu diperhatikan apabila mahasiswa terus menerima rekomendasi dari topik yang sama.



Dari sisi privasi, dokumentasi menjelaskan bahwa ID mahasiswa menggunakan kode pseudonim dan rancangan logging hanya menyimpan metadata, bukan identitas mahasiswa atau judul buku.



8\. Penggunaan Model yang Disarankan



Model ini disarankan sebagai prototipe untuk pembelajaran di lingkungan Informatika. Model belum disarankan untuk penggunaan produksi atau pengambilan keputusan penting tanpa pengujian lebih lanjut.



9\. Kesimpulan Pemeriksaan



Berdasarkan pemeriksaan terhadap file `MODEL\_CARD.md`, dokumentasi sudah mencakup informasi utama yang dibutuhkan, mulai dari tujuan model, data, pendekatan, hasil evaluasi, keterbatasan, pertimbangan etika, hingga penggunaan yang disarankan.



Hal yang masih perlu diperhatikan adalah nilai HitRate@5 yang belum mencapai target dan perlunya pengujian lebih lanjut menggunakan data yang lebih realistis.



Dengan adanya Model Card, informasi mengenai kemampuan dan keterbatasan model dapat diketahui dengan lebih jelas sehingga pengembangan sistem selanjutnya dapat dilakukan dengan lebih terarah.



10\. Bukti Pekerjaan



File yang diperiksa:



\- `MODEL\_CARD.md`



Riwayat commit yang ditemukan:



\- `a13b703` – docs: add QA model card and bias analysis by Ratu and Sofi.



Dokumentasi tersedia pada Pull Request #35 yang telah di-merge:



Pull Request #35 (riwayat pengembangan internal)



Disusun oleh: Ratu dan Sopi  

Tim Quality Assurance (QA)



