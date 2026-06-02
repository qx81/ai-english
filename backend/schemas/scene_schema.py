from pydantic import BaseModel


class SceneOut(BaseModel):
    id: int
    name: str
