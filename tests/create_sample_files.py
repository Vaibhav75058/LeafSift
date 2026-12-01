import csv

from pathlib import Path
from docx import Document
from openpyxl import Workbook
from pptx import Presentation
from pptx.util import Inches
from PIL import Image
from pillow_heif import register_heif_opener

register_heif_opener()

folder = Path("assets/sample_documents")

folder.mkdir(parents=True, exist_ok=True)


headers = [
    "Roll No",
    "Name",
    "Python",
    "DBMS",
    "Total"
]


rows = [
    ["001", "Ankit", "85", "78", "163"],
    ["002", "Vineet", "92", "88", "180"],
    ["003", "Anjali", "89", "95", "184"],
    ["004", "Rahul", "76", "82", "158"]
]


# Create Word document

document = Document()

document.add_heading("Student Marksheet", 0)

table = document.add_table(
    rows=1,
    cols=len(headers)
)

table.style = "Table Grid"

for index, header in enumerate(headers):

    table.rows[0].cells[index].text = header

for row in rows:

    cells = table.add_row().cells

    for index, value in enumerate(row):

        cells[index].text = value

document.save(folder / "table.docx")

print("DOCX created")


# Create Excel spreadsheet

workbook = Workbook()

sheet = workbook.active

sheet.title = "Student Marks"

sheet.append(headers)

for row in rows:
    sheet.append(row)

workbook.save(folder / "table.xlsx")

print("XLSX created")


# Create CSV file

with open(
    folder / "table.csv",
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.writer(file)

    writer.writerow(headers)

    writer.writerows(rows)

print("CSV created")


# Create TXT file

with open(
    folder / "table.txt",
    "w",
    encoding="utf-8"
) as file:

    file.write("Student Marksheet\n\n")

    file.write(" | ".join(headers) + "\n")

    for row in rows:

        file.write(" | ".join(row) + "\n")

print("TXT created")


# Create PowerPoint file

presentation = Presentation()

slide = presentation.slides.add_slide(
    presentation.slide_layouts[5]
)

slide.shapes.title.text = "Student Marksheet"

table = slide.shapes.add_table(
    len(rows) + 1,
    len(headers),
    Inches(1),
    Inches(2),
    Inches(8),
    Inches(3)
).table

for index, header in enumerate(headers):

    table.cell(0, index).text = header

for row_index, row in enumerate(rows, 1):

    for col_index, value in enumerate(row):

        table.cell(row_index, col_index).text = value

presentation.save(folder / "table.pptx")

print("PPTX created")


# Create HEIC and GIF images

with Image.open(folder / "table.jpg") as image:

    image = image.convert("RGB")

    image.save(
        folder / "table.heic",
        format="HEIF",
        quality=95
    )

    print("HEIC created")

    image.save(
        folder / "table.gif",
        format="GIF"
    )

    print("GIF created")


print("\nAll 7 new sample files created.")