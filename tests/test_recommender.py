"""Uji provider model sesuai kontrak app/README.md. Data kecil buatan sendiri."""
import sys
import pathlib

import pandas as pd
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from app.recommender import (  # noqa: E402
    RecommenderUnavailableError,
    UnknownBookError,
    UnknownStudentError,
)
from recommender import K, MAKS_PER_TOPIK, build_bundle, create_recommender, ProviderRekomender  # noqa: E402

WAJIB = {"id_buku", "judul", "deskripsi", "kategori"}


@pytest.fixture
def rek():
    katalog = pd.DataFrame({
        "id_buku": [f"B{i:03d}" for i in range(1, 11)],
        "topik": ["jaringan"] * 3 + ["basis data"] * 3 + ["keamanan"] * 4,
        "judul": [f"Buku {i}" for i in range(1, 11)],
        "deskripsi": ["jaringan router protokol"] * 3 + ["basis data kueri tabel"] * 3
                     + ["enkripsi keamanan serangan"] * 4,
    })
    riwayat = pd.DataFrame({
        "id_mhs": ["M1", "M1", "M2", "M2", "M3"],
        "urutan": [0, 1, 0, 1, 0],
        "id_buku": ["B001", "B002", "B004", "B005", "B007"],
    })
    # M4 terdaftar tapi belum punya riwayat (cold start)
    bundle = build_bundle(katalog, riwayat, mahasiswa_terdaftar={"M4"})
    return ProviderRekomender(bundle)


def test_buku_yang_sudah_dipinjam_tidak_direkomendasikan(rek):
    for mhs, pinjam in [("M1", {"B001", "B002"}), ("M2", {"B004", "B005"})]:
        hasil = {r["id_buku"] for r in rek.recommend_for_student(mhs)}
        assert hasil.isdisjoint(pinjam), f"{mhs} menerima buku yang sudah dipinjam"


def test_rekomendasi_berisi_k_item_unik_dengan_kolom_kontrak(rek):
    for mhs in ["M1", "M2", "M3"]:
        hasil = rek.recommend_for_student(mhs)
        assert len(hasil) == K
        assert len({r["id_buku"] for r in hasil}) == K
        assert all(WAJIB <= set(r) for r in hasil)


def test_cold_start_mahasiswa_terdaftar_mengembalikan_populer(rek):
    hasil = rek.recommend_for_student("M4")
    assert len(hasil) == K
    assert all(r["alasan"] == "populer di kalangan mahasiswa" for r in hasil)


def test_mahasiswa_tidak_dikenal_menimbulkan_unknown_student(rek):
    with pytest.raises(UnknownStudentError):
        rek.recommend_for_student("M_TIDAK_ADA")


def test_buku_mirip_tidak_menyertakan_sumber_dan_kolom_kontrak(rek):
    hasil = rek.similar_books("B001")
    assert "B001" not in {r["id_buku"] for r in hasil}
    assert len(hasil) == K
    assert all(WAJIB <= set(r) for r in hasil)


def test_buku_tidak_dikenal_menimbulkan_unknown_book(rek):
    with pytest.raises(UnknownBookError):
        rek.similar_books("X999")


def test_search_books_mengembalikan_kecocokan(rek):
    hasil = rek.search_books("enkripsi keamanan")
    assert hasil and all(WAJIB <= set(r) for r in hasil)
    assert hasil[0]["kategori"] == "keamanan"


def test_create_recommender_memuat_artefak_yang_disimpan(rek, tmp_path):
    from recommender import simpan_bundle
    katalog = pd.DataFrame({"id_buku": ["B1", "B2", "B3"], "topik": ["a", "a", "b"],
                            "judul": ["x", "y", "z"], "deskripsi": ["satu", "dua", "tiga"]})
    riwayat = pd.DataFrame({"id_mhs": ["M1", "M1"], "urutan": [0, 1], "id_buku": ["B1", "B2"]})
    path = simpan_bundle(build_bundle(katalog, riwayat), tmp_path / "m.joblib")
    provider = create_recommender(str(path))
    assert isinstance(provider, ProviderRekomender)
    assert provider.recommend_for_student("M1", limit=1)[0]["id_buku"] == "B3"


def test_artefak_dan_data_tidak_ada_menimbulkan_unavailable(tmp_path, monkeypatch):
    import recommender
    monkeypatch.setattr(recommender, "DATA_DIR", tmp_path)  # tidak ada data mentah
    with pytest.raises(RecommenderUnavailableError):
        create_recommender(str(tmp_path / "tidak_ada.joblib"))


def test_reranking_membatasi_buku_per_topik():
    """Satu topik mendominasi katalog dan riwayat; hasil tidak boleh melebihi batas per topik."""
    katalog = pd.DataFrame({
        "id_buku": [f"A{i}" for i in range(10)] + [f"B{i}" for i in range(4)],
        "topik": ["dominan"] * 10 + ["lain"] * 4,
        "judul": [f"Buku {i}" for i in range(14)],
        "deskripsi": ["model regresi prediksi"] * 10 + ["tabel kueri relasi"] * 4,
    })
    riwayat = pd.DataFrame({"id_mhs": ["M1", "M1"], "urutan": [0, 1], "id_buku": ["A0", "A1"]})
    prov = ProviderRekomender(build_bundle(katalog, riwayat))
    hasil = prov.recommend_for_student("M1")
    topik = pd.Series([r["kategori"] for r in hasil]).value_counts()
    assert len(hasil) == K
    assert topik.max() <= MAKS_PER_TOPIK
    assert "lain" in topik.index  # topik lain benar-benar muncul