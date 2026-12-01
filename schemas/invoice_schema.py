from pydantic import BaseModel


class LineItem(BaseModel):

    description: str

    quantity: float | None = None

    unit_price: float | None = None

    amount: float | None = None


class InvoiceData(BaseModel):

    document_type: str

    invoice_number: str | None = None

    invoice_date: str | None = None

    due_date: str | None = None

    vendor_name: str | None = None

    vendor_address: str | None = None

    vendor_gstin: str | None = None

    customer_name: str | None = None

    customer_address: str | None = None

    customer_gstin: str | None = None

    currency: str | None = None

    line_items: list[LineItem]

    subtotal: float | None = None

    tax_rate: float | None = None

    tax_amount: float | None = None

    discount: float | None = None

    other_charges: float | None = None

    rounding_adjustment: float | None = None

    grand_total: float | None = None

    payment_method: str | None = None

    payment_status: str | None = None

    source_file: str

    missing_fields: list[str]

    notes: list[str]