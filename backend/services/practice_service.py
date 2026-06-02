import random

from fastapi import HTTPException
from sqlalchemy.orm import Session

from models.practice_record import PracticeRecord
from models.scene import ScenePrompt
from models.word import Word
from models.word_book import WordBook
from services.sentence_service import build_sentence, tokenize_sentence


def generate_practice(db: Session, scene_id: int, word_book_id: int) -> PracticeRecord:
    scene = db.get(ScenePrompt, scene_id)
    word_book = db.get(WordBook, word_book_id)

    if scene is None:
        raise HTTPException(status_code=404, detail="场景不存在")
    if word_book is None:
        raise HTTPException(status_code=404, detail="词库不存在")

    words = db.query(Word).filter(Word.word_book_id == word_book_id).all()
    target_words = random.sample(words, k=min(len(words), 5)) if words else []
    sentence, chinese_sentence, generation_source = build_sentence(
        scene_name=scene.name,
        scene_prompt=scene.prompt,
        word_book_name=word_book.name,
        target_words=[item.word for item in target_words],
    )
    display_tokens, blank_answers = tokenize_sentence(sentence)

    record = PracticeRecord(
        scene_id=scene.id,
        word_book_id=word_book.id,
        original_sentence=sentence,
        display_tokens=display_tokens,
        blank_answers=blank_answers,
        user_answers={},
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    record.chinese_sentence = chinese_sentence
    record.generation_source = generation_source
    return record


def submit_practice(db: Session, record_id: int, answers: dict[str, str]) -> dict:
    record = db.get(PracticeRecord, record_id)
    if record is None:
        raise HTTPException(status_code=404, detail="练习记录不存在")

    blank_answers = record.blank_answers or {}
    detail = {}
    correct_count = 0

    for blank_id, correct_answer in blank_answers.items():
        user_answer = (answers.get(str(blank_id)) or "").strip()
        is_right = user_answer.lower() == str(correct_answer).strip().lower()
        if is_right:
            correct_count += 1

        detail[str(blank_id)] = {
            "user_answer": user_answer,
            "correct_answer": correct_answer,
            "is_right": is_right,
        }

    total_count = len(blank_answers)
    accuracy = round((correct_count / total_count) * 100) if total_count else 0
    is_correct = total_count > 0 and correct_count == total_count

    record.user_answers = answers
    record.score = accuracy
    record.accuracy = accuracy
    record.is_correct = is_correct
    db.commit()
    db.refresh(record)

    return {
        "is_correct": is_correct,
        "score": accuracy,
        "correct_count": correct_count,
        "total_count": total_count,
        "accuracy": accuracy,
        "original_sentence": record.original_sentence,
        "detail": detail,
    }
