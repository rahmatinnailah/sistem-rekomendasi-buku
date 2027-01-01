import os
from pathlib import Path
from collections.abc import Sequence
from typing import Any

from flask import Flask, current_app, g, jsonify, render_template, request

from app.database import initialize_database, record_request
from app.recommender import (
    BookResult,
    Recommender,
    RecommenderUnavailableError,
    UnknownBookError,
    UnknownStudentError,
    load_recommender,
)


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def create_app(test_config: dict[str, Any] | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_mapping(
        DATABASE=os.environ.get(
            "APP_DATABASE_PATH", str(Path(__file__).with_name("logs.db"))
        ),
        MODEL_PATH=os.environ.get(
            "APP_MODEL_PATH", str(PROJECT_ROOT / "models" / "recommender_model.joblib")
        ),
        RECOMMENDER_MODULE=os.environ.get(
            "APP_RECOMMENDER_MODULE", "src.recommender"
        ),
        RECOMMENDER=None,
    )
    if test_config:
        app.config.update(test_config)

    initialize_database(app.config["DATABASE"])

    def get_recommender() -> Recommender:
        configured_recommender = app.config["RECOMMENDER"]
        if configured_recommender is not None:
            return configured_recommender

        if "recommender" not in app.extensions:
            app.extensions["recommender"] = load_recommender(
                app.config["RECOMMENDER_MODULE"], app.config["MODEL_PATH"]
            )
        return app.extensions["recommender"]

    def finish(
        operation: str,
        results: Sequence[BookResult],
        **payload: object,
    ):
        g.log_operation = operation
        g.log_result_count = len(results)
        return jsonify({**payload, "rekomendasi": results})

    @app.after_request
    def log_request(response):
        operation = getattr(g, "log_operation", None)
        if operation is not None:
            record_request(
                app.config["DATABASE"],
                operation,
                response.status_code,
                getattr(g, "log_result_count", 0),
            )
        return response

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/buku")
    def search_books():
        query = request.args.get("q", "").strip()
        g.log_operation = "book_search"
        if not query:
            g.log_result_count = 0
            return jsonify({"buku": []})

        try:
            books = list(get_recommender().search_books(query, limit=20))[:20]
        except RecommenderUnavailableError as error:
            current_app.logger.error("Recommender unavailable: %s", error)
            return jsonify(
                {
                    "error": "recommender_unavailable",
                    "message": "Model rekomendasi belum tersedia atau belum dikonfigurasi.",
                }
            ), 503

        g.log_result_count = len(books)
        return jsonify({"buku": books})

    @app.get("/rekomendasi/<student_id>")
    def recommend_for_student(student_id: str):
        g.log_operation = "student_recommendations"
        try:
            results = list(
                get_recommender().recommend_for_student(student_id, limit=5)
            )[:5]
        except RecommenderUnavailableError as error:
            current_app.logger.error("Recommender unavailable: %s", error)
            return jsonify(
                {
                    "error": "recommender_unavailable",
                    "message": "Model rekomendasi belum tersedia atau belum dikonfigurasi.",
                }
            ), 503
        except UnknownStudentError:
            return jsonify(
                {
                    "error": "unknown_student",
                    "message": "ID mahasiswa tidak ditemukan.",
                }
            ), 404

        return finish("student_recommendations", results, id_mhs=student_id)

    @app.get("/buku/<book_id>/mirip")
    def similar_books(book_id: str):
        g.log_operation = "similar_books"
        try:
            results = list(get_recommender().similar_books(book_id, limit=5))[:5]
        except RecommenderUnavailableError as error:
            current_app.logger.error("Recommender unavailable: %s", error)
            return jsonify(
                {
                    "error": "recommender_unavailable",
                    "message": "Model rekomendasi belum tersedia atau belum dikonfigurasi.",
                }
            ), 503
        except UnknownBookError:
            return jsonify(
                {"error": "unknown_book", "message": "ID buku tidak ditemukan."}
            ), 404

        return finish("similar_books", results, id_buku=book_id)

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")