from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models.scene import ScenePrompt
from models.word_book import WordBook
from schemas.practice_schema import PracticeGenerateIn, PracticeGenerateOut, PracticeSubmitIn, PracticeSubmitOut
from services.practice_service import generate_practice, submit_practice

router = APIRouter(prefix="/api/practice", tags=["practice"])


@router.post("/generate", response_model=PracticeGenerateOut)
def generate_sentence(payload: PracticeGenerateIn, db: Session = Depends(get_db)):
    record = generate_practice(
        db,
        scene_text=payload.scene_text,
        scene_id=payload.scene_id,
        word_book_id=payload.word_book_id,
    )
    scene = db.get(ScenePrompt, record.scene_id)
    word_book = db.get(WordBook, record.word_book_id)

    return {
        "record_id": record.id,
        "scene": scene.name if scene else "",
        "scene_text": record.scene_text or (scene.name if scene else ""),
        "word_book": word_book.name if word_book else "",
        "original_sentence": record.original_sentence,
        "chinese_sentence": getattr(record, "chinese_sentence", ""),
        "generation_source": getattr(record, "generation_source", "local"),
        "retrieved_words": record.retrieved_words or [],
        "used_words": record.used_words or [],
        "tokens": record.display_tokens or [],
    }


@router.post("/submit", response_model=PracticeSubmitOut)
async def submit_sentence(payload: PracticeSubmitIn, db: Session = Depends(get_db)):
    return await submit_practice(db, payload.record_id, payload.answers)
