from fastapi import APIRouter, HTTPException, Query

from services.embedding_service import EmbeddingConfigError, EmbeddingRequestError
from services.word_retrieval_service import retrieve_words_by_scene

router = APIRouter(prefix="/api/retrieval", tags=["retrieval"])


@router.get("/words")
async def retrieve_words(
    scene_text: str = Query(..., min_length=1),
    word_book_id: int = Query(..., ge=1),
    top_k: int = Query(10, ge=1, le=50),
):
    try:
        results = await retrieve_words_by_scene(scene_text, word_book_id, top_k)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except EmbeddingConfigError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except EmbeddingRequestError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "scene_text": scene_text,
        "word_book_id": word_book_id,
        "list": results,
    }
