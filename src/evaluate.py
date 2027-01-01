"""
Evaluasi v2 - Kelompok 5. Leave-one-out: transaksi terakhir tiap mahasiswa disembunyikan.
Perbaikan: popularitas dihitung dari transaksi latih semua mahasiswa (uji tidak pernah ikut).
"""
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

katalog = pd.read_csv('data/datasetv2/katalog_buku.csv')
riwayat = pd.read_csv('data/datasetv2/riwayat_pinjam.csv').sort_values(['id_mhs', 'urutan'])
K = 5
idx = {b: i for i, b in enumerate(katalog.id_buku)}
topik_of = katalog.set_index('id_buku').topik

# Pisah latih / uji per mahasiswa
last = riwayat.groupby('id_mhs').urutan.transform('max')
latih_df = riwayat[riwayat.urutan < last].copy()
uji_df = riwayat.groupby('id_mhs').tail(1).set_index('id_mhs')
pop_rank = list(latih_df.id_buku.value_counts().index)  # popularitas dari latih saja

def fitur(teks_kolom_bobot):
    vec = TfidfVectorizer(**teks_kolom_bobot['vec'])
    return vec.fit_transform(teks_kolom_bobot['teks'])

def teks(bobot_judul):
    return (katalog.judul + ' ') * bobot_judul + katalog.deskripsi

def rek_populer(latih_ids):
    s = set(latih_ids)
    return [b for b in pop_rank if b not in s][:K]

def rek_konten(M, latih_ids):
    rows = [idx[b] for b in latih_ids]
    profil = np.asarray(M[rows].mean(axis=0))
    skor = cosine_similarity(profil, M)[0]
    skor[rows] = -1
    return list(katalog.id_buku.iloc[np.argsort(-skor)[:K]])

configs = {
    'Populer (fixed)': None,
    'TF-IDF unigram': TfidfVectorizer(),
    'TF-IDF n-gram(1,2)': TfidfVectorizer(ngram_range=(1, 2)),
}
M_judul2 = TfidfVectorizer().fit_transform(teks(2))
configs['TF-IDF judul x2'] = M_judul2

def evaluasi(nama, M=None):
    hit = 0; prec = []; div = []; dipakai = set()
    for mhs, g in latih_df.groupby('id_mhs'):
        latih = list(g.id_buku)
        uji = uji_df.loc[mhs, 'id_buku']
        favorit = uji_df.loc[mhs, 'topik_favorit'].split('|')
        rek = rek_populer(latih) if M is None else rek_konten(M, latih)
        hit += uji in rek
        prec.append(np.mean([topik_of[b] in favorit for b in rek]))
        div.append(len({topik_of[b] for b in rek}))
        dipakai.update(rek)
    n = len(uji_df)
    return {'Model': nama, 'HitRate@5': round(hit / n, 3),
            'Precision@5 topik': round(np.mean(prec), 3),
            'Topik unik/5': round(np.mean(div), 2),
            'Coverage': round(len(dipakai) / len(katalog), 3)}

hasil = []
for nama, vec in configs.items():
    if nama == 'Populer (fixed)':
        hasil.append(evaluasi(nama))
    elif nama == 'TF-IDF judul x2':
        hasil.append(evaluasi(nama, vec))
    else:
        M = vec.fit_transform(katalog.judul + ' ' + katalog.deskripsi)
        hasil.append(evaluasi(nama, M))

df = pd.DataFrame(hasil)
print(f"Mahasiswa uji: {len(uji_df)} | Buku: {len(katalog)}\n")
print(df.to_string(index=False))
df.to_csv('reports/evaluates/hasil_evaluasi_v2.csv', index=False)