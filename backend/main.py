from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import get_settings
from routers import history, practice, retrieval, scene, word_book

app = FastAPI(title="AI Sentence Learner API")
settings = get_settings()

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(scene.router)
app.include_router(word_book.router)
app.include_router(practice.router)
app.include_router(history.router)
app.include_router(retrieval.router)


@app.get("/health")
def health_check():
    return {"status": "ok"}
