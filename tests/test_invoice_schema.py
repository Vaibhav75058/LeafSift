from pydantic import ValidationError

from schemas.invoice_schema import InvoiceData

sample = {
    "document_type": "invoice",
    "invoice_number": "INV-101",
    "vendor_name": "ABC Technologies",
    "currency": "INR",
    "line_items": [
        {
            "description": "Laptop",
            "quantity": 1,
            "unit_price": 50000,
            "amount": 50000
        },
        {
            "description": "Keyboard",
            "quantity": 2,
            "unit_price": 1000,
            "amount": 2000
        }
    ],
    "subtotal": 52000,
    "tax_amount": 9360,
    "discount": 0,
    "other_charges": 0,
    "rounding_adjustment": 0,
    "grand_total": 61360,
    "source_file": "invoice.pdf",
    "missing_fields": [],
    "notes": []
}

invoice = InvoiceData(**sample)

print("\n===== INVOICE SCHEMA TEST =====")

print(invoice.model_dump_json(indent=4))

assert len(invoice.line_items) == 2

print("\nNested Line Items Test: PASSED")

assert invoice.vendor_gstin is None

print("Missing Fields Test: PASSED")

invalid_data = sample.copy()

invalid_data["grand_total"] = "invalid amount"

try:

    InvoiceData(**invalid_data)

except ValidationError:

    print("Invalid Amount Test: PASSED")

else:

    raise AssertionError(
        "Invalid amount was accepted."
    )

print("\nOverall Invoice Schema Status: PASSED")