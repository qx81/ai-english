from database import Base, SessionLocal, engine
from models import PracticeRecord, ScenePrompt, Word, WordBook


SCENES = [
    ("酒店", "Generate practical English sentences for hotel reservations and stays."),
    ("餐厅", "Generate practical English sentences for restaurants and ordering food."),
    ("机场", "Generate practical English sentences for airport travel."),
    ("面试", "Generate practical English sentences for job interviews."),
]

WORD_BOOKS = [
    ("IELTS", "IELTS", "IELTS practice vocabulary"),
    ("CET6", "CET6", "CET6 practice vocabulary"),
    ("TOEFL", "TOEFL", "TOEFL practice vocabulary"),
]

WORDS = {
    "IELTS": ["reserve", "accommodation", "convenient", "conference", "suitable"],
    "CET6": ["recommend", "specialty", "depart", "position", "experience"],
    "TOEFL": ["sustainable", "perspective", "significant", "analysis", "environment"],
}


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        for name, prompt in SCENES:
            scene = db.query(ScenePrompt).filter(ScenePrompt.name == name).first()
            if scene is None:
                db.add(ScenePrompt(name=name, prompt=prompt))

        for name, level, description in WORD_BOOKS:
            word_book = db.query(WordBook).filter(WordBook.name == name).first()
            if word_book is None:
                word_book = WordBook(name=name, level=level, description=description)
                db.add(word_book)
                db.flush()

            for word in WORDS[name]:
                exists = (
                    db.query(Word)
                    .filter(Word.word_book_id == word_book.id, Word.word == word)
                    .first()
                )
                if exists is None:
                    db.add(
                        Word(
                            word_book_id=word_book.id,
                            word=word,
                            meaning=f"Test meaning for {word}",
                            difficulty=1,
                            example=f"Example sentence for {word}.",
                        )
                    )

        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed()
    print("Seed data inserted.")
