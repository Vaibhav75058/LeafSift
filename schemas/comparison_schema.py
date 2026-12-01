from typing import Literal
from pydantic import BaseModel


class DocumentValue(BaseModel):

    document_id: str
    value: str | None
    evidence: str | None
    page_number: int | None

    status: Literal[
        "found",
        "not_found",
        "uncertain"
    ]


class ComparisonRow(BaseModel):

    criterion: str

    values: list[DocumentValue]

    classification: Literal[
        "similar",
        "different",
        "conflicting",
        "missing_information",
        "uncertain"
    ]

    explanation: str


class ComparisonResult(BaseModel):

    document_type: str

    overview: str

    comparisons: list[ComparisonRow]

    similarities: list[str]

    differences: list[str]

    conflicts: list[str]

    missing_information: list[str]

    conclusion: str

    notes: list[str]