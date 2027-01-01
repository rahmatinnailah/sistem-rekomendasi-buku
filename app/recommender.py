import importlib
from collections.abc import Sequence
from typing import Protocol


BookResult = dict[str, object]


class Recommender(Protocol):
    def search_books(self, query: str, limit: int = 20) -> Sequence[BookResult]:
        """Find books by title or description."""

    def recommend_for_student(
        self, student_id: str, limit: int = 5
    ) -> Sequence[BookResult]:
        """Return recommendations, including cold-start results for known students."""

    def similar_books(self, book_id: str, limit: int = 5) -> Sequence[BookResult]:
        """Return similar books using title and description."""


class RecommenderUnavailableError(RuntimeError):
    pass


class UnknownStudentError(LookupError):
    pass


class UnknownBookError(LookupError):
    pass


def load_recommender(module_name: str, model_path: str) -> Recommender:
    try:
        module = importlib.import_module(module_name)
    except ModuleNotFoundError as error:
        if error.name == module_name or module_name.startswith(f"{error.name}."):
            raise RecommenderUnavailableError(
                f"Model module '{module_name}' is not available."
            ) from error
        raise

    factory = getattr(module, "create_recommender", None)
    if not callable(factory):
        raise RecommenderUnavailableError(
            f"Model module '{module_name}' must define create_recommender(model_path)."
        )

    recommender = factory(model_path=model_path)
    required_methods = ("search_books", "recommend_for_student", "similar_books")
    missing_methods = [
        method for method in required_methods if not callable(getattr(recommender, method, None))
    ]
    if missing_methods:
        raise RecommenderUnavailableError(
            "The model provider is missing required methods: "
            + ", ".join(missing_methods)
        )
    return recommender
