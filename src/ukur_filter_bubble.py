"""
Pengukuran risiko filter bubble dan konsentrasi rekomendasi (daftar 5 buku per mahasiswa).

Ukuran (per model, rata-rata atas mahasiswa):
  topik_unik               jumlah topik berbeda di 5 rekomendasi
  daftar_maks_2_topik      porsi daftar yang hanya berisi <= 2 topik
  porsi_topik_baru         porsi rekomendasi dari topik yang belum pernah dipinjam mahasiswa itu
  daftar_ada_topik_baru    porsi daftar yang memuat minimal satu buku dari topik baru
  porsi_topik_dominan      porsi rekomendasi dari topik paling sering dipinjam mahasiswa itu
  coverage                 porsi katalog yang pernah muncul di rekomendasi
  porsi_slot_10_teratas    porsi seluruh slot rekomendasi yang diisi 10 buku paling sering muncul
  buku_tak_direkomendasikan porsi katalog yang tidak pernah muncul

Catatan penafsiran:
  - "Topik baru" dihitung terhadap riwayat mahasiswa; bila riwayat sudah luas, angkanya kecil
    walaupun model tidak bermasalah.
  - Ini pengukuran statis pada data sintetis. Efek filter bubble yang menumpuk dari waktu ke waktu
    (umpan balik rekomendasi -> peminjaman) tidak terukur di sini.
  - Label `topik` dipakai hanya untuk mengukur keberagaman, bukan sebagai fitur model.

Jalankan dari root proyek: python src/ukur_filter_bubble.py
Keluaran: reports/evaluates/filter_bubble_v2.csv dan filter_bubble_v3.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evaluate_improve as ei  # noqa: E402
import generate_datav3 as g  # noqa: E402

OUT = Path("reports/evaluates")
SEEDS_V3 = [101, 202, 303, 404, 505]
BOBOT_PROVIDER = 0.3
MODEL = ["Populer", "TF-IDF", "Hybrid", "Hybrid+rerank"]


def ukur(d):
    """Ukur semua model pada satu dataset (uji = semua riwayat kecuali peminjaman terakhir)."""
    pop = d.pop_counts(1)
    pn = pop / pop.max()
    n_buku = len(d.kat)
    baris = {m: [] for m in MODEL}
    muncul = {m: np.zeros(n_buku) for m in MODEL}

    for mhs, seq in d.seq.items():
        hist = seq[:-1]
        topik_hist = {d.topik[i] for i in hist}
        dominan = pd.Series([d.topik[i] for i in hist]).value_counts().index[0]
        for nama in MODEL:
            if nama == "Populer":
                rec = ei._populer(hist, pn)
            else:
                ei.BOBOT_POP = 0.0 if nama == "TF-IDF" else BOBOT_PROVIDER
                rec = ei.rekomendasi(d, hist, pn, 1.0, nama == "Hybrid+rerank")
            topik = [d.topik[i] for i in rec]
            for i in rec:
                muncul[nama][i] += 1
            baris[nama].append({
                "topik_unik": len(set(topik)),
                "daftar_maks_2_topik": len(set(topik)) <= 2,
                "porsi_topik_baru": np.mean([t not in topik_hist for t in topik]),
                "daftar_ada_topik_baru": any(t not in topik_hist for t in topik),
                "porsi_topik_dominan": np.mean([t == dominan for t in topik]),
            })
    ei.BOBOT_POP = BOBOT_PROVIDER

    hasil = []
    for nama in MODEL:
        rata = pd.DataFrame(baris[nama]).mean().to_dict()
        slot = muncul[nama]
        rata.update({
            "coverage": float((slot > 0).mean()),
            "porsi_slot_10_teratas": float(np.sort(slot)[::-1][:10].sum() / slot.sum()),
            "buku_tak_direkomendasikan": float((slot == 0).mean()),
        })
        hasil.append({"Model": nama, **rata})
    return pd.DataFrame(hasil).set_index("Model")


def main():
    OUT.mkdir(parents=True, exist_ok=True)

    # Data v2
    kat = pd.read_csv("data/datasetv2/katalog_buku.csv")
    rw = pd.read_csv("data/datasetv2/riwayat_pinjam.csv")
    d = ei.Dunia(kat, rw)
    d.M = TfidfVectorizer().fit_transform(kat.judul + " " + kat.deskripsi)
    v2 = ukur(d).round(3)
    print("=== Data v2 (datasetv2) ===")
    print(v2.to_string())
    v2.to_csv(OUT / "filter_bubble_v2.csv")

    # Data v3 (rata-rata 5 seed)
    per_seed = []
    for s in SEEDS_V3:
        k, r = g.buat_data_v3(s, 250)
        dd = ei.Dunia(k, r)
        dd.M = TfidfVectorizer(ngram_range=(1, 2)).fit_transform(k.judul + " " + k.deskripsi)
        per_seed.append(ukur(dd))
    v3 = (sum(per_seed) / len(per_seed)).round(3)
    print("\n=== Data v3 (rata-rata 5 seed) ===")
    print(v3.to_string())
    v3.to_csv(OUT / "filter_bubble_v3.csv")


if __name__ == "__main__":
    main()