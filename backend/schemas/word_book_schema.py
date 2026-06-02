from pydantic import BaseModel


class WordBookOut(BaseModel):
    id: int
    name: str
    level: str | None = None
