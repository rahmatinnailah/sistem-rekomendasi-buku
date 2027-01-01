"""
Evaluasi benchmark sintetis v3 (taksonomi hierarkis, kelanjutan seri, pergeseran minat).

Isi:
  1. Audit kebersihan teks (frasa penuh topik/sub-topik dan irisan kata)
  2. Evaluasi 5 seed: Populer, TF-IDF, Hybrid, Hybrid+rerank, Hybrid+rerank+peluruhan
     (decay dipilih di data VALIDASI, dilaporkan di data UJI)
  3. Ablasi pola data: peluruhan vs kelanjutan seri dan pergeseran minat
  4. Grid bobot popularitas x decay (dipilih di validasi, dilaporkan di uji)
  5. Dekomposisi hit: berapa hit berasal dari kelanjutan Jilid 1 -> Jilid 2

Jalankan dari root proyek: python src/evaluate_v3.py
Keluaran: reports/evaluates/v3_*.csv
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evaluate_improve as ei  # noqa: E402
import generate_datav3 as g  # noqa: E402

SEEDS = [101, 202, 303, 404, 505]
GRID_DECAY = [1.0, 0.9, 0.8, 0.7, 0.6, 0.5]
GRID_ALPHA = [0.0, 0.1, 0.2, 0.3, 0.6]
BOBOT_PROVIDER = 0.3
OUT = Path("reports/evaluates")


def bangun(buat, seed, ngram=(1, 2)):
    kat, rw = buat(seed, 250)
    d = ei.Dunia(kat, rw)
    d.M = TfidfVectorizer(ngram_range=ngram).fit_transform(kat.judul + " " + kat.deskripsi)
    jilid = kat.judul.str.extract(r"Bagian (\d)")[0].astype(int).values
    fokus = kat.judul.str.replace(r" (Dasar|Lanjut) Bagian \d", "", regex=True).values
    d.jilid, d.fokus = jilid, fokus
    return d


def populer_eval(d):
    pop = d.pop_counts(1)
    pn = pop / pop.max()
    return ei.metrik(d, [(ei._populer(s[:-1], pn), s[-1], m) for m, s in d.seq.items()])


def audit_teks():
    kat, _ = g.buat_data_v3(seed=2026, n_mhs=250)
    teks = (kat.judul + " " + kat.deskripsi).str.lower()

    def token(s):
        return {t for t in re.split(r"[\s_]+", s.lower()) if len(t) >= 4}

    frasa = sum((r.topik in t) or (r.subtopik.replace("_", " ") in t) for r, t in zip(kat.itertuples(), teks))
    irisan = [(token(r.topik) | token(r.subtopik)) & token(t) for r, t in zip(kat.itertuples(), teks)]
    fokus = kat.judul.str.replace(r" (Dasar|Lanjut) Bagian \d", "", regex=True)
    n_buku = sum(bool(x) for x in irisan)
    n_fokus = fokus[[bool(x) for x in irisan]].nunique()
    print(f"[Audit teks] frasa penuh topik/sub-topik: {frasa} dari {len(kat)} buku | "
          f"irisan kata (panjang>=4): {n_buku} buku / {n_fokus} fokus unik")


def porsi_subtopik():
    rows = []
    for s in SEEDS:
        _, r = g.buat_data_v3(s, 250)
        idx = ((r.id_buku.str[1:].astype(int) - 1) // 10) % 3 + 1
        rows.append(idx.value_counts(normalize=True).sort_index().values)
    print("[Porsi peminjaman sub-topik 1/2/3]", np.round(np.mean(rows, axis=0), 3))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    audit_teks()
    porsi_subtopik()

    D = {s: bangun(g.buat_data_v3, s) for s in SEEDS}

    # --- Validasi decay (Hybrid+rerank, bobot provider) ---
    ei.BOBOT_POP = BOBOT_PROVIDER
    val = pd.DataFrame({
        "decay": GRID_DECAY,
        "HitRate_val": [np.mean([ei.evaluasi(D[s], dc, True, "val")["HitRate@5"] for s in SEEDS])
                        for dc in GRID_DECAY]})
    best = val.sort_values(["HitRate_val", "decay"], ascending=[False, False]).iloc[0].decay
    print("\n[Validasi decay, 5 seed]\n", val.round(3).to_string(index=False), f"\nDecay terpilih: {best}")
    val.to_csv(OUT / "v3_validasi_decay.csv", index=False)

    # --- Uji 5 seed ---
    hasil = []
    for s in SEEDS:
        dn, du = D[s], bangun(g.buat_data_v3, s, (1, 1))
        ei.BOBOT_POP = 0.0
        tfidf_uni = ei.evaluasi(du, 1.0, False, "uji")
        tfidf_ng = ei.evaluasi(dn, 1.0, False, "uji")
        ei.BOBOT_POP = BOBOT_PROVIDER
        baris = [("Populer", populer_eval(dn)), ("TF-IDF unigram", tfidf_uni), ("TF-IDF n-gram", tfidf_ng),
                 ("Hybrid n-gram", ei.evaluasi(dn, 1.0, False, "uji")),
                 ("Hybrid+rerank n-gram", ei.evaluasi(dn, 1.0, True, "uji")),
                 (f"Hybrid+rerank+decay {best}", ei.evaluasi(dn, best, True, "uji"))]
        hasil += [{"seed": s, "Model": n, **m} for n, m in baris]
    h = pd.DataFrame(hasil)
    h.to_csv(OUT / "v3_uji_per_seed.csv", index=False)
    agg = h.groupby("Model", sort=False).agg(
        HitRate=("HitRate@5", "mean"), Std=("HitRate@5", "std"), Precision=("Precision@5", "mean"),
        Topik=("Topik/5", "mean"), Coverage=("Coverage", "mean")).round(3)
    print("\n[Uji 5 seed]\n", agg.to_string())
    agg.to_csv(OUT / "v3_uji_ringkas.csv")

    # --- Dekomposisi hit ---
    n = hit = lan = lan_hit = 0
    for s in SEEDS:
        d = D[s]
        pop = d.pop_counts(1)
        pn = pop / pop.max()
        for m, seq in d.seq.items():
            hist, target = seq[:-1], seq[-1]
            last = hist[-1]
            rec = ei.rekomendasi(d, hist, pn, 1.0, True)
            is_lan = d.jilid[last] == 1 and d.fokus[target] == d.fokus[last] and d.jilid[target] == 2
            n += 1
            hit += target in rec
            lan += is_lan
            lan_hit += is_lan and target in rec
    print(f"\n[Dekomposisi, Hybrid+rerank tanpa decay] hit {hit / n:.3f}; target=lanjutan pada {lan / n:.1%} mahasiswa, "
          f"terkena {lan_hit / lan:.0%}; hit dari lanjutan = {lan_hit / hit:.0%} dari seluruh hit")

    # --- Ablasi pola data (peluruhan 0,8 vs 1,0) ---
    src = Path(g.__file__).read_text(encoding="utf-8")
    drift_on = "prob_t2 = 0.20 + 0.65 * progress"
    lanjut_on = "last_book['jilid'] == 1 and rng.random() < 0.45"
    assert drift_on in src and lanjut_on in src, "generator berubah: perbarui aturan ablasi"
    no_drift = src.replace(drift_on, "prob_t2 = 0.525")
    no_lanjut = src.replace(lanjut_on, "last_book['jilid'] == 1 and False")
    varian = {"Penuh (drift + kelanjutan)": src, "Tanpa drift": no_drift, "Tanpa kelanjutan": no_lanjut,
              "Tanpa keduanya": no_drift.replace(lanjut_on, "last_book['jilid'] == 1 and False")}
    ei.BOBOT_POP = BOBOT_PROVIDER
    baris = []
    for nama, kode in varian.items():
        ns = {"__name__": "ablasi"}
        exec(kode, ns)
        sel = []
        for s in SEEDS:
            d = bangun(ns["buat_data_v3"], s)
            a = ei.evaluasi(d, 1.0, True, "uji")["HitRate@5"]
            b = ei.evaluasi(d, 0.8, True, "uji")["HitRate@5"]
            sel.append((a, b, b - a))
        sel = np.array(sel)
        baris.append({"Varian": nama, "Hit_decay_1.0": sel[:, 0].mean(), "Hit_decay_0.8": sel[:, 1].mean(),
                      "Selisih": sel[:, 2].mean(), "Seed_naik": int((sel[:, 2] > 0).sum())})
    abl = pd.DataFrame(baris)
    print("\n[Ablasi pola data]\n", abl.round(3).to_string(index=False))
    abl.to_csv(OUT / "v3_ablasi_decay.csv", index=False)

    # --- Grid bobot popularitas x decay ---
    baris = []
    for dc in (1.0, 0.8):
        for a in GRID_ALPHA:
            ei.BOBOT_POP = a
            baris.append({"decay": dc, "bobot_pop": a,
                          "Hit_val": np.mean([ei.evaluasi(D[s], dc, True, "val")["HitRate@5"] for s in SEEDS]),
                          "Hit_uji": np.mean([ei.evaluasi(D[s], dc, True, "uji")["HitRate@5"] for s in SEEDS])})
    ei.BOBOT_POP = BOBOT_PROVIDER
    grid = pd.DataFrame(baris)
    print("\n[Grid bobot popularitas, Hybrid+rerank]\n", grid.round(3).to_string(index=False))
    grid.to_csv(OUT / "v3_grid_bobot_popularitas.csv", index=False)


if __name__ == "__main__":
    main()