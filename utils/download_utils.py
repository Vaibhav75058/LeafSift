from io import BytesIO
from pathlib import Path

from utils.export_utils import (
    EXPORT_DIRECTORY
)


MIME_TYPES = {

    "csv": "text/csv",

    "xlsx": (
        "application/vnd.openxmlformats-"
        "officedocument.spreadsheetml.sheet"
    ),

    "json": "application/json",

    "txt": "text/plain"

}


MAX_DOWNLOAD_SIZE = 50 * 1024 * 1024


def get_mime_type(export_format):

    export_format = export_format.lower()

    export_format = export_format.lstrip(".")

    if export_format not in MIME_TYPES:

        raise ValueError(
            "Unsupported download format."
        )

    return MIME_TYPES[export_format]


def validate_download_path(file_path):

    path = Path(file_path).resolve()

    export_root = EXPORT_DIRECTORY.resolve()

    if not path.is_relative_to(export_root):

        raise ValueError(
            "File is outside the exports directory."
        )

    if not path.is_file():

        raise FileNotFoundError(
            f"Export file not found: {path}"
        )

    extension = path.suffix.lower().lstrip(".")

    get_mime_type(extension)

    size = path.stat().st_size

    if size == 0:

        raise ValueError(
            "Export file is empty."
        )

    if size > MAX_DOWNLOAD_SIZE:

        raise ValueError(
            "Download exceeds 50 MB limit."
        )

    return path


def create_download_buffer(file_path):

    path = validate_download_path(
        file_path
    )

    with path.open("rb") as file:

        content = file.read(
            MAX_DOWNLOAD_SIZE + 1
        )

    if len(content) > MAX_DOWNLOAD_SIZE:

        raise ValueError(
            "Download exceeds 50 MB limit."
        )

    if not content:

        raise ValueError(
            "Export file is empty."
        )

    buffer = BytesIO(content)

    buffer.seek(0)

    return buffer


def prepare_download(export_result):

    if export_result.get("status") != "success":

        raise ValueError(
            "Export was not successful."
        )

    path = validate_download_path(
        export_result["file_path"]
    )

    extension = path.suffix.lower().lstrip(".")

    if export_result["format"] != extension:

        raise ValueError(
            "Export format mismatch."
        )

    buffer = create_download_buffer(path)

    content = buffer.getvalue()

    return {

        "filename": path.name,

        "mime_type": get_mime_type(extension),

        "format": extension,

        "data": content,

        "size_bytes": len(content),

        "size_kb": round(
            len(content) / 1024,
            2
        )

    }