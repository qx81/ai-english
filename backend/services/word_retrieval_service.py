from langchain_core.callbacks import CallbackManagerForRetrieverRun
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from pydantic import ConfigDict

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


def format_words_as_context(words: list[dict]) -> str:
    if not words:
        return "None"

    lines = []
    for index, item in enumerate(words, start=1):
        word = item.get("word", "")
        meaning = item.get("meaning") or ""
        difficulty = item.get("difficulty") or ""
        example = item.get("example") or ""

        lines.append(
            f"{index}. {word}: {meaning} "
            f"(difficulty: {difficulty}, example: {example})"
        )

    return "\n".join(lines)


def format_documents_as_context(documents: list[Document]) -> str:
    if not documents:
        return "None"

    return "\n".join(
        f"{index}. {document.page_content}"
        for index, document in enumerate(documents, start=1)
    )


def words_to_documents(words: list[dict]) -> list[Document]:
    documents = []
    for item in words:
        word = item.get("word", "")
        meaning = item.get("meaning") or ""
        difficulty = item.get("difficulty") or ""
        example = item.get("example") or ""

        documents.append(
            Document(
                page_content=(
                    f"{word}: {meaning} "
                    f"(difficulty: {difficulty}, example: {example})"
                ),
                metadata={
                    "word_id": item.get("word_id"),
                    "word_book_id": item.get("word_book_id"),
                    "word": word,
                    "meaning": meaning,
                    "difficulty": difficulty,
                    "example": example,
                    "score": item.get("score"),
                },
            )
        )

    return documents


class WordSceneRetriever(BaseRetriever):
    word_book_id: int
    top_k: int = 10
    model_config = ConfigDict(arbitrary_types_allowed=True)

    def _get_relevant_documents(
        self,
        query: str,
        *,
        run_manager: CallbackManagerForRetrieverRun,
    ) -> list[Document]:
        import asyncio

        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            words = asyncio.run(retrieve_words_by_scene(query, self.word_book_id, self.top_k))
            return words_to_documents(words)

        raise RuntimeError("WordSceneRetriever cannot run inside an active event loop.")
