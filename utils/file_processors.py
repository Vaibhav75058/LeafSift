import csv
import io

from docx import Document
from pptx import Presentation
from openpyxl import load_workbook
from PIL import Image
from pillow_heif import register_heif_opener

register_heif_opener()

MAX_TEXT_LENGTH = 200000
MAX_IMAGE_PIXELS = 25000000


def check_text(text):

    if not text.strip():
        raise ValueError("No readable text found.")

    if len(text) > MAX_TEXT_LENGTH:
        raise ValueError("Document text is too large.")

    return text


def process_docx(file_path):

    document = Document(file_path)

    content = []

    for paragraph in document.paragraphs:

        if paragraph.text.strip():
            content.append(paragraph.text)

    for index, table in enumerate(document.tables, 1):

        content.append(f"\nTable {index}:")

        for row in table.rows:

            values = [
                cell.text for cell in row.cells
            ]

            content.append(" | ".join(values))

    return check_text("\n".join(content))


def process_xlsx(file_path):

    workbook = load_workbook(
        file_path,
        read_only=True,
        data_only=True
    )

    content = []

    try:

        for sheet in workbook.worksheets:

            content.append(f"\nSheet: {sheet.title}")

            for row in sheet.iter_rows(values_only=True):

                values = [
                    "" if value is None else str(value)
                    for value in row
                ]

                content.append(" | ".join(values))

    finally:

        workbook.close()

    return check_text("\n".join(content))


def process_csv(file_path):

    content = []

    with open(
        file_path,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.reader(file)

        for row in reader:

            content.append(" | ".join(row))

    return check_text("\n".join(content))


def process_txt(file_path):

    with open(
        file_path,
        "r",
        encoding="utf-8-sig"
    ) as file:

        return check_text(file.read())


def process_pptx(file_path):

    presentation = Presentation(file_path)

    content = []

    for index, slide in enumerate(
        presentation.slides, 1
    ):

        content.append(f"\nSlide {index}:")

        for shape in slide.shapes:

            if shape.has_text_frame:

                content.append(shape.text)

            if shape.has_table:

                for row in shape.table.rows:

                    values = [
                        cell.text for cell in row.cells
                    ]

                    content.append(" | ".join(values))

    return check_text("\n".join(content))


def process_image(file_path):

    with Image.open(file_path) as image:

        if image.width * image.height > MAX_IMAGE_PIXELS:
            raise ValueError("Image resolution is too large.")

        image.seek(0)

        converted = image.convert("RGBA")

        buffer = io.BytesIO()

        converted.save(buffer, format="PNG")

        return buffer.getvalue()