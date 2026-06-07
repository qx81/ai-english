from services.ai_service import generate_sentence_from_documents_with_ai
from services.word_retrieval_service import WordSceneRetriever


def generate_sentence_with_rag(
    *,
    scene_text: str,
    word_book_id: int,
    word_book_name: str,
    top_k: int = 10,
) -> dict | None:
    ai_result, _ = generate_sentence_with_rag_context(
        scene_text=scene_text,
        word_book_id=word_book_id,
        word_book_name=word_book_name,
        top_k=top_k,
    )
    return ai_result


def generate_sentence_with_rag_context(
    *,
    scene_text: str,
    word_book_id: int,
    word_book_name: str,
    top_k: int = 10,
) -> tuple[dict | None, list[dict]]:
    retriever = WordSceneRetriever(word_book_id=word_book_id, top_k=top_k)
    documents = retriever.invoke(scene_text)
    retrieved_words = documents_to_words(documents)

    ai_result = generate_sentence_from_documents_with_ai(
        scene_name=scene_text,
        scene_prompt=scene_text,
        word_book_name=word_book_name,
        documents=documents,
    )
    return ai_result, retrieved_words


def documents_to_words(documents) -> list[dict]:
    return [
        {
            "word_id": document.metadata.get("word_id"),
            "word_book_id": document.metadata.get("word_book_id"),
            "word": document.metadata.get("word"),
            "meaning": document.metadata.get("meaning"),
            "difficulty": document.metadata.get("difficulty"),
            "example": document.metadata.get("example"),
            "score": document.metadata.get("score"),
        }
        for document in documents
    ]
