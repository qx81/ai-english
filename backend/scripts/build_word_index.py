import asyncio
import sys
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from database import SessionLocal
from models.word import Word
from services.embedding_service import get_embedding
from services.vector_store import get_vector_store


async def build_word_index() -> None:
    db = SessionLocal()
    try:
        words = db.query(Word).order_by(Word.id.asc()).all()
        if not words:
            raise RuntimeError("words 表中没有可构建索引的数据")

        items = []
        for index, word in enumerate(words, start=1):
            embedding_text = build_embedding_text(word)
            embedding = await get_embedding(embedding_text)
            items.append(
                {
                    "word_id": word.id,
                    "word_book_id": word.word_book_id,
                    "word": word.word,
                    "meaning": word.meaning,
                    "difficulty": word.difficulty,
                    "example": word.example,
                    "embedding": embedding,
                }
            )
            print(f"Embedded {index}/{len(words)}: {word.word}")

        get_vector_store().build_index(items)
        print("Word vector index built successfully.")
    finally:
        db.close()


def build_embedding_text(word: Word) -> str:
    return f"""单词：{word.word}
中文意思：{word.meaning or ""}
难度：{word.difficulty}
例句：{word.example or ""}"""


if __name__ == "__main__":
    asyncio.run(build_word_index())
