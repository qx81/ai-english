from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class PracticeRecord(Base):
    __tablename__ = "practice_records"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    scene_id: Mapped[int | None] = mapped_column(ForeignKey("scene_prompts.id"), nullable=True)
    word_book_id: Mapped[int | None] = mapped_column(ForeignKey("word_books.id"), nullable=True)
    scene_text: Mapped[str | None] = mapped_column(String(255), nullable=True)
    original_sentence: Mapped[str] = mapped_column(Text, nullable=False)
    display_tokens: Mapped[list | None] = mapped_column(JSON, nullable=True)
    blank_answers: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    user_answers: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    retrieved_words: Mapped[list | None] = mapped_column(JSON, nullable=True)
    used_words: Mapped[list | None] = mapped_column(JSON, nullable=True)
    reconstructed_sentence: Mapped[str | None] = mapped_column(Text, nullable=True)
    exact_score: Mapped[int] = mapped_column(default=0)
    ai_score: Mapped[int] = mapped_column(default=0)
    ai_feedback: Mapped[str | None] = mapped_column(Text, nullable=True)
    corrected_sentence: Mapped[str | None] = mapped_column(Text, nullable=True)
    sentence_is_correct: Mapped[bool] = mapped_column(Boolean, default=False)
    score: Mapped[int] = mapped_column(default=0)
    accuracy: Mapped[int] = mapped_column(default=0)
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    scene = relationship("ScenePrompt", back_populates="practice_records")
    word_book = relationship("WordBook", back_populates="practice_records")
