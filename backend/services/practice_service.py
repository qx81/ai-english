import random

from fastapi import HTTPException
from sqlalchemy.orm import Session

from models.practice_record import PracticeRecord
from models.scene import ScenePrompt
from models.word import Word
from models.word_book import WordBook
from services.ai_grading_service import grade_sentence_by_ai
from services.prompt_security_service import validate_scene_text
from services.sentence_rag_service import generate_sentence_with_rag_context
from services.sentence_service import build_sentence, normalize_used_words, reconstruct_sentence, tokenize_sentence
from services.word_retrieval_service import retrieve_words_by_scene


def generate_practice(
    db: Session,
    *,
    word_book_id: int,
    scene_text: str | None = None,
    scene_id: int | None = None,
) -> PracticeRecord:
    normalized_scene_text = (scene_text or "").strip()
    scene = db.get(ScenePrompt, scene_id) if scene_id else None
    word_book = db.get(WordBook, word_book_id)

    if not normalized_scene_text and scene_id is None:
        raise HTTPException(status_code=400, detail="请输入练习场景")
    if not normalized_scene_text and scene is None:
        raise HTTPException(status_code=404, detail="场景不存在")
    if word_book is None:
        raise HTTPException(status_code=404, detail="词库不存在")

    effective_scene_text = validate_scene_text(normalized_scene_text or scene.name)
    sentence_result = build_sentence_with_rag(
        scene_text=effective_scene_text,
        word_book_id=word_book_id,
        word_book_name=word_book.name,
    )
    if sentence_result:
        sentence, chinese_sentence, generation_source, used_words, retrieved_words = sentence_result
    else:
        retrieved_words = retrieve_words_for_generation(db, effective_scene_text, word_book_id)
        target_words = select_target_words(retrieved_words)
        sentence, chinese_sentence, generation_source, used_words = build_sentence(
            scene_name=effective_scene_text,
            scene_prompt=effective_scene_text,
            word_book_name=word_book.name,
            target_words=target_words,
            retrieved_words=retrieved_words,
        )
    display_tokens, blank_answers = tokenize_sentence(sentence)

    record = PracticeRecord(
        scene_id=scene.id if scene else None,
        word_book_id=word_book.id,
        scene_text=effective_scene_text,
        original_sentence=sentence,
        display_tokens=display_tokens,
        blank_answers=blank_answers,
        retrieved_words=simplify_retrieved_words(retrieved_words),
        used_words=used_words,
        user_answers={},
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    record.chinese_sentence = chinese_sentence
    record.generation_source = generation_source
    return record


def build_sentence_with_rag(
    *,
    scene_text: str,
    word_book_id: int,
    word_book_name: str,
) -> tuple[str, str, str, list[str], list[dict]] | None:
    try:
        ai_result, retrieved_words = generate_sentence_with_rag_context(
            scene_text=scene_text,
            word_book_id=word_book_id,
            word_book_name=word_book_name,
            top_k=10,
        )
    except Exception as exc:
        print(f"RAG sentence generation failed, using legacy generation: {exc.__class__.__name__}")
        return None

    if not ai_result:
        return None

    return (
        ai_result["sentence"],
        ai_result.get("translation", ""),
        "langchain_rag",
        normalize_used_words(ai_result.get("used_words")),
        retrieved_words,
    )


def retrieve_words_for_generation(db: Session, scene_text: str, word_book_id: int) -> list[dict]:
    try:
        return run_async_retrieval(scene_text, word_book_id, top_k=10)
    except Exception as exc:
        print(f"Word retrieval failed, using MySQL fallback words: {exc.__class__.__name__}")
        return get_random_words(db, word_book_id, limit=5)


def run_async_retrieval(scene_text: str, word_book_id: int, top_k: int) -> list[dict]:
    import asyncio

    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(retrieve_words_by_scene(scene_text, word_book_id, top_k))

    raise RuntimeError("Synchronous generate endpoint cannot run retrieval inside an active event loop.")


def get_random_words(db: Session, word_book_id: int, limit: int = 5) -> list[dict]:
    words = db.query(Word).filter(Word.word_book_id == word_book_id).all()
    selected_words = random.sample(words, k=min(len(words), limit)) if words else []
    return [
        {
            "word_id": word.id,
            "word_book_id": word.word_book_id,
            "word": word.word,
            "meaning": word.meaning,
            "difficulty": word.difficulty,
            "example": word.example,
            "score": 0,
        }
        for word in selected_words
    ]


def select_target_words(retrieved_words: list[dict]) -> list[str]:
    words = [str(item.get("word", "")).strip() for item in retrieved_words if item.get("word")]
    random.shuffle(words)
    return words[: min(len(words), 5)]


def simplify_retrieved_words(retrieved_words: list[dict]) -> list[dict]:
    return [
        {
            "word_id": item.get("word_id"),
            "word_book_id": item.get("word_book_id"),
            "word": item.get("word"),
            "meaning": item.get("meaning"),
            "difficulty": item.get("difficulty"),
            "example": item.get("example"),
            "score": item.get("score"),
        }
        for item in retrieved_words
    ]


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
        scene_name=record.scene_text or (record.scene.name if record.scene else ""),
        word_book_name=record.word_book.name if record.word_book else "",
    )

    ai_available = bool(ai_result.get("ai_available"))
    ai_score = ai_result["ai_score"]
    score = ai_score if ai_available else exact_score
    is_correct = bool(ai_result["sentence_is_correct"]) if ai_available else exact_score >= 80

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
