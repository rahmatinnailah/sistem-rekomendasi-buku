"""
Peningkatan rekomendasi (Task 4): pembobotan riwayat terbaru dan cold start.

- Peluruhan riwayat: buku yang lebih baru dipinjam mendapat bobot decay**(umur).
  Nilai decay dipilih pada data VALIDASI (peminjaman kedua dari terakhir),
  lalu dilaporkan pada data UJI (peminjaman terakhir). Tidak dituning di data uji.
- Cold start: mahasiswa tanpa riwayat (0 buku) dan dengan 1 buku.
Jalankan dari root proyek: python src/evaluate_improve.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

K = 5
MAKS_PER_TOPIK = 3
BOBOT_POP = 0.3
GRID_DECAY = [1.0, 0.9, 0.8, 0.6]
OUT = Path("reports/evaluates")


def buat_data(seed, zipf_s, p_favorit=0.65, n_mhs=200):
    rng = np.random.default_rng(seed)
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
    KATA_UMUM = 'sistem metode pendekatan contoh praktik studi analisis dasar terapan konsep ringkas'.split()
    JUDUL = 'Panduan Pengantar Dasar Praktis Lanjut Terapan Ringkas Edisi Kajian Seri'.split()
    topik_list = list(KATA_INTI)
    inti = {t: v.split() for t, v in KATA_INTI.items()}
    buku = []
    for t in topik_list:
        for i in range(38):
            jk = rng.choice(JUDUL, 2, replace=False)
            pool = []
            for _ in range(int(rng.integers(10, 15))):
                r = rng.random()
                if r < 0.55: pool.append(rng.choice(inti[t]))
                elif r < 0.80: pool.append(rng.choice(KATA_UMUM))
                else: pool.append(rng.choice(inti[topik_list[(topik_list.index(t) + 1) % 8]]))
            buku.append({'topik': t, 'judul': f'{jk[0]} {jk[1]} Seri {i+1:02d}',
                         'deskripsi': 'Buku ini membahas ' + ' '.join(pool) + ' untuk mahasiswa.'})
    kat = pd.DataFrame(buku)
    kat.insert(0, 'id_buku', [f'B{i+1:03d}' for i in range(len(kat))])
    bobot = 1.0 / np.arange(1, len(kat) + 1) ** zipf_s
    rng.shuffle(bobot)
    kat['pop'] = bobot / bobot.sum()
    rows = []
    for u in range(n_mhs):
        fav = list(rng.choice(topik_list, 2, replace=False))
        n = int(rng.integers(4, 13))
        dipinjam = set()
        for urutan in range(n):
            kand = kat if rng.random() >= p_favorit else kat[kat.topik.isin(fav)]
            kand = kand[~kand.id_buku.isin(dipinjam)]
            p = kand['pop'] / kand['pop'].sum()
            b = rng.choice(kand.id_buku.values, p=p.values)
            dipinjam.add(b)
            rows.append({'id_mhs': f'M{u+1:03d}', 'urutan': urutan, 'id_buku': b,
                         'topik_favorit': '|'.join(fav)})
    return kat.drop(columns='pop'), pd.DataFrame(rows)


class Dunia:
    """Satu dataset: katalog, riwayat per mahasiswa, dan matriks TF-IDF."""

    def __init__(self, kat, rw):
        self.kat = kat.reset_index(drop=True)
        self.idx = {b: i for i, b in enumerate(self.kat.id_buku)}
        self.topik = self.kat.topik.values
        self.M = TfidfVectorizer().fit_transform(self.kat.judul + " " + self.kat.deskripsi)
        rw = rw.sort_values(["id_mhs", "urutan"])
        self.seq = {m: [self.idx[b] for b in g.id_buku] for m, g in rw.groupby("id_mhs")}
        self.fav = rw.groupby("id_mhs").topik_favorit.first().str.split("|").to_dict()

    def pop_counts(self, potong):
        """Hitungan peminjaman dari semua mahasiswa, dengan `potong` item terakhir dibuang."""
        c = np.zeros(len(self.kat))
        for s in self.seq.values():
            for i in s[:len(s) - potong]:
                c[i] += 1
        return c


def profil(M, rows, decay):
    if not rows:
        return None
    n = len(rows)
    w = np.array([decay ** (n - 1 - i) for i in range(n)])
    P = M[rows].multiply(w.reshape(-1, 1)).sum(axis=0) / w.sum()
    return np.asarray(P)


def rekomendasi(d, rows, pop_norm, decay, rerank):
    p = profil(d.M, rows, decay)
    if p is None:
        skor = pop_norm.astype(float).copy()
    else:
        skor = cosine_similarity(p, d.M)[0] + BOBOT_POP * pop_norm
    skor[rows] = -np.inf
    urut = np.argsort(-skor)
    if not rerank or p is None:
        return [i for i in urut if np.isfinite(skor[i])][:K]
    hasil, hitung = [], {}
    for i in urut:
        if not np.isfinite(skor[i]):
            continue
        t = d.topik[i]
        if hitung.get(t, 0) >= MAKS_PER_TOPIK:
            continue
        hasil.append(i)
        hitung[t] = hitung.get(t, 0) + 1
        if len(hasil) == K:
            break
    return hasil


def metrik(d, daftar):
    """daftar: list of (rekomendasi, target, mahasiswa)."""
    hit = np.mean([t in r for r, t, _ in daftar])
    prec = np.mean([np.mean([d.topik[i] in d.fav[m] for i in r]) for r, _, m in daftar])
    div = np.mean([len({d.topik[i] for i in r}) for r, _, _ in daftar])
    cov = len({i for r, _, _ in daftar for i in r}) / len(d.kat)
    return {"HitRate@5": hit, "Precision@5": prec, "Topik/5": div, "Coverage": cov}


def evaluasi(d, decay, rerank, split):
    potong = 1 if split == "uji" else 2
    pop = d.pop_counts(potong)
    pop_norm = pop / pop.max()
    daftar = []
    for m, s in d.seq.items():
        hist, target = s[:len(s) - potong], s[len(s) - potong]
        daftar.append((rekomendasi(d, hist, pop_norm, decay, rerank), target, m))
    return metrik(d, daftar)


def cold_start(d):
    """0 buku riwayat (target: pinjaman pertama) dan 1 buku riwayat (target: pinjaman kedua)."""
    total = d.pop_counts(1)  # semua mahasiswa, tanpa pinjaman terakhir mereka
    hasil = []
    for nama, n_hist in [("Cold 0 buku", 0), ("Cold 1 buku", 1)]:
        daftar_pop, daftar_hyb, daftar_rr = [], [], []
        for m, s in d.seq.items():
            milik = np.zeros(len(d.kat))
            for i in s[:-1]:
                milik[i] += 1
            pop = total - milik  # popularitas dari mahasiswa lain saja
            pop_norm = pop / max(pop.max(), 1)
            hist, target = s[:n_hist], s[n_hist]
            daftar_pop.append((rekomendasi(d, hist, pop_norm, 1.0, False) if n_hist == 0
                               else _populer(hist, pop_norm), target, m))
            daftar_hyb.append((rekomendasi(d, hist, pop_norm, 1.0, False), target, m))
            daftar_rr.append((rekomendasi(d, hist, pop_norm, 1.0, True), target, m))
        for model, dl in [("Populer", daftar_pop), ("Hybrid", daftar_hyb), ("Hybrid+rerank", daftar_rr)]:
            hasil.append({"Skenario": nama, "Model": model, **metrik(d, dl)})
    return hasil


def _populer(hist, pop_norm):
    skor = pop_norm.astype(float).copy()
    skor[hist] = -np.inf
    return [i for i in np.argsort(-skor) if np.isfinite(skor[i])][:K]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    kat = pd.read_csv("data/datasetv2/katalog_buku.csv")
    rw = pd.read_csv("data/datasetv2/riwayat_pinjam.csv")
    d = Dunia(kat, rw)

    # 1) Pilih decay di data VALIDASI (datasetv2)
    val = []
    for dc in GRID_DECAY:
        for rr in (False, True):
            val.append({"decay": dc, "rerank": rr, **evaluasi(d, dc, rr, "val")})
    val = pd.DataFrame(val)
    print("=== Validasi (peminjaman kedua dari terakhir), datasetv2 ===")
    print(val.round(3).to_string(index=False))
    terbaik = (val[val.rerank].sort_values(["HitRate@5", "decay"], ascending=[False, False])
               .iloc[0].decay)
    print(f"\nDecay terpilih dari validasi (varian rerank): {terbaik}")
    val.to_csv(OUT / "validasi_decay.csv", index=False)

    # 2) Uji pada datasetv2: sebelum vs sesudah
    baris = []
    for nama, dc, rr in [("Hybrid (tanpa peluruhan)", 1.0, False),
                         ("Hybrid + peluruhan", terbaik, False),
                         ("Hybrid+rerank (tanpa peluruhan)", 1.0, True),
                         ("Hybrid+rerank + peluruhan", terbaik, True)]:
        baris.append({"Model": nama, **evaluasi(d, dc, rr, "uji")})
    uji = pd.DataFrame(baris)
    print("\n=== Uji (peminjaman terakhir), datasetv2 ===")
    print(uji.round(3).to_string(index=False))
    uji.to_csv(OUT / "peningkatan_uji_datasetv2.csv", index=False)

    # 3) Uji pada 5 seed (decay tetap dari validasi)
    banyak = []
    for seed in range(5):
        k2, r2 = buat_data(seed, 0.9)
        d2 = Dunia(k2, r2)
        for nama, dc, rr in [("Hybrid+rerank (tanpa peluruhan)", 1.0, True),
                             ("Hybrid+rerank + peluruhan", terbaik, True)]:
            banyak.append({"seed": seed, "Model": nama, **evaluasi(d2, dc, rr, "uji")})
    banyak = pd.DataFrame(banyak)
    ringkas = banyak.groupby("Model", sort=False).agg(
        HitRate=("HitRate@5", "mean"), HitRate_std=("HitRate@5", "std"),
        Precision=("Precision@5", "mean"), Topik=("Topik/5", "mean"),
        Coverage=("Coverage", "mean")).round(3)
    print("\n=== Uji 5 seed (Zipf 0,9) ===")
    print(ringkas.to_string())
    banyak.to_csv(OUT / "peningkatan_5seed.csv", index=False)

    # 4) Cold start
    cs = pd.DataFrame(cold_start(d))
    print("\n=== Cold start (datasetv2) ===")
    print(cs.round(3).to_string(index=False))
    cs.to_csv(OUT / "cold_start.csv", index=False)


if __name__ == "__main__":
    main()