# Analisis Filter Bubble dan Bias Popularitas

## 1. Dominasi Popularitas Buku

Berdasarkan hasil evaluasi, model Populer memiliki rata-rata HitRate@5 sebesar 0,154, tetapi Coverage hanya sebesar 3,56%. Hal ini menunjukkan bahwa rekomendasi lebih banyak berpusat pada sebagian kecil buku yang populer.

## 2. Keberagaman Rekomendasi

Model Hybrid + rerank menghasilkan rata-rata 2,49 topik unik dari 5 rekomendasi. Hasil ini lebih tinggi dibandingkan Hybrid biasa yang menghasilkan 1,67 topik unik. Artinya, proses reranking membantu meningkatkan keberagaman topik buku yang direkomendasikan.

## 3. Risiko Filter Bubble

Filter bubble berpotensi terjadi ketika mahasiswa terus menerima rekomendasi buku dari topik yang sama sehingga kesempatan menemukan topik lain menjadi terbatas. Risiko ini perlu diperhatikan terutama pada sistem rekomendasi yang terlalu bergantung pada popularitas dan riwayat peminjaman.

## 4. Pengaruh Popularitas

Hasil sensitivitas Zipf menunjukkan bahwa model Populer semakin tinggi performanya ketika distribusi popularitas buku semakin terkonsentrasi. Pada Zipf 1,2, HitRate@5 model Populer mencapai 0,235, sedangkan Hybrid + rerank sebesar 0,105. Hal ini menunjukkan bahwa model Populer lebih bergantung pada pola popularitas buku.

## 5. Saran Perbaikan

1. Menggunakan reranking untuk membatasi dominasi satu topik dalam rekomendasi.
2. Mempertahankan keberagaman topik agar mahasiswa dapat menemukan buku dari bidang lain.
3. Tidak hanya mengandalkan popularitas buku sebagai dasar rekomendasi.
4. Melakukan evaluasi lanjutan menggunakan data peminjaman nyata yang sudah dianonimkan dan memiliki izin penggunaan.

## 6. Kesimpulan

Berdasarkan hasil evaluasi, model Hybrid + rerank lebih mampu menjaga keberagaman rekomendasi dibandingkan model Hybrid biasa. Namun, sistem masih memiliki risiko bias popularitas dan belum sepenuhnya dapat membuktikan pencegahan filter bubble. Pengujian lanjutan tetap diperlukan karena dataset yang digunakan merupakan data sintetis.