import json

from core.invoice_extractor import extract_invoice


files = [
    "assets/sample_documents/invoice.pdf",
    "assets/sample_documents/receipt.jpg"
]

passed = 0
failed = 0

for file in files:

    print("\n==============================")
    print("Processing:", file)
    print("==============================")

    try:

        result = extract_invoice(file)

        data = result["data"]
        validation = result["validation"]

        print("\n===== EXTRACTED JSON =====")

        print(
            json.dumps(
                data,
                indent=4,
                ensure_ascii=False
            )
        )

        print("\n===== INVOICE DETAILS =====")

        print("Document Type:", data["document_type"])
        print("Vendor:", data["vendor_name"])
        print("Customer:", data["customer_name"])
        print("Invoice Number:", data["invoice_number"])
        print("Invoice Date:", data["invoice_date"])
        print("Currency:", data["currency"])
        print("GSTIN:", data["vendor_gstin"])

        print("\n===== LINE ITEMS =====")

        for index, item in enumerate(
            data["line_items"], 1
        ):

            print(f"\nItem {index}")

            print("Description:", item["description"])
            print("Quantity:", item["quantity"])
            print("Unit Price:", item["unit_price"])
            print("Amount:", item["amount"])

        print("\n===== FINANCIAL SUMMARY =====")

        print("Subtotal:", data["subtotal"])
        print("Tax:", data["tax_amount"])
        print("Discount:", data["discount"])
        print("Other Charges:", data["other_charges"])
        print("Grand Total:", data["grand_total"])

        print("\n===== FINANCIAL VALIDATION =====")

        print("Status:", validation["status"])
        print("Total Checks:", validation["total_checks"])
        print("Passed:", validation["passed_checks"])
        print("Failed:", validation["failed_checks"])

        for check in validation["checks"]:

            print(
                check["check"],
                ":",
                check["status"]
            )

        for warning in validation["warnings"]:

            print("Warning:", warning)

        print("\n===== ANALYTICS =====")

        print("Model:", result["model"])
        print("Response Time:",
              result["response_time"], "seconds")
        print("Input Tokens:", result["input_tokens"])
        print("Output Tokens:", result["output_tokens"])
        print("Total Tokens:", result["total_tokens"])

        print("\nExtraction Test: PASSED")

        passed += 1

    except Exception as e:

        print("\nExtraction Test: FAILED")
        print("Error:", e)

        failed += 1


print("\n===== FINAL EXTRACTION REPORT =====")

print("Documents:", len(files))
print("Passed:", passed)
print("Failed:", failed)

if failed == 0:

    print("Overall Status: PASSED")

else:

    print("Overall Status: FAILED")
    raise SystemExit(1)