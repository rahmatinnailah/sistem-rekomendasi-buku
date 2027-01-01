"""
Lanjutan Kelompok 5: varian hybrid (konten + popularitas), re-ranking keberagaman,
dan uji sensitivitas bobot Zipf generator, dengan beberapa seed.
Evaluasi tetap leave-one-out; popularitas hanya dari data latih.
"""
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

K = 5
MAX_PER_TOPIK = 3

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

def jalankan(kat, rw, alpha=None, rerank=False):
    idx = {b: i for i, b in enumerate(kat.id_buku)}
    topik_of = kat.set_index('id_buku').topik
    M = TfidfVectorizer().fit_transform(kat.judul + ' ' + kat.deskripsi)
    last = rw.groupby('id_mhs').urutan.transform('max')
    latih = rw[rw.urutan < last]
    uji = rw.groupby('id_mhs').tail(1).set_index('id_mhs')
    pop_rank = latih.id_buku.value_counts()
    pop_norm = (pop_rank / pop_rank.max()).reindex(kat.id_buku).fillna(0).values

    hit = {'Populer': 0, 'TF-IDF': 0, 'Hybrid': 0, 'Hybrid+rerank': 0}
    prec = {k: [] for k in hit}; div = {k: [] for k in hit}; dipakai = {k: set() for k in hit}

    for mhs, g in latih.groupby('id_mhs'):
        L = list(g.id_buku); idxL = [idx[b] for b in L]
        ut = uji.loc[mhs, 'id_buku']; fav = uji.loc[mhs, 'topik_favorit'].split('|')
        profil = np.asarray(M[idxL].mean(axis=0))
        skor_k = cosine_similarity(profil, M)[0]
        skor_k[idxL] = -1
        pop_sc = pop_norm.copy(); pop_sc[idxL] = -1
        skor_h = skor_k + 0.3 * pop_norm; skor_h[idxL] = -1

        ranking = {
            'Populer': list(np.argsort(-pop_sc)[:K]),
            'TF-IDF': list(np.argsort(-skor_k)[:K]),
            'Hybrid': list(np.argsort(-skor_h)[:K]),
            'Hybrid+rerank': rerank_div(np.argsort(-skor_h), kat, topik_of, idxL),
        }
        for nama, r in ranking.items():
            rb = [kat.id_buku.iloc[i] for i in r]
            hit[nama] += ut in rb
            prec[nama].append(np.mean([topik_of[b] in fav for b in rb]))
            div[nama].append(len({topik_of[b] for b in rb}))
            dipakai[nama].update(rb)
    n = len(uji)
    return {k: {'HitRate@5': hit[k]/n, 'Precision@5': np.mean(prec[k]),
                'Topik/5': np.mean(div[k]), 'Coverage': len(dipakai[k])/len(kat)} for k in hit}

def rerank_div(urut, kat, topik_of, idxL):
    out, cnt = [], {}
    for i in urut:
        if i in idxL: continue
        t = topik_of[kat.id_buku.iloc[i]]
        if cnt.get(t, 0) >= MAX_PER_TOPIK: continue
        out.append(i); cnt[t] = cnt.get(t, 0) + 1
        if len(out) == K: break
    return out

# 1) Hasil utama: data v2 (Zipf s=0.9), 5 seed
rows = []
for seed in range(5):
    kat, rw = buat_data(seed, 0.9)
    for m, v in jalankan(kat, rw).items():
        rows.append({'seed': seed, 'Model': m, **v})
df = pd.DataFrame(rows)
print('=== Utama (Zipf s=0.9), rata-rata 5 seed (±std HitRate) ===')
agg = df.groupby('Model', sort=False).agg(
    HitRate=('HitRate@5', 'mean'), HitRate_std=('HitRate@5', 'std'),
    Precision=('Precision@5', 'mean'), Topik=('Topik/5', 'mean'),
    Coverage=('Coverage', 'mean')).round(3)
print(agg.to_string())

# 2) Sensitivitas Zipf: seberapa kuat popularitas di generator
print('\nSensitivitas bobot Zipf (rata-rata 3 seed)')
sens = []
for s in [0.0, 0.5, 0.9, 1.2]:
    for seed in range(3):
        kat, rw = buat_data(seed, s)
        for m, v in jalankan(kat, rw).items():
            sens.append({'zipf': s, 'Model': m, 'HitRate': v['HitRate@5']})
sdf = pd.DataFrame(sens).groupby(['zipf', 'Model'], sort=False).HitRate.mean().unstack().round(3)
print(sdf.to_string())

df.to_csv('reports/evaluates/hasil_utama_5seed.csv', index=False)
sdf.to_csv('reports/evaluates/sensitivitas_zipf.csv', index=False)