from pydantic import BaseModel


class HistoryItem(BaseModel):
    id: int
    scene: str | None
    scene_id: int | None
    word_book: str | None
    word_book_id: int | None
    original_sentence: str
    user_answers: dict[str, str] | None
    score: int
    accuracy: int
    created_at: str


class HistoryListOut(BaseModel):
    total: int
    page: int
    page_size: int
    list: list[HistoryItem]
