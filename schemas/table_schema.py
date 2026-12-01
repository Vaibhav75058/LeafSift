from pydantic import BaseModel


class ExtractedTable(BaseModel):

    table_name: str

    page_number: int | None = None

    columns: list[str]

    rows: list[list[str | None]]

    notes: list[str]


class TableExtractionResult(BaseModel):

    source_file: str

    tables: list[ExtractedTable]

    notes: list[str]