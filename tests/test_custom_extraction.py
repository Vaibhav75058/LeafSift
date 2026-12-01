import json

from pathlib import Path
from core.custom_extractor import extract_custom_fields


default_file = (
    "assets/sample_documents/offer_letter.txt"
)


print("\n===== LEAFSIFT CUSTOM EXTRACTION =====")


file = input(
    "\nEnter file path (Enter for sample): "
).strip()

if not file:
    file = default_file

if not Path(file).is_file():
    raise FileNotFoundError(file)


while True:

    print("\nEnter fields separated by commas.")

    print("Example: Employee Name, Annual Salary")

    print("Enter 0 to exit.")

    user_input = input("\nFields: ").strip()

    if user_input == "0":

        print("Exiting Custom Extraction.")

        break

    if not user_input:

        print("Please enter at least one field.")

        continue

    fields = [
        field.strip()
        for field in user_input.split(",")
    ]

    try:

        result = extract_custom_fields(
            file,
            fields
        )

        print("\n===== EXTRACTED FIELDS =====")

        for field in result["data"]["fields"]:

            print("\nField:", field["field_name"])

            print("Value:", field["value"])

            print("Status:", field["status"])

            print("Evidence:", field["evidence"])

            print("Page:", field["page_number"])


        print("\n===== STRUCTURED JSON =====")

        print(
            json.dumps(
                result["data"],
                indent=4,
                ensure_ascii=False
            )
        )


        print("\n===== EXTRACTION ANALYTICS =====")

        print("Total Fields:", result["total_fields"])

        print("Found:", result["found_fields"])

        print("Not Found:", result["not_found_fields"])

        print("Uncertain:", result["uncertain_fields"])

        print("Model:", result["model"])

        print(
            "Response Time:",
            result["response_time"],
            "seconds"
        )

        print("Input Tokens:", result["input_tokens"])

        print("Output Tokens:", result["output_tokens"])

        print("Total Tokens:", result["total_tokens"])

        print("\nExtraction Request: PASSED")

    except Exception as e:

        print("\nExtraction Request: FAILED")

        print("Error:", str(e))