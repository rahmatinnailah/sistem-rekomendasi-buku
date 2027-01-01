from contextlib import closing
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app.app import create_app
from app.recommender import UnknownBookError, UnknownStudentError


def make_book(index: int, category: str) -> dict[str, object]:
    return {
        "id_buku": f"BOOK-{index}",
        "judul": f"Book Title {index}",
        "deskripsi": f"Detailed description about topic {index}.",
        "kategori": category,
        "skor": 0.9 - index / 100,
        "alasan": "Judul dan deskripsi memiliki topik yang serupa.",
    }


class FakeRecommender:
    def __init__(self) -> None:
        self.books = [
            make_book(1, "AI"),
            make_book(2, "Data"),
            make_book(3, "Backend"),
            make_book(4, "Security"),
            make_book(5, "Algorithms"),
            make_book(6, "AI"),
        ]
        self.search_queries: list[str] = []
        self.student_limits: list[int] = []
        self.similar_limits: list[int] = []

    def search_books(self, query: str, limit: int = 20) -> list[dict[str, object]]:
        self.search_queries.append(query)
        matches = [
            book
            for book in self.books
            if query.casefold() in str(book["judul"]).casefold()
            or query.casefold() in str(book["deskripsi"]).casefold()
        ]
        return matches[:limit]

    def recommend_for_student(
        self, student_id: str, limit: int = 5
    ) -> list[dict[str, object]]:
        self.student_limits.append(limit)
        if student_id == "MHS-UNKNOWN":
            raise UnknownStudentError(student_id)
        results = self.books[:5]
        if student_id == "MHS-COLD":
            results = [
                {**book, "alasan": "Rekomendasi populer untuk cold start."}
                for book in results
            ]
        return results[:limit]

    def similar_books(self, book_id: str, limit: int = 5) -> list[dict[str, object]]:
        self.similar_limits.append(limit)
        if book_id not in {str(book["id_buku"]) for book in self.books}:
            raise UnknownBookError(book_id)
        return [book for book in self.books if book["id_buku"] != book_id][:limit]


class FlaskIntegrationScenarios(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temporary_directory.name) / "logs.db"
        self.recommender = FakeRecommender()
        self.app = create_app(
            {
                "TESTING": True,
                "DATABASE": str(self.database_path),
                "RECOMMENDER": self.recommender,
            }
        )
        self.client = self.app.test_client()

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def test_homepage_renders_search_and_student_forms(self) -> None:
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"book-search-form", response.data)
        self.assertIn(b"student-form", response.data)

    def test_book_search_uses_title_and_description_provider(self) -> None:
        response = self.client.get("/buku?q=description")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json["buku"]), 6)
        self.assertEqual(self.recommender.search_queries, ["description"])
        self.assertIn("judul", response.json["buku"][0])
        self.assertIn("deskripsi", response.json["buku"][0])

    def test_active_student_gets_five_diverse_recommendations(self) -> None:
        response = self.client.get("/rekomendasi/MHS-AKTIF")
        recommendations = response.json["rekomendasi"]

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(recommendations), 5)
        self.assertEqual(self.recommender.student_limits, [5])
        self.assertGreaterEqual(
            len({book["kategori"] for book in recommendations}), 4
        )

    def test_known_student_without_history_gets_cold_start(self) -> None:
        response = self.client.get("/rekomendasi/MHS-COLD")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json["rekomendasi"]), 5)
        self.assertTrue(
            all(
                "cold start" in book["alasan"].lower()
                for book in response.json["rekomendasi"]
            )
        )

    def test_unknown_student_returns_not_found(self) -> None:
        response = self.client.get("/rekomendasi/MHS-UNKNOWN")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json["error"], "unknown_student")

    def test_similar_books_returns_five_results_with_title_and_description(self) -> None:
        response = self.client.get("/buku/BOOK-1/mirip")
        recommendations = response.json["rekomendasi"]

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(recommendations), 5)
        self.assertEqual(self.recommender.similar_limits, [5])
        self.assertNotIn("BOOK-1", {book["id_buku"] for book in recommendations})
        self.assertTrue(
            all("judul" in book and "deskripsi" in book for book in recommendations)
        )

    def test_unknown_book_returns_not_found(self) -> None:
        response = self.client.get("/buku/NOT-A-BOOK/mirip")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json["error"], "unknown_book")

    def test_sqlite_logs_metadata_without_user_or_book_titles(self) -> None:
        self.client.get("/rekomendasi/MHS-PRIVATE-001")
        self.client.get("/buku/BOOK-1/mirip")
        self.client.get("/buku?q=Book")

        with closing(sqlite3.connect(self.database_path)) as connection:
            columns = {
                row[1] for row in connection.execute("PRAGMA table_info(request_log)")
            }
            rows = connection.execute(
                "SELECT operation, status_code, result_count FROM request_log"
            ).fetchall()

        self.assertEqual(
            columns,
            {"id", "requested_at", "operation", "status_code", "result_count"},
        )
        self.assertEqual(len(rows), 3)
        self.assertIn(("student_recommendations", 200, 5), rows)
        self.assertIn(("similar_books", 200, 5), rows)
        self.assertIn(("book_search", 200, 6), rows)
        self.assertNotIn("MHS-PRIVATE-001", repr(rows))
        self.assertNotIn("Book Title", repr(rows))

    def test_model_unavailable_returns_service_unavailable_and_logs_status(self) -> None:
        unavailable_app = create_app(
            {
                "TESTING": True,
                "DATABASE": str(self.database_path),
                "RECOMMENDER": None,
                "RECOMMENDER_MODULE": "missing_model_module",
            }
        )

        response = unavailable_app.test_client().get("/buku/BOOK-1/mirip")

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json["error"], "recommender_unavailable")
        with closing(sqlite3.connect(self.database_path)) as connection:
            row = connection.execute(
                "SELECT operation, status_code, result_count FROM request_log "
                "ORDER BY id DESC LIMIT 1"
            ).fetchone()
        self.assertEqual(row, ("similar_books", 503, 0))


if __name__ == "__main__":
    unittest.main()