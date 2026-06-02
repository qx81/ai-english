from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models.scene import ScenePrompt
from schemas.scene_schema import SceneOut

router = APIRouter(prefix="/api/scenes", tags=["scenes"])


@router.get("", response_model=list[SceneOut])
def list_scenes(db: Session = Depends(get_db)):
    return db.query(ScenePrompt).order_by(ScenePrompt.id).all()
