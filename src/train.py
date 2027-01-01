"""
Bangun dan simpan artefak model rekomendasi.

Pemakaian (dari root proyek):
    python src/train.py
    python src/train.py --data data/datasetv2 --out models/recommender_model.joblib
"""
import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from recommender import DATA_DIR, DEFAULT_MODEL_PATH, build_bundle, simpan_bundle  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description="Bangun artefak model rekomendasi buku.")
    ap.add_argument("--data", default=str(DATA_DIR), help="folder berisi katalog_buku.csv dan riwayat_pinjam.csv")
    ap.add_argument("--out", default=str(DEFAULT_MODEL_PATH), help="lokasi file .joblib keluaran")
    args = ap.parse_args()

    data = Path(args.data)
    katalog = pd.read_csv(data / "katalog_buku.csv")
    riwayat = pd.read_csv(data / "riwayat_pinjam.csv")

    bundle = build_bundle(katalog, riwayat)
    path = simpan_bundle(bundle, args.out)

    print(f"Buku: {len(katalog)} | Mahasiswa: {riwayat.id_mhs.nunique()} | Transaksi: {len(riwayat)}")
    print(f"Artefak disimpan di: {path} ({path.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
