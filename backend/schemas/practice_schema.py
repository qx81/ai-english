from pydantic import BaseModel, Field


class PracticeGenerateIn(BaseModel):
    scene_text: str | None = None
    scene_id: int | None = None
    word_book_id: int


class TokenOut(BaseModel):
    type: str
    value: str | None = None
    blank_id: int | None = None


class PracticeGenerateOut(BaseModel):
    record_id: int
    scene: str
    scene_text: str = ""
    word_book: str
    original_sentence: str
    chinese_sentence: str = ""
    generation_source: str = "local"
    retrieved_words: list[dict] = Field(default_factory=list)
    used_words: list[str] = Field(default_factory=list)
    tokens: list[TokenOut]


class PracticeSubmitIn(BaseModel):
    record_id: int
    answers: dict[str, str] = Field(default_factory=dict)


class AnswerDetail(BaseModel):
    user_answer: str
    correct_answer: str
    is_right: bool


class PracticeSubmitOut(BaseModel):
    is_correct: bool
    sentence_is_correct: bool
    score: int
    exact_score: int
    ai_score: int
    correct_count: int
    total_count: int
    accuracy: int
    original_sentence: str
    reconstructed_sentence: str
    corrected_sentence: str | None
    ai_feedback: str | None
    detail: dict[str, AnswerDetail]
