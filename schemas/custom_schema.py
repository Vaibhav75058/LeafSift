from typing import Literal
from pydantic import BaseModel


class CustomField(BaseModel):

    field_name: str

    value: str | None

    status: Literal[
        "found",
        "not_found",
        "uncertain"
    ]

    evidence: str | None

    page_number: int | None


class CustomExtractionResult(BaseModel):

    source_file: str

    fields: list[CustomField]

    notes: list[str]