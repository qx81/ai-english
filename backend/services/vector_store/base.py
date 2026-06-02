from abc import ABC, abstractmethod


class BaseVectorStore(ABC):
    @abstractmethod
    def build_index(self, items: list[dict]) -> None:
        pass

    @abstractmethod
    def search(
        self,
        query_vector: list[float],
        word_book_id: int,
        top_k: int = 10,
    ) -> list[dict]:
        pass
