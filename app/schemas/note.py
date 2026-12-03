
from pydantic import BaseModel, ConfigDict, Field


class NoteCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    content: str = Field(..., min_length=5)
    category: str = Field(default="General")


class NotePatch(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=100)
    content: str | None = Field(default=None, min_length=5)
    category: str | None = None


class NoteResponse(BaseModel):
    id: int
    title: str
    content: str
    category: str

    model_config = ConfigDict(from_attributes=True)


class NoteCreateResponse(BaseModel):
    message: str
    note: NoteResponse

class NoteListResponse(BaseModel):
    message: str = "Notes retrieved successfully"
    items: list[NoteResponse]
    total: int
    skip: int
    limit: int