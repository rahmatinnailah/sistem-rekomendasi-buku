# Kontrak integrasi Flask dan model

Jalankan aplikasi dari root repository:

```bash
python -m app.app
```

Flask memuat provider model saat endpoint yang membutuhkan model pertama kali dipanggil. Secara default modul `src.recommender` harus menyediakan:

```python
def create_recommender(model_path: str):
    ...
```

Fungsi tersebut mengembalikan object dengan metode:

```python
search_books(query: str, limit: int = 20) -> list[dict]
recommend_for_student(student_id: str, limit: int = 5) -> list[dict]
similar_books(book_id: str, limit: int = 5) -> list[dict]
```

Setiap hasil memuat `id_buku`, `judul`, `deskripsi`, dan `kategori`. Rekomendasi juga dapat memuat `skor` dan `alasan`. `similar_books` harus menghitung kemiripan dari gabungan judul dan deskripsi, mengeluarkan buku sumber dari hasil, serta mengurutkan maksimal lima kandidat terbaik. Metode rekomendasi mahasiswa harus mengembalikan rekomendasi cold-start untuk ID yang dikenal tetapi belum memiliki riwayat; gunakan `UnknownStudentError` atau `UnknownBookError` dari `app.recommender` untuk ID yang tidak dikenal.

Lokasi artefak default adalah `models/recommender_model.joblib`. Konfigurasi dapat diganti melalui `APP_MODEL_PATH`, `APP_RECOMMENDER_MODULE`, dan `APP_DATABASE_PATH`. Jika modul model belum tersedia, halaman tetap dapat dibuka dan endpoint terkait mengembalikan HTTP 503; aplikasi tidak memberikan rekomendasi contoh untuk pengguna produksi.

Log SQLite hanya menyimpan waktu, jenis operasi, status HTTP, dan jumlah hasil. ID pengguna/buku, parameter pencarian, serta judul dan riwayat buku tidak dimasukkan ke log. Pengujian dapat menyuntikkan provider tiruan melalui konfigurasi `RECOMMENDER`.
