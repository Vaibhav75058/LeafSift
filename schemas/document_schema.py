from pydantic import BaseModel, Field


class DocumentInfo(BaseModel):

    document_type: str

    title: str | None

    language: str | None

    author: str | None

    date: str | None

    summary: str

    key_points: list[str]

    keywords: list[str]

    source_files: list[str]

    missing_fields: list[str] = Field(
        default_factory=list
    )