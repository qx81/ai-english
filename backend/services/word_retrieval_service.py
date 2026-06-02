from services.embedding_service import get_embedding
from services.vector_store import get_vector_store


async def retrieve_words_by_scene(
    scene_text: str,
    word_book_id: int,
    top_k: int = 10,
) -> list[dict]:
    query_vector = await get_embedding(scene_text)
    vector_store = get_vector_store()
    return vector_store.search(query_vector, word_book_id, top_k)
