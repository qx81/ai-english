from config import get_settings
from services.vector_store.base import BaseVectorStore


def get_vector_store() -> BaseVectorStore:
    settings = get_settings()
    store_type = (settings.vector_store_type or "faiss").lower()

    if store_type == "faiss":
        from services.vector_store.faiss_store import FaissVectorStore

        return FaissVectorStore()

    raise ValueError(f"Unsupported vector store type: {store_type}")
