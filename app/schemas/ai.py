
from pydantic import BaseModel


class SummaryResponse(BaseModel):
    success: bool
    note_id: int
    summary: str
