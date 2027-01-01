"""
Generator data sintetis v2 - Kelompok 5 Sistem Rekomendasi Buku.
Perbaikan dari v1:
- Nama topik TIDAK muncul di judul/deskripsi (hindari kebocoran label).
- Ada noise lintas topik (kata distraktor & kata dari topik tetangga).
- Popularitas buku tidak merata (Zipf) agar baseline populer punya sinyal nyata.
- Mahasiswa punya minat campuran dan jumlah transaksi bervariasi (min 4).
- Tidak ada peminjaman ganda buku yang sama oleh satu mahasiswa.
"""
import numpy as np
import pandas as pd

SEED = 5
N_MHS = 200
N_BUKU_PER_TOPIK = 38          # 8 topik x 38 = 304 buku
MIN_TRX, MAX_TRX = 4, 12

rng = np.random.default_rng(SEED)

# Kata inti per topik (nama topik sengaja tidak dimasukkan)
KATA_INTI = {
    'kecerdasan buatan': 'model latih fitur neural klasifikasi regresi prediksi bobot',
    'basis data': 'tabel kueri relasi indeks normalisasi transaksi skema kunci',
    'jaringan komputer': 'paket router protokol alamat subnet switch latensi kabel',
    'pemrograman web': 'halaman antarmuka peramban komponen server rute template dom',
    'rekayasa perangkat lunak': 'kebutuhan diagram pengujian sprint modul arsitektur tim',
    'keamanan siber': 'enkripsi serangan celah kunci autentikasi forensik ancaman',
    'grafika multimedia': 'citra warna animasi render tekstur audio piksel gambar',
    'matematika komputasi': 'matriks vektor peluang integral statistik numerik turunan',
}
# Kata umum yang dipakai lintas topik (distraktor)
KATA_UMUM = 'sistem metode pendekatan contoh praktik studi analisis dasar terapan konsep ringkas'.split()
JUDUL_KATA = 'Panduan Pengantar Dasar Praktis Lanjut Terapan Ringkas Edisi Kajian Seri'.split()

topik_list = list(KATA_INTI)
kata_inti = {t: v.split() for t, v in KATA_INTI.items()}

def tetangga(t):
    i = topik_list.index(t)
    return topik_list[(i + 1) % len(topik_list)]

# katalog
buku = []
for t in topik_list:
    for i in range(N_BUKU_PER_TOPIK):
        # Judul generik: 2 kata acak dari daftar judul + nomor seri
        judul_kata = rng.choice(JUDUL_KATA, 2, replace=False)
        # Deskripsi 10-14 kata: mayoritas inti topik, sebagian umum, sebagian topik tetangga
        n = int(rng.integers(10, 15))
        pool = []
        for _ in range(n):
            r = rng.random()
            if r < 0.55:
                pool.append(rng.choice(kata_inti[t]))
            elif r < 0.80:
                pool.append(rng.choice(KATA_UMUM))
            else:
                pool.append(rng.choice(kata_inti[tetangga(t)]))
        buku.append({
            'topik': t,
            'judul': f"{judul_kata[0]} {judul_kata[1]} Seri {i + 1:02d}",
            'deskripsi': 'Buku ini membahas ' + ' '.join(pool) + ' untuk mahasiswa.',
        })

katalog = pd.DataFrame(buku)
katalog.insert(0, 'id_buku', [f'B{i + 1:03d}' for i in range(len(katalog))])

# Popularitas Zipf: sebagian kecil buku sangat populer (acak tiap topik)
bobot = 1.0 / np.arange(1, len(katalog) + 1) ** 0.9
rng.shuffle(bobot)
katalog['popularitas'] = bobot / bobot.sum()

# Riwayat Peminjaman
riwayat = []
for u in range(N_MHS):
    id_mhs = f'M{u + 1:03d}'
    favorit = list(rng.choice(topik_list, 2, replace=False))
    n_trx = int(rng.integers(MIN_TRX, MAX_TRX + 1))
    dipinjam = set()
    urutan = 0
    while urutan < n_trx:
        # 65% dari topik favorit, 35% acak (minat campuran)
        if rng.random() < 0.65:
            kandidat = katalog[katalog.topik.isin(favorit)]
        else:
            kandidat = katalog
        kandidat = kandidat[~kandidat.id_buku.isin(dipinjam)]
        p = kandidat.popularitas / kandidat.popularitas.sum()
        pilih = rng.choice(kandidat.id_buku.values, p=p.values)
        dipinjam.add(pilih)
        riwayat.append({'id_mhs': id_mhs, 'urutan': urutan,
                        'id_buku': pilih, 'topik_favorit': '|'.join(favorit)})
        urutan += 1

riwayat = pd.DataFrame(riwayat)
katalog = katalog.drop(columns='popularitas')

# simpan
katalog.to_csv('data/datasetv2/katalog_buku.csv', index=False)
riwayat.to_csv('data/datasetv2/riwayat_pinjam.csv', index=False)

# Pemeriksaan kualitas data
print('Pemeriksaan kualitas data:')
print(f'Buku: {len(katalog)}  | Mahasiswa: {riwayat.id_mhs.nunique()}  | Transaksi: {len(riwayat)}')

bocor = katalog.apply(lambda r: r.topik in (r.judul + ' ' + r.deskripsi).lower(), axis=1).sum()
print(f'Buku yang nama topiknya bocor ke teks: {bocor} (harus 0)')

dup = riwayat.duplicated(['id_mhs', 'id_buku']).sum()
print(f'Peminjaman ganda (mhs+buku sama): {dup} (harus 0)')

print(f'Transaksi per mahasiswa: min={riwayat.groupby("id_mhs").size().min()}, '
      f'maks={riwayat.groupby("id_mhs").size().max()}')

hit_buku = riwayat.id_buku.value_counts()
print(f'Buku pernah dipinjam: {hit_buku.size}/{len(katalog)} '
      f'({hit_buku.size / len(katalog):.0%})')
print(f'Peminjaman buku terpopuler 10%: '
      f'{hit_buku.head(len(katalog)//10).sum() / len(riwayat):.0%} dari total')

# Sanity: mahasiswa yang punya transaksi terakhir (uji) tersedia
print('Setiap mahasiswa memiliki >=2 transaksi (cukup untuk latih+uji):',
      (riwayat.groupby('id_mhs').size() >= 2).all())