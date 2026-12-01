import json

from pathlib import Path

from openpyxl import load_workbook

from core.invoice_extractor import (
    extract_invoice
)

from core.invoice_exporter import (
    export_invoice,
    export_invoice_items
)


print("\n===== AI INVOICE EXPORT INTEGRATION =====")


files = [

    "assets/sample_documents/invoice.pdf",

    "assets/sample_documents/receipt.jpg"

]


passed = 0

failed = 0


for file in files:

    print("\nProcessing:", file)

    try:

        if not Path(file).is_file():

            raise FileNotFoundError(file)

        result = extract_invoice(file)

        data = result["data"]

        print("\nInvoice Extraction: PASSED")

        print(
            "Document Type:",
            data["document_type"]
        )

        print(
            "Vendor:",
            data["vendor_name"]
        )

        print(
            "Grand Total:",
            data["grand_total"]
        )

        print(
            "Line Items:",
            len(data["line_items"])
        )

        print(
            "Financial Validation:",
            result["validation"]["status"]
        )


        for export_format in [

            "csv",

            "xlsx",

            "json"

        ]:

            exported = export_invoice(

                result,

                export_format

            )

            path = Path(
                exported["file_path"]
            )

            assert path.is_file()

            assert path.stat().st_size > 0

            if export_format == "xlsx":

                workbook = load_workbook(path)

                try:

                    assert len(
                        workbook.sheetnames
                    ) == 6

                    assert "Line Items" in (
                        workbook.sheetnames
                    )

                    assert "Validation" in (
                        workbook.sheetnames
                    )

                    worksheet = workbook[
                        "Line Items"
                    ]

                    assert worksheet.max_row == (
                        len(data["line_items"]) + 1
                    )

                    for index, item in enumerate(
                        data["line_items"],
                        start=2
                    ):

                        assert worksheet.cell(
                            index, 5
                        ).value == item["amount"]

                finally:

                    workbook.close()

            if export_format == "json":

                loaded = json.loads(

                    path.read_text(
                        encoding="utf-8"
                    )

                )

                assert loaded["data"] == data

                assert loaded["validation"]["status"] == (
                    result["validation"]["status"]
                )


            print(
                f"{export_format.upper()} Export: PASSED"
            )

            print(
                "Filename:",
                exported["filename"]
            )


        items = export_invoice_items(
            result
        )

        assert Path(
            items["file_path"]
        ).is_file()

        print("Line Items CSV: PASSED")

        print(
            "Response Time:",
            result["response_time"],
            "seconds"
        )

        print(
            "Total Tokens:",
            result["total_tokens"]
        )

        print("Document Integration: PASSED")

        passed += 1

    except Exception as e:

        print("Document Integration: FAILED")

        print("Error:", repr(e))

        failed += 1


print("\n===== FINAL INTEGRATION REPORT =====")

print("Total Documents:", len(files))

print("Passed:", passed)

print("Failed:", failed)

print(

    "Overall Status:",

    "PASSED" if failed == 0 else "FAILED"

)

if failed:

    raise SystemExit(1)