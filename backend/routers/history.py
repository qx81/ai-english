from datetime import datetime, time

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy import String, cast, or_
from sqlalchemy.orm import Session

from database import get_db
from models.practice_record import PracticeRecord
from schemas.history_schema import HistoryListOut

router = APIRouter(prefix="/api/history", tags=["history"])


@router.get("", response_model=HistoryListOut)
def list_history(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    keyword: str | None = None,
    scene_id: int | None = None,
    word_book_id: int | None = None,
    min_score: int | None = Query(None, ge=0, le=100),
    start_date: str | None = None,
    end_date: str | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(PracticeRecord)

    if keyword:
        like_keyword = f"%{keyword}%"
        query = query.filter(
            or_(
                PracticeRecord.original_sentence.like(like_keyword),
                PracticeRecord.scene_text.like(like_keyword),
                cast(PracticeRecord.user_answers, String).like(like_keyword),
            )
        )
    if scene_id:
        query = query.filter(PracticeRecord.scene_id == scene_id)
    if word_book_id:
        query = query.filter(PracticeRecord.word_book_id == word_book_id)
    if min_score is not None:
        query = query.filter(PracticeRecord.score >= min_score)
    if start_date:
        query = query.filter(PracticeRecord.created_at >= datetime.combine(parse_date(start_date), time.min))
    if end_date:
        query = query.filter(PracticeRecord.created_at <= datetime.combine(parse_date(end_date), time.max))

    total = query.count()
    records = (
        query.order_by(PracticeRecord.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "list": [
            {
                "id": record.id,
                "scene": record.scene.name if record.scene else None,
                "scene_text": record.scene_text,
                "scene_id": record.scene_id,
                "word_book": record.word_book.name if record.word_book else None,
                "word_book_id": record.word_book_id,
                "original_sentence": record.original_sentence,
                "retrieved_words": record.retrieved_words or [],
                "used_words": record.used_words or [],
                "reconstructed_sentence": record.reconstructed_sentence,
                "user_answers": record.user_answers or {},
                "score": record.score,
                "accuracy": record.accuracy,
                "exact_score": record.exact_score,
                "ai_score": record.ai_score,
                "ai_feedback": record.ai_feedback,
                "corrected_sentence": record.corrected_sentence,
                "sentence_is_correct": record.sentence_is_correct,
                "created_at": record.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            }
            for record in records
        ],
    }

@router.delete("/{record_id}")
def delete_history(
    record_id: int,
    db: Session = Depends(get_db),
):
    record = db.get(PracticeRecord, record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Practice record not found")
    db.delete(record)
    db.commit()
    return {"message": "deleted"}




def parse_date(value: str):
    return datetime.strptime(value, "%Y-%m-%d").date()
