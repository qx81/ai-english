import argparse
import csv
from pathlib import Path

from database import Base, SessionLocal, engine
from models import Word, WordBook


def import_words(file_path: str, word_book_name: str, level: str | None = None):
    Base.metadata.create_all(bind=engine)
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {path}")

    db = SessionLocal()
    inserted = 0
    updated = 0
    skipped = 0

    try:
        word_book = db.query(WordBook).filter(WordBook.name == word_book_name).first()
        if word_book is None:
            word_book = WordBook(
                name=word_book_name,
                level=level or word_book_name,
                description=f"{word_book_name} imported vocabulary",
            )
            db.add(word_book)
            db.flush()

        with path.open("r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            if has_headers(reader.fieldnames or []):
                rows = reader
            else:
                file.seek(0)
                rows = csv.DictReader(
                    file,
                    fieldnames=["word", "meaning", "difficulty", "example"],
                )

            for row in rows:
                word = clean(row.get("word")).lower()
                if not word:
                    skipped += 1
                    continue

                existing = (
                    db.query(Word)
                    .filter(Word.word_book_id == word_book.id, Word.word == word)
                    .first()
                )
                payload = {
                    "meaning": clean(row.get("meaning")),
                    "difficulty": parse_difficulty(row.get("difficulty")),
                    "example": clean(row.get("example")),
                }

                if existing:
                    existing.meaning = payload["meaning"]
                    existing.difficulty = payload["difficulty"]
                    existing.example = payload["example"]
                    updated += 1
                else:
                    db.add(Word(word_book_id=word_book.id, word=word, **payload))
                    inserted += 1

        db.commit()
    finally:
        db.close()

    return {"inserted": inserted, "updated": updated, "skipped": skipped}


def has_headers(headers: list[str]) -> bool:
    return "word" in headers


def clean(value):
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def parse_difficulty(value) -> int:
    try:
        difficulty = int(value)
    except (TypeError, ValueError):
        return 1
    return min(max(difficulty, 1), 5)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Import vocabulary words from CSV.")
    parser.add_argument("--file", required=True, help="CSV file path")
    parser.add_argument("--book", required=True, help="Word book name, for example IELTS or CET6")
    parser.add_argument("--level", default=None, help="Optional word book level")
    args = parser.parse_args()

    result = import_words(args.file, args.book, args.level)
    print(
        f"Import finished. inserted={result['inserted']}, "
        f"updated={result['updated']}, skipped={result['skipped']}"
    )
