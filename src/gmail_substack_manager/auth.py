import logging

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

from gmail_substack_manager.config import CREDENTIALS_PATH, SCOPES, TOKEN_PATH

LOGGER = logging.getLogger(__name__)


def get_credentials() -> Credentials:
    credentials: Credentials | None = None

    if TOKEN_PATH.exists():
        LOGGER.info("Loading credentials from %s", TOKEN_PATH)
        credentials = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)

    if credentials and credentials.valid:
        return credentials

    if credentials and credentials.expired and credentials.refresh_token:
        LOGGER.info("Refreshing expired OAuth token")
        credentials.refresh(Request())
    else:
        LOGGER.info("Starting local OAuth flow")
        flow = InstalledAppFlow.from_client_secrets_file(
            str(CREDENTIALS_PATH),
            SCOPES,
        )
        credentials = flow.run_local_server(port=0)

    TOKEN_PATH.write_text(credentials.to_json(), encoding="utf-8")
    LOGGER.info("Saved OAuth token to %s", TOKEN_PATH)
    return credentials
