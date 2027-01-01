"""
Provider model Kelompok 5 sesuai kontrak app/README.md.

Logika: hybrid = cosine TF-IDF (judul + deskripsi) + 0,3 x popularitas ternormalisasi.
Cold start: mahasiswa terdaftar tanpa riwayat -> ranking populer.
Mahasiswa / buku tidak dikenal -> UnknownStudentError / UnknownBookError.
"""
from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.recommender import (
    RecommenderUnavailableError,
    UnknownBookError,
    UnknownStudentError,
)

K = 5
BOBOT_POPULARITAS = 0.3  # ditetapkan di awal, bukan hasil tuning
MAKS_PER_TOPIK = 3        # batas re-ranking keberagaman, ditetapkan di awal
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "datasetv2"
DEFAULT_MODEL_PATH = ROOT / "models" / "recommender_model.joblib"


def build_bundle(katalog: pd.DataFrame, riwayat: pd.DataFrame,
                 mahasiswa_terdaftar: set[str] | None = None) -> dict:
    """Bangun artefak model dari data mentah. Dipakai saat training/penyimpanan."""
    katalog = katalog.reset_index(drop=True)
    vectorizer = TfidfVectorizer()
    matriks = vectorizer.fit_transform(katalog.judul + " " + katalog.deskripsi)
    counts = riwayat.id_buku.value_counts()
    pop = (counts / counts.max()).reindex(katalog.id_buku).fillna(0).values
    known = set(riwayat.id_mhs) | set(mahasiswa_terdaftar or [])
    return {
        "katalog": katalog,
        "vectorizer": vectorizer,
        "matriks": matriks,
        "popularitas": pop,
        "riwayat": riwayat,
        "mahasiswa_terdaftar": known,
    }


def simpan_bundle(bundle: dict, path: str | Path = DEFAULT_MODEL_PATH) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, path)
    return path


def _ke_dict(katalog: pd.DataFrame, i: int, skor: float, alasan: str) -> dict:
    baris = katalog.iloc[i]
    return {
        "id_buku": baris.id_buku,
        "judul": baris.judul,
        "deskripsi": baris.deskripsi,
        "kategori": baris.topik,
        "skor": round(float(skor), 4),
        "alasan": alasan,
    }


class ProviderRekomender:
    """Implementasi metode yang diminta app/recommender.py (Protocol Recommender)."""

    def __init__(self, bundle: dict):
        self.katalog = bundle["katalog"]
        self.vectorizer = bundle["vectorizer"]
        self.M = bundle["matriks"]
        self.pop = bundle["popularitas"]
        self.riwayat = bundle["riwayat"]
        self.mahasiswa_terdaftar = bundle["mahasiswa_terdaftar"]
        self.idx = {b: i for i, b in enumerate(self.katalog.id_buku)}

    def _pinjaman(self, id_mhs: str) -> list[int]:
        sub = self.riwayat[self.riwayat.id_mhs == id_mhs].sort_values("urutan")
        return [self.idx[b] for b in sub.id_buku if b in self.idx]

    def search_books(self, query: str, limit: int = 20) -> list[dict]:
        if not query.strip():
            return []
        q = self.vectorizer.transform([query])
        skor = cosine_similarity(q, self.M)[0]
        urut = [i for i in np.argsort(-skor) if skor[i] > 0][:limit]
        return [_ke_dict(self.katalog, i, skor[i], "cocok dengan kata kunci pencarian")
                for i in urut]

    def recommend_for_student(self, student_id: str, limit: int = K) -> list[dict]:
        if student_id not in self.mahasiswa_terdaftar:
            raise UnknownStudentError(student_id)
        rows = self._pinjaman(student_id)
        if not rows:  # cold start: mahasiswa terdaftar tanpa riwayat
            skor = self.pop.astype(float).copy()
            alasan = "populer di kalangan mahasiswa"
        else:
            profil = np.asarray(self.M[rows].mean(axis=0))
            skor = cosine_similarity(profil, self.M)[0] + BOBOT_POPULARITAS * self.pop
            alasan = "mirip dengan buku yang pernah Anda pinjam"
        skor = skor.astype(float)
        skor[rows] = -np.inf  # buku yang sudah dipinjam tidak direkomendasikan
        urutan = np.argsort(-skor)
        if rows:  # re-ranking keberagaman hanya untuk jalur hybrid (sama dengan evaluasi)
            urut = self._rerank(urutan, skor, limit)
        else:
            urut = urutan[:limit]
        return [_ke_dict(self.katalog, i, skor[i], alasan) for i in urut]

    def _rerank(self, urutan, skor, limit: int) -> list[int]:
        """Ambil kandidat berurutan skor, maksimal MAKS_PER_TOPIK buku per topik."""
        topik = self.katalog.topik.values
        hasil, hitung = [], {}
        for i in urutan:
            if not np.isfinite(skor[i]):
                continue  # buku yang sudah dipinjam
            t = topik[i]
            if hitung.get(t, 0) >= MAKS_PER_TOPIK:
                continue
            hasil.append(i)
            hitung[t] = hitung.get(t, 0) + 1
            if len(hasil) == limit:
                break
        return hasil

    def similar_books(self, book_id: str, limit: int = K) -> list[dict]:
        if book_id not in self.idx:
            raise UnknownBookError(book_id)
        i = self.idx[book_id]
        skor = cosine_similarity(self.M[i], self.M)[0]
        skor[i] = -np.inf  # buku sumber tidak ikut dalam hasil
        urut = np.argsort(-skor)[:limit]
        return [_ke_dict(self.katalog, j, skor[j], "mirip dari judul dan deskripsi")
                for j in urut]


def create_recommender(model_path: str = str(DEFAULT_MODEL_PATH)) -> ProviderRekomender:
    """Factory yang dipanggil app/recommender.py. Muat artefak; jika belum ada, bangun dari data."""
    path = Path(model_path)
    if path.exists():
        return ProviderRekomender(joblib.load(path))
    katalog_csv = DATA_DIR / "katalog_buku.csv"
    riwayat_csv = DATA_DIR / "riwayat_pinjam.csv"
    if not (katalog_csv.exists() and riwayat_csv.exists()):
        raise RecommenderUnavailableError(
            f"Artefak model '{path}' dan data mentah di '{DATA_DIR}' tidak ditemukan.")
    bundle = build_bundle(pd.read_csv(katalog_csv), pd.read_csv(riwayat_csv))
    return ProviderRekomender(bundle)