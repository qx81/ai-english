import random

from fastapi import HTTPException
from sqlalchemy.orm import Session

from models.practice_record import PracticeRecord
from models.scene import ScenePrompt
from models.word import Word
from models.word_book import WordBook
from services.ai_grading_service import grade_sentence_by_ai
from services.sentence_service import build_sentence, reconstruct_sentence, tokenize_sentence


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


async def submit_practice(db: Session, record_id: int, answers: dict[str, str]) -> dict:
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
    exact_score = round((correct_count / total_count) * 100) if total_count else 0
    reconstructed_sentence = reconstruct_sentence(record.display_tokens or [], answers)
    ai_result = await grade_sentence_by_ai(
        original_sentence=record.original_sentence,
        reconstructed_sentence=reconstructed_sentence,
        scene_name=record.scene.name if record.scene else "",
        word_book_name=record.word_book.name if record.word_book else "",
    )

    ai_available = bool(ai_result.get("ai_available"))
    ai_score = ai_result["ai_score"]
    score = ai_score if ai_available else exact_score
    is_correct = (
        bool(ai_result["sentence_is_correct"])
        if ai_available
        else exact_score >= 80
    )

    record.user_answers = answers
    record.reconstructed_sentence = reconstructed_sentence
    record.exact_score = exact_score
    record.ai_score = ai_score
    record.ai_feedback = ai_result["ai_feedback"]
    record.corrected_sentence = ai_result["corrected_sentence"]
    record.sentence_is_correct = bool(ai_result["sentence_is_correct"])
    record.score = score
    record.accuracy = exact_score
    record.is_correct = is_correct
    db.commit()
    db.refresh(record)

    return {
        "is_correct": is_correct,
        "sentence_is_correct": record.sentence_is_correct,
        "score": score,
        "exact_score": exact_score,
        "ai_score": ai_score,
        "correct_count": correct_count,
        "total_count": total_count,
        "accuracy": exact_score,
        "original_sentence": record.original_sentence,
        "reconstructed_sentence": reconstructed_sentence,
        "corrected_sentence": record.corrected_sentence,
        "ai_feedback": record.ai_feedback,
        "detail": detail,
    }
