from pathlib import Path

import pandas as pd

from schemas.invoice_schema import InvoiceData

from utils.financial_validator import validate_invoice

from core.export_engine import (
    export_csv,
    export_json,
    export_multi_sheet_excel
)


def get_invoice_data(result):

    invoice = InvoiceData.model_validate(
        result["data"]
    )

    return invoice.model_dump()


def invoice_details_dataframe(data):

    fields = {

        "Document Type": "document_type",
        "Invoice Number": "invoice_number",
        "Invoice Date": "invoice_date",
        "Due Date": "due_date",
        "Vendor Name": "vendor_name",
        "Vendor Address": "vendor_address",
        "Vendor GSTIN": "vendor_gstin",
        "Customer Name": "customer_name",
        "Customer Address": "customer_address",
        "Customer GSTIN": "customer_gstin",
        "Currency": "currency",
        "Payment Method": "payment_method",
        "Payment Status": "payment_status",
        "Source File": "source_file"

    }

    return pd.DataFrame([

        {
            "Field": label,
            "Value": data.get(key)
        }

        for label, key in fields.items()

    ])


def invoice_items_dataframe(data):

    rows = []

    for index, item in enumerate(
        data["line_items"],
        start=1
    ):

        rows.append({

            "Item Number": index,

            "Description": item["description"],

            "Quantity": item["quantity"],

            "Unit Price": item["unit_price"],

            "Amount": item["amount"]

        })

    return pd.DataFrame(
        rows,
        columns=[
            "Item Number",
            "Description",
            "Quantity",
            "Unit Price",
            "Amount"
        ]
    )


def invoice_financial_dataframe(data):

    fields = {

        "Subtotal": "subtotal",

        "Tax Rate (%)": "tax_rate",

        "Tax Amount": "tax_amount",

        "Discount": "discount",

        "Other Charges": "other_charges",

        "Rounding Adjustment": "rounding_adjustment",

        "Grand Total": "grand_total"

    }

    return pd.DataFrame([

        {
            "Financial Field": label,
            "Value": data.get(key)
        }

        for label, key in fields.items()

    ])


def invoice_validation_dataframe(validation):

    checks = validation.get("checks", [])

    if not checks:

        return pd.DataFrame(
            columns=[
                "Check",
                "Expected",
                "Actual",
                "Difference",
                "Status"
            ]
        )

    return pd.DataFrame(checks)


def invoice_analytics_dataframe(
    result,
    data,
    validation
):

    return pd.DataFrame({

        "Metric": [

            "Source File",

            "Model",

            "Response Time",

            "Input Tokens",

            "Output Tokens",

            "Total Tokens",

            "Line Items",

            "Validation Status",

            "Total Checks",

            "Passed Checks",

            "Failed Checks"

        ],

        "Value": [

            data["source_file"],

            result.get("model"),

            result.get("response_time"),

            result.get("input_tokens"),

            result.get("output_tokens"),

            result.get("total_tokens"),

            len(data["line_items"]),

            validation["status"],

            validation["total_checks"],

            validation["passed_checks"],

            validation["failed_checks"]

        ]

    })


def invoice_notes_dataframe(
    data,
    validation
):

    rows = []

    for field in data["missing_fields"]:

        rows.append({

            "Category": "Missing Field",

            "Description": field

        })

    for note in data["notes"]:

        rows.append({

            "Category": "Extraction Note",

            "Description": note

        })

    for warning in validation.get(
        "warnings", []
    ):

        rows.append({

            "Category": "Validation Warning",

            "Description": warning

        })

    return pd.DataFrame(
        rows,
        columns=[
            "Category",
            "Description"
        ]
    )


def export_invoice(
    result,
    export_format="xlsx"
):

    export_format = export_format.lower()

    if export_format not in {
        "csv",
        "xlsx",
        "json"
    }:

        raise ValueError(
            "Unsupported export format."
        )

    data = get_invoice_data(result)

    validation = validate_invoice(data)

    source = Path(
        data["source_file"]
    ).stem

    filename = f"{source}_invoice_report"

    if export_format == "json":

        return export_json(

            {
                "data": data,
                "validation": validation,
                "analytics": {
                    "model": result.get("model"),
                    "response_time": result.get(
                        "response_time"
                    ),
                    "input_tokens": result.get(
                        "input_tokens"
                    ),
                    "output_tokens": result.get(
                        "output_tokens"
                    ),
                    "total_tokens": result.get(
                        "total_tokens"
                    )
                }
            },

            filename

        )

    if export_format == "csv":

        details = invoice_details_dataframe(
            data
        )

        financial = invoice_financial_dataframe(
            data
        )

        financial = financial.rename(
            columns={
                "Financial Field": "Field"
            }
        )

        combined = pd.concat(

            [details, financial],

            ignore_index=True

        )

        return export_csv(
            combined,
            filename
        )

    sheets = {

        "Invoice Details":
            invoice_details_dataframe(data),

        "Line Items":
            invoice_items_dataframe(data),

        "Financial Summary":
            invoice_financial_dataframe(data),

        "Validation":
            invoice_validation_dataframe(
                validation
            ),

        "Analytics":
            invoice_analytics_dataframe(
                result,
                data,
                validation
            ),

        "Notes":
            invoice_notes_dataframe(
                data,
                validation
            )

    }

    return export_multi_sheet_excel(
        sheets,
        filename
    )


def export_invoice_items(result):

    data = get_invoice_data(result)

    dataframe = invoice_items_dataframe(
        data
    )

    source = Path(
        data["source_file"]
    ).stem

    return export_csv(
        dataframe,
        f"{source}_line_items"
    )