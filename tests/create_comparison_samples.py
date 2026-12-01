from pathlib import Path


folder = Path("assets/sample_documents")

folder.mkdir(
    parents=True,
    exist_ok=True
)


offer_a = """
EMPLOYMENT OFFER LETTER

Company: Alpha Technologies
Employee: Amit Sharma
Designation: Software Developer
Annual Salary: INR 600000
Work Mode: Office
Location: Noida
Notice Period: 60 days
Probation: 6 months
Health Insurance: Provided
Joining Bonus: INR 20000
"""


offer_b = """
EMPLOYMENT OFFER LETTER

Company: Beta Solutions
Employee: Amit Sharma
Designation: Software Developer
Annual Salary: INR 800000
Work Mode: Hybrid
Location: Gurugram
Notice Period: 30 days
Probation: 3 months
Health Insurance: Provided
"""


contract_a = """
PROJECT AGREEMENT

Contract ID: CNT-101
Version: 1
Client: Alpha Technologies
Project: Website Development
Payment Amount: INR 50000
Delivery Period: 30 days
"""


contract_b = """
PROJECT AGREEMENT

Contract ID: CNT-101
Version: 1
Client: Alpha Technologies
Project: Website Development
Payment Amount: INR 75000
Delivery Period: 30 days
"""


samples = {

    "comparison_offer_a.txt": offer_a,

    "comparison_offer_b.txt": offer_b,

    "comparison_contract_a.txt": contract_a,

    "comparison_contract_b.txt": contract_b

}


for filename, content in samples.items():

    path = folder / filename

    path.write_text(
        content.strip(),
        encoding="utf-8"
    )

    print(f"{filename}: CREATED")


print("\nAll comparison samples created.")