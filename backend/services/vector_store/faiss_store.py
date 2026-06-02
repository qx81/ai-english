import json

import faiss
import numpy as np

from config import BACKEND_DIR
from services.vector_store.base import BaseVectorStore


VECTOR_STORE_DIR = BACKEND_DIR / "vector_store"
INDEX_PATH = VECTOR_STORE_DIR / "words.faiss"
META_PATH = VECTOR_STORE_DIR / "words_meta.json"
HNSW_M = 32
HNSW_EF_CONSTRUCTION = 80
HNSW_EF_SEARCH = 64


class FaissVectorStore(BaseVectorStore):
    def build_index(self, items: list[dict]) -> None:
        if not items:
            raise ValueError("No word items available to build vector index.")

        embeddings = [item.get("embedding") for item in items]
        if any(not embedding for embedding in embeddings):
            raise ValueError("Every item must include a non-empty embedding.")

        vectors = np.array(embeddings, dtype="float32")
        if vectors.ndim != 2:
            raise ValueError("Embeddings must be a 2D array.")

        faiss.normalize_L2(vectors)
        index = faiss.IndexHNSWFlat(vectors.shape[1], HNSW_M, faiss.METRIC_INNER_PRODUCT)
        index.hnsw.efConstruction = HNSW_EF_CONSTRUCTION
        index.hnsw.efSearch = HNSW_EF_SEARCH
        index.add(vectors)

        metadata = [{key: value for key, value in item.items() if key != "embedding"} for item in items]

        VECTOR_STORE_DIR.mkdir(parents=True, exist_ok=True)
        faiss.write_index(index, str(INDEX_PATH))
        META_PATH.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")

    def search(
        self,
        query_vector: list[float],
        word_book_id: int,
        top_k: int = 10,
    ) -> list[dict]:
        if not INDEX_PATH.exists() or not META_PATH.exists():
            raise FileNotFoundError("词库向量索引不存在，请先运行 python scripts/build_word_index.py")

        index = faiss.read_index(str(INDEX_PATH))
        if hasattr(index, "hnsw"):
            index.hnsw.efSearch = HNSW_EF_SEARCH

        metadata = json.loads(META_PATH.read_text(encoding="utf-8"))
        query = np.array([query_vector], dtype="float32")
        faiss.normalize_L2(query)

        search_k = min(len(metadata), max(50, top_k * 5))
        scores, indices = index.search(query, search_k)

        results: list[dict] = []
        for score, item_index in zip(scores[0], indices[0]):
            if item_index < 0:
                continue

            item = metadata[item_index]
            if int(item.get("word_book_id", 0)) != int(word_book_id):
                continue

            results.append({**item, "score": float(score)})
            if len(results) >= top_k:
                break

        return results
