from pathlib import Path
from tempfile import TemporaryDirectory

from core.document_handler import load_document


def expect_rejection(name, path):

    try:

        load_document(path)

    except Exception as e:

        print(f"{name}: PASSED")
        print("Reason:", str(e))

    else:

        raise AssertionError(
            f"{name}: Invalid file accepted."
        )


print("\n===== FILE VALIDATION TESTS =====")


with TemporaryDirectory() as directory:

    folder = Path(directory)

    # Test 1: Unsupported file

    unsupported = folder / "sample.exe"

    unsupported.write_bytes(b"Invalid executable")

    expect_rejection(
        "Unsupported File Test",
        unsupported
    )


    # Test 2: Empty file

    empty = folder / "empty.txt"

    empty.touch()

    expect_rejection(
        "Empty File Test",
        empty
    )


    # Test 3: Fake image

    fake_image = folder / "fake.jpg"

    fake_image.write_text("This is not an image")

    expect_rejection(
        "Fake Image Test",
        fake_image
    )


    # Test 4: Fake PDF

    fake_pdf = folder / "fake.pdf"

    fake_pdf.write_text("This is not a PDF")

    expect_rejection(
        "Fake PDF Test",
        fake_pdf
    )


    # Test 5: Fake Word document

    fake_docx = folder / "fake.docx"

    fake_docx.write_text("This is not a Word file")

    expect_rejection(
        "Fake Word File Test",
        fake_docx
    )


    # Test 6: File size limit

    large_file = folder / "large.txt"

    large_file.write_bytes(
        b"A" * (11 * 1024 * 1024)
    )

    expect_rejection(
        "File Size Limit Test",
        large_file
    )


    # Test 7: Missing file

    expect_rejection(
        "Missing File Test",
        folder / "missing.pdf"
    )


print("\n===== FINAL TEST REPORT =====")

print("Total Tests: 7")
print("Passed: 7")
print("Failed: 0")
print("Overall Status: PASSED")