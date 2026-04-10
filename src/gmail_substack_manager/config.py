from pathlib import Path

SCOPES: list[str] = ["https://www.googleapis.com/auth/gmail.modify"]
USER_ID = "me"
SUBSTACK_LABEL_NAME = "Substack"
LINKEDIN_LABEL_NAME = "LinkedIn"
DRY_RUN = False
TRASH_WELCOME_EMAILS = True
PREVIEW_LIMIT = 10
SEARCH_PAGE_SIZE = 100
BATCH_MODIFY_CHUNK_SIZE = 500
CLEAR_IMPORTANT_DRY_RUN = False
CLEAR_IMPORTANT_PREVIEW_LIMIT = 20
CLEAR_IMPORTANT_BATCH_MODIFY_CHUNK_SIZE = 1000
IMPORTANT_LABEL_ID = "IMPORTANT"

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PACKAGE_DIR = Path(__file__).resolve().parent
EXPORTS_DIR = PROJECT_ROOT / "exports"
SUBSTACK_EXPORT_PATH = EXPORTS_DIR / "substack_all.md"


def resolve_input_path(filename: str) -> Path:
    project_path = PROJECT_ROOT / filename
    if project_path.exists():
        return project_path

    package_path = PACKAGE_DIR / filename
    if package_path.exists():
        return package_path

    return project_path


CREDENTIALS_PATH = resolve_input_path("credentials.json")
TOKEN_PATH = resolve_input_path("token.json")
