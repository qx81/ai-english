from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models.word_book import WordBook
from schemas.word_book_schema import WordBookOut

router = APIRouter(prefix="/api/word-books", tags=["word-books"])


@router.get("", response_model=list[WordBookOut])
def list_word_books(db: Session = Depends(get_db)):
    return db.query(WordBook).order_by(WordBook.id).all()
