from pathlib import Path
from streamlit.testing.v1 import AppTest


ROOT_DIR = Path(__file__).resolve().parent.parent

APP_PATH = ROOT_DIR / "app.py"


print("\n===== LEAFSIFT WEB APP TESTS =====")

print(f"Application Path: {APP_PATH}")


assert APP_PATH.is_file(), "app.py not found."


app = AppTest.from_file(
    str(APP_PATH),
    default_timeout=30
).run()


assert not app.exception

print("Application Startup: PASSED")


assert app.session_state["page"] == "Dashboard"

print("Default Dashboard: PASSED")


assert app.session_state["documents"] == []

print("Document State: PASSED")


assert app.session_state["chat_engine"] is None

print("Chat State: PASSED")


assert app.session_state["downloads"] == []

print("Download State: PASSED")


pages = [
    "Dashboard",
    "Document Manager",
    "Document Chat",
    "AI Summarizer",
    "Data Extraction",
    "Invoice Analyzer",
    "Table Extraction",
    "Compare Documents",
    "Analytics",
    "Export Center"
]


for page in pages:

    app.button(
        key=f"nav_{page}"
    ).click().run()

    assert not app.exception, (
        f"{page} failed to load."
    )

    assert app.session_state["page"] == page

    print(f"{page} Navigation: PASSED")


app.button(
    key="nav_Dashboard"
).click().run()


app.button(
    key="feature_Document Chat"
).click().run()


assert not app.exception

assert app.session_state["page"] == "Document Chat"

print("Dashboard Feature Navigation: PASSED")


second_app = AppTest.from_file(
    str(APP_PATH),
    default_timeout=30
).run()


assert not second_app.exception


assert (
    app.session_state["workspace_id"]
    != second_app.session_state["workspace_id"]
)

print("Independent Sessions: PASSED")


print("\n===== FINAL REPORT =====")

print("Total Tests: 17")
print("Passed: 17")
print("Failed: 0")
print("Overall Status: PASSED")