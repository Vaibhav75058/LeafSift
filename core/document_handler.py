from pathlib import Path
from google.genai import types
from PIL import Image
from zipfile import ZipFile

from utils.file_processors import (
    process_docx,
    process_xlsx,
    process_csv,
    process_txt,
    process_pptx,
    process_image,
    MAX_IMAGE_PIXELS
)


SUPPORTED_TYPES = {
    ".pdf": "application/pdf",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    ".csv": "text/csv",
    ".txt": "text/plain",
    ".heic": "image/heic",
    ".gif": "image/gif"
}


NATIVE_TYPES = {
    ".pdf",
    ".jpg",
    ".jpeg",
    ".png",
    ".webp"
}


TEXT_PROCESSORS = {
    ".docx": process_docx,
    ".xlsx": process_xlsx,
    ".csv": process_csv,
    ".txt": process_txt,
    ".pptx": process_pptx
}


CONVERTIBLE_IMAGES = {
    ".heic",
    ".gif"
}


MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_UNCOMPRESSED_SIZE = 50 * 1024 * 1024


def get_mime_type(file_path):

    extension = Path(file_path).suffix.lower()

    if extension not in SUPPORTED_TYPES:

        raise ValueError(
            f"Unsupported file type: {extension}"
        )

    return SUPPORTED_TYPES[extension]


def validate_file(file_path):

    path = Path(file_path)

    if not path.is_file():

        raise FileNotFoundError(
            f"File not found: {path}"
        )

    get_mime_type(path)

    size = path.stat().st_size

    if size == 0:
        raise ValueError("File is empty.")

    if size > MAX_FILE_SIZE:
        raise ValueError("File exceeds 10 MB limit.")

    extension = path.suffix.lower()

    if extension == ".pdf":

        with path.open("rb") as file:

            if b"%PDF-" not in file.read(1024):
                raise ValueError("Invalid PDF file.")

    elif extension in {
        ".docx", ".xlsx", ".pptx"
    }:

        with ZipFile(path) as archive:

            total_size = sum(
                item.file_size
                for item in archive.infolist()
            )

            if total_size > MAX_UNCOMPRESSED_SIZE:

                raise ValueError(
                    "Office document is too large."
                )

            required_files = {
                ".docx": "word/document.xml",
                ".xlsx": "xl/workbook.xml",
                ".pptx": "ppt/presentation.xml"
            }

            if required_files[extension] not in archive.namelist():

                raise ValueError(
                    "Invalid Office document format."
                )

    elif extension in {
        ".jpg", ".jpeg", ".png",
        ".webp", ".gif", ".heic"
    }:

        expected_formats = {
            ".jpg": "JPEG",
            ".jpeg": "JPEG",
            ".png": "PNG",
            ".webp": "WEBP",
            ".gif": "GIF",
            ".heic": "HEIF"
        }

        with Image.open(path) as image:

            if image.format != expected_formats[extension]:
                raise ValueError("Image format mismatch.")

            if image.width * image.height > MAX_IMAGE_PIXELS:
                raise ValueError("Image resolution is too large.")

            image.verify()

    return path


def load_document(file_path):

    path = validate_file(file_path)

    extension = path.suffix.lower()

    mime_type = get_mime_type(path)

    if extension in NATIVE_TYPES:

        return types.Part.from_bytes(
            data=path.read_bytes(),
            mime_type=mime_type
        )

    if extension in TEXT_PROCESSORS:

        processor = TEXT_PROCESSORS[extension]

        text = processor(path)

        return types.Part.from_text(
            text=text
        )

    if extension in CONVERTIBLE_IMAGES:

        image_data = process_image(path)

        if len(image_data) > MAX_FILE_SIZE:
            raise ValueError("Converted image is too large.")

        return types.Part.from_bytes(
            data=image_data,
            mime_type="image/png"
        )

    raise ValueError("Unable to process file.")


def load_multiple_documents(file_paths):

    if not file_paths:
        raise ValueError("No documents provided.")

    return [
        load_document(file_path)
        for file_path in file_paths
    ]