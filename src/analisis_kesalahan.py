"""
Analisis kesalahan (Task 5): mahasiswa tanpa hit dan buku yang tidak pernah direkomendasikan.
Model: Hybrid + re-ranking (konfigurasi provider). Jalankan dari root: python src/analisis_kesalahan.py
"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from evaluate_improve import Dunia, rekomendasi  # noqa: E402

OUT = Path("reports/evaluates")
OUT.mkdir(parents=True, exist_ok=True)

kat = pd.read_csv("data/datasetv2/katalog_buku.csv")
rw = pd.read_csv("data/datasetv2/riwayat_pinjam.csv")
d = Dunia(kat, rw)
pop = d.pop_counts(1)               # popularitas dari data latih
pop_norm = pop / pop.max()

baris, sering = [], Counter()
for m, s in d.seq.items():
    hist, target = s[:-1], s[-1]
    rec = rekomendasi(d, hist, pop_norm, 1.0, True)
    sering.update(rec)
    topik_hist = Counter(d.topik[i] for i in hist)
    top_topik = [t for t, _ in topik_hist.most_common(2)]
    baris.append({
        "id_mhs": m, "n_riwayat": len(hist),
        "n_topik_riwayat": len(topik_hist),
        "target": kat.id_buku[target], "topik_target": d.topik[target],
        "target_di_topik_favorit": d.topik[target] in d.fav[m],
        "target_di_topik_dominan_riwayat": d.topik[target] in top_topik,
        "topik_target_ada_di_rekomendasi": d.topik[target] in {d.topik[i] for i in rec},
        "popularitas_target": int(pop[target]),
        "hit": target in rec,
    })
df = pd.DataFrame(baris)
n = len(df)

print("=== Ringkasan ===")
print(f"Mahasiswa: {n} | hit: {df.hit.sum()} ({df.hit.mean():.1%}) | tanpa hit: {(~df.hit).sum()}")

print("\n=== Sebab mahasiswa tanpa hit ===")
miss = df[~df.hit]
a = (~miss.target_di_topik_favorit).sum()
b = (miss.target_di_topik_favorit & ~miss.topik_target_ada_di_rekomendasi).sum()
c = (miss.target_di_topik_favorit & miss.topik_target_ada_di_rekomendasi).sum()
print(f"A. Target di luar topik favorit (jelajah acak): {a} ({a/len(miss):.0%})")
print(f"B. Target di topik favorit, tetapi topiknya tidak muncul di 5 rekomendasi: {b} ({b/len(miss):.0%})")
print(f"C. Target di topik favorit, topik muncul, tetapi bukan buku yang tepat: {c} ({c/len(miss):.0%})")

print("\n=== Hit vs tanpa hit ===")
ring = df.groupby("hit").agg(
    n=("hit", "size"), riwayat_rata2=("n_riwayat", "mean"),
    topik_riwayat=("n_topik_riwayat", "mean"),
    persen_target_favorit=("target_di_topik_favorit", "mean"),
    popularitas_target_median=("popularitas_target", "median"),
    popularitas_target_rata2=("popularitas_target", "mean")).round(2)
print(ring.to_string())

print("\n=== HitRate per panjang riwayat ===")
df["kelompok_riwayat"] = pd.cut(df.n_riwayat, [0, 3, 6, 20], labels=["1-3", "4-6", "7+"])
print(df.groupby("kelompok_riwayat", observed=True).hit.agg(["size", "mean"]).round(3).to_string())

print("\n=== HitRate per popularitas target (kuartil jumlah pinjam) ===")
df["kuartil_pop"] = pd.qcut(df.popularitas_target, 4, duplicates="drop")
print(df.groupby("kuartil_pop", observed=True).hit.agg(["size", "mean"]).round(3).to_string())

print("\n=== Buku yang tidak pernah direkomendasikan ===")
kat["n_pinjam"] = pop.astype(int)
kat["n_direkomendasikan"] = [sering.get(i, 0) for i in range(len(kat))]
nol = kat[kat.n_direkomendasikan == 0]
print(f"Tidak pernah direkomendasikan: {len(nol)} dari {len(kat)} ({len(nol)/len(kat):.0%})")
print("Per topik:", nol.topik.value_counts().to_dict())
print(f"Rata-rata dipinjam (tak pernah direkomendasikan): {nol.n_pinjam.mean():.2f} | "
      f"semua buku: {kat.n_pinjam.mean():.2f}")
print(f"Tidak pernah dipinjam sama sekali: {(kat.n_pinjam == 0).sum()}; "
      f"di antaranya tidak pernah direkomendasikan: {((kat.n_pinjam == 0) & (kat.n_direkomendasikan == 0)).sum()}")
kat["panjang_deskripsi"] = kat.deskripsi.str.split().str.len()
print(f"Panjang deskripsi rata-rata: tak pernah direkomendasikan {nol.deskripsi.str.split().str.len().mean():.1f} "
      f"vs semua {kat.panjang_deskripsi.mean():.1f}")

urut = np.sort(kat.n_direkomendasikan.values)[::-1]
print(f"\nKonsentrasi: 10 buku teratas = {urut[:10].sum()/urut.sum():.0%} dari seluruh slot rekomendasi "
      f"(total slot {urut.sum()})")
print("Contoh 5 buku paling sering direkomendasikan:")
print(kat.sort_values("n_direkomendasikan", ascending=False)
      [["id_buku", "topik", "n_pinjam", "n_direkomendasikan"]].head(5).to_string(index=False))

df.drop(columns=["kuartil_pop"]).to_csv(OUT / "analisis_per_mahasiswa.csv", index=False)
kat[["id_buku", "topik", "n_pinjam", "n_direkomendasikan"]].to_csv(OUT / "analisis_per_buku.csv", index=False)