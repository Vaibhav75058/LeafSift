from decimal import Decimal

TOLERANCE = Decimal("0.01")


def to_decimal(value):
    return Decimal(str(value))


def validate_invoice(data):

    checks = []
    warnings = []

    def compare(name, expected, actual):

        expected = to_decimal(expected)
        actual = to_decimal(actual)

        difference = abs(expected - actual)

        passed = difference <= TOLERANCE

        checks.append({
            "check": name,
            "expected": float(expected),
            "actual": float(actual),
            "difference": float(difference),
            "status": "passed" if passed else "failed"
        })

        if not passed:
            warnings.append(f"{name} mismatch.")

    items = data.get("line_items", [])

    # Check individual line items

    for index, item in enumerate(items, 1):

        quantity = item.get("quantity")
        unit_price = item.get("unit_price")
        amount = item.get("amount")

        if None in (quantity, unit_price, amount):

            warnings.append(
                f"Line item {index}: insufficient data."
            )
            continue

        expected = (
            to_decimal(quantity) *
            to_decimal(unit_price)
        )

        compare(
            f"Line item {index}",
            expected,
            amount
        )

    # Check subtotal

    subtotal = data.get("subtotal")

    if (
        items
        and subtotal is not None
        and all(
            item.get("amount") is not None
            for item in items
        )
    ):

        expected_subtotal = sum(
            to_decimal(item["amount"])
            for item in items
        )

        compare(
            "Subtotal",
            expected_subtotal,
            subtotal
        )

    else:

        warnings.append(
            "Subtotal could not be verified."
        )

    # Check grand total

    tax = data.get("tax_amount")
    discount = data.get("discount")
    charges = data.get("other_charges")
    rounding = data.get("rounding_adjustment")
    grand_total = data.get("grand_total")

    components = [
        subtotal,
        tax,
        discount,
        charges,
        rounding,
        grand_total
    ]

    if all(value is not None for value in components):

        expected_total = (
            to_decimal(subtotal)
            + to_decimal(tax)
            - to_decimal(discount)
            + to_decimal(charges)
            + to_decimal(rounding)
        )

        compare(
            "Grand Total",
            expected_total,
            grand_total
        )

    else:

        warnings.append(
            "Grand total could not be fully verified."
        )

    failed_checks = sum(
        check["status"] == "failed"
        for check in checks
    )

    if failed_checks:
        status = "discrepancy_detected"

    elif warnings or not checks:
        status = "partially_verified"

    else:
        status = "verified"

    return {
        "status": status,
        "total_checks": len(checks),
        "passed_checks": len(checks) - failed_checks,
        "failed_checks": failed_checks,
        "checks": checks,
        "warnings": warnings
    }