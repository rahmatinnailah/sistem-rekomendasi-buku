Laporan QA Bagian 2: Analisis Filter Bubble dan Bias Popularitas



Proyek: Sistem Rekomendasi Buku Perpustakaan Informatika  

PIC: Ratu dan Sopi  

Tanggal: 14 Desember 2026



1\. Tujuan



Pada bagian ini, kami melakukan analisis terhadap hasil rekomendasi buku untuk melihat apakah sistem terlalu sering menampilkan buku populer atau hanya berfokus pada topik tertentu.



Analisis ini dilakukan untuk mengetahui kemungkinan terjadinya bias popularitas dan filter bubble yang dapat membuat pilihan bacaan mahasiswa menjadi kurang beragam.



2\. Analisis Bias Popularitas



Berdasarkan hasil evaluasi yang tercantum dalam dokumentasi proyek, model Popular memiliki rata-rata HitRate@5 sebesar 0,154 dan coverage sebesar 3,56%.



Hasil tersebut menunjukkan bahwa rekomendasi berbasis popularitas memiliki cakupan buku yang rendah. Artinya, rekomendasi cenderung berpusat pada sebagian kecil buku yang sering dipinjam.



Hal ini perlu diperhatikan karena buku yang kurang populer berisiko lebih jarang muncul dalam rekomendasi.



3\. Analisis Keberagaman Topik



Hasil evaluasi juga menunjukkan adanya perbedaan jumlah topik unik pada beberapa pendekatan:



| Model | Rata-rata Topik Unik |

|---|---:|

| Hybrid | 1,67 |

| Hybrid + Reranking | 2,49 |



Dari hasil tersebut, Hybrid + Reranking menghasilkan rekomendasi dengan topik yang lebih beragam dibandingkan Hybrid biasa.



Reranking membantu membatasi jumlah buku dari topik yang sama sehingga rekomendasi tidak terlalu terpusat pada satu topik.



4\. Risiko Filter Bubble



Filter bubble dapat terjadi ketika mahasiswa terus menerima rekomendasi dari topik yang sama atau topik yang mirip dengan riwayat peminjamannya.



Jika hal tersebut terjadi secara terus-menerus, mahasiswa bisa memiliki pilihan bacaan yang terbatas dan kurang mengenal topik lainnya.



Karena itu, keberagaman rekomendasi perlu diperhatikan agar mahasiswa tetap memiliki kesempatan menemukan buku dari topik berbeda.



5\. Hasil Evaluasi Tambahan



Pada pengujian sensitivitas Zipf dengan nilai 1,2, diperoleh hasil:



| Model | HitRate@5 |

|---|---:|

| Popular | 0,235 |

| Hybrid + Reranking | 0,105 |



Hasil ini menunjukkan bahwa pendekatan popularitas dapat memperoleh nilai HitRate lebih tinggi pada kondisi tersebut. Namun, rekomendasi tidak hanya perlu dinilai dari ketepatan, tetapi juga dari keberagaman buku yang ditampilkan.



6\. Saran Perbaikan



Berdasarkan hasil analisis, beberapa hal yang dapat diperhatikan adalah:



1\. Mempertahankan penggunaan reranking untuk membantu meningkatkan keberagaman topik.

2\. Memantau apakah rekomendasi terlalu didominasi buku populer.

3\. Melakukan evaluasi kembali setelah ada perubahan pada model atau dataset.

4\. Memperhatikan keseimbangan antara ketepatan rekomendasi dan keberagaman buku.



7\. Kesimpulan



Berdasarkan hasil evaluasi yang tersedia, terdapat indikasi bahwa pendekatan popularitas dapat membuat rekomendasi lebih terpusat pada sebagian buku. Penggunaan Hybrid + Reranking menunjukkan hasil keberagaman topik yang lebih baik dibandingkan Hybrid biasa.



Dengan demikian, analisis ini menunjukkan bahwa sistem perlu memperhatikan keseimbangan antara ketepatan rekomendasi dan keberagaman buku agar mahasiswa tidak terus-menerus mendapatkan rekomendasi dari topik yang sama.



8\. Bukti Pekerjaan



Dokumentasi yang menjadi dasar analisis:



\- `reports/analisis-bias-popularitas.md`

\- `MODEL\_CARD.md`

\- Hasil evaluasi pada folder `data/datasetv2/`



Pull Request dokumentasi sebelumnya:  

Pull Request #35 (riwayat pengembangan internal)



Disusun oleh: Ratu dan Sopi  

Tim Quality Assurance (QA)



