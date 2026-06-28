from pydantic import BaseModel


class Game(BaseModel):
    id: str
    title: str
    description: str
    entry: str = "main.py"
    thumbnail: str | None = None
