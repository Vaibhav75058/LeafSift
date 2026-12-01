from typing import Literal
from pydantic import BaseModel


class SourceReference(BaseModel):

    document_id: str
    evidence: str
    page_number: int | None


class ConversationResponse(BaseModel):

    answer: str

    status: Literal[
        "answered",
        "not_found",
        "uncertain"
    ]

    sources: list[SourceReference]

    notes: list[str]