from copy import deepcopy

from utils.financial_validator import validate_invoice


sample = {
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
    "grand_total": 61360
}


print("\n===== FINANCIAL VALIDATION TESTS =====")


result = validate_invoice(sample)

assert result["status"] == "verified"

print("Correct Invoice Test: PASSED")


wrong_total = deepcopy(sample)

wrong_total["grand_total"] = 65000

result = validate_invoice(wrong_total)

assert result["status"] == "discrepancy_detected"

print("Incorrect Grand Total Test: PASSED")


wrong_item = deepcopy(sample)

wrong_item["line_items"][0]["amount"] = 45000

result = validate_invoice(wrong_item)

assert result["failed_checks"] > 0

print("Incorrect Line Item Test: PASSED")


wrong_subtotal = deepcopy(sample)

wrong_subtotal["subtotal"] = 55000

result = validate_invoice(wrong_subtotal)

assert result["status"] == "discrepancy_detected"

print("Incorrect Subtotal Test: PASSED")


missing_data = deepcopy(sample)

missing_data["tax_amount"] = None

result = validate_invoice(missing_data)

assert result["status"] == "partially_verified"

print("Missing Information Test: PASSED")


rounding_test = deepcopy(sample)

rounding_test["grand_total"] = 61360.01

result = validate_invoice(rounding_test)

assert result["status"] == "verified"

print("Rounding Tolerance Test: PASSED")


print("\n===== FINAL TEST REPORT =====")

print("Total Tests: 6")
print("Passed: 6")
print("Failed: 0")
print("Overall Status: PASSED")