from pydantic import BaseModel


class HistoryItem(BaseModel):
    id: int
    scene: str | None
    scene_text: str | None = None
    scene_id: int | None
    word_book: str | None
    word_book_id: int | None
    original_sentence: str
    retrieved_words: list[dict] | None = None
    used_words: list[str] | None = None
    reconstructed_sentence: str | None = None
    user_answers: dict[str, str] | None
    score: int
    accuracy: int
    exact_score: int = 0
    ai_score: int = 0
    ai_feedback: str | None = None
    corrected_sentence: str | None = None
    sentence_is_correct: bool = False
    created_at: str


class HistoryListOut(BaseModel):
    total: int
    page: int
    page_size: int
    list: list[HistoryItem]
