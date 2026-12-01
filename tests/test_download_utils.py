from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from openpyxl import load_workbook

from core.export_engine import (
    export_csv,
    export_excel,
    export_json
)

from utils.download_utils import (
    get_mime_type,
    validate_download_path,
    create_download_buffer,
    prepare_download
)

from utils.export_utils import (
    create_export_path
)


print("\n===== DOWNLOAD UTILITY TESTS =====")


dataframe = pd.DataFrame({

    "Roll No": ["001", "002"],

    "Name": ["Ankit", "Vineet"]

})


csv_result = export_csv(
    dataframe,
    "download_test"
)

excel_result = export_excel(
    dataframe,
    "download_test"
)

json_result = export_json(
    {"name": "LeafSift"},
    "download_test"
)


assert get_mime_type("csv") == "text/csv"

print("CSV MIME Type: PASSED")


assert get_mime_type("xlsx").endswith(
    "spreadsheetml.sheet"
)

print("Excel MIME Type: PASSED")


assert get_mime_type("json") == "application/json"

assert get_mime_type("txt") == "text/plain"

print("JSON and TXT MIME Types: PASSED")


path = validate_download_path(
    csv_result["file_path"]
)

assert path.is_file()

print("Valid Download Path: PASSED")


buffer = create_download_buffer(
    csv_result["file_path"]
)

assert isinstance(buffer, BytesIO)

assert buffer.tell() == 0

print("BytesIO Buffer: PASSED")


download = prepare_download(
    csv_result
)

assert isinstance(
    download["data"],
    bytes
)

print("Download Bytes Generation: PASSED")


assert download["data"] == Path(
    csv_result["file_path"]
).read_bytes()

print("Download Data Accuracy: PASSED")


download = prepare_download(
    excel_result
)

workbook = load_workbook(
    BytesIO(download["data"])
)

assert workbook.active["A2"].value == "001"

workbook.close()

print("Excel Memory Download: PASSED")


download = prepare_download(
    json_result
)

assert download["mime_type"] == "application/json"

assert download["size_bytes"] > 0

print("JSON Download: PASSED")


try:

    get_mime_type("exe")

except ValueError:

    print("Invalid MIME Type Rejection: PASSED")

else:

    raise AssertionError(
        "Invalid MIME type accepted."
    )


with TemporaryDirectory() as directory:

    outside = Path(directory) / "outside.csv"

    outside.write_text("Private Data")

    try:

        validate_download_path(outside)

    except ValueError:

        print("Outside Directory Rejection: PASSED")

    else:

        raise AssertionError(
            "Outside file accepted."
        )


missing = create_export_path(
    "missing_file",
    "csv"
)

try:

    validate_download_path(missing)

except FileNotFoundError:

    print("Missing File Rejection: PASSED")

else:

    raise AssertionError(
        "Missing file accepted."
    )


empty = create_export_path(
    "empty_file",
    "csv"
)

empty.touch()

try:

    try:

        validate_download_path(empty)

    except ValueError:

        print("Empty File Rejection: PASSED")

    else:

        raise AssertionError(
            "Empty file accepted."
        )

finally:

    empty.unlink(missing_ok=True)


try:

    prepare_download(
        {"status": "failed"}
    )

except ValueError:

    print("Failed Export Rejection: PASSED")

else:

    raise AssertionError(
        "Failed export accepted."
    )


print("\n===== FINAL REPORT =====")

print("Total Tests: 14")

print("Passed: 14")

print("Failed: 0")

print("Overall Status: PASSED")