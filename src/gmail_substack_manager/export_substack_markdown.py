import logging

from gmail_substack_manager.auth import get_credentials
from gmail_substack_manager.config import SUBSTACK_EXPORT_PATH, SUBSTACK_LABEL_NAME
from gmail_substack_manager.gmail_client import (
    ExportMessage,
    build_gmail_service,
    extract_export_message,
    list_message_ids_by_label,
)
from gmail_substack_manager.labels import find_label_id


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s %(name)s: %(message)s",
    )


def render_markdown(messages: list[ExportMessage]) -> str:
    sections = [render_message_section(message) for message in messages]
    return "\n".join(sections)


def render_message_section(message: ExportMessage) -> str:
    subject = message.subject or "(no subject)"
    snippet = message.snippet or "(no snippet)"
    body = message.body or "(no body extracted)"

    return "\n".join(
        [
            "---",
            f"# {subject}",
            "",
            f"- Message ID: {message.message_id}",
            f"- Thread ID: {message.thread_id}",
            f"- From: {message.from_value}",
            f"- Date: {message.date}",
            "",
            "## Snippet",
            snippet,
            "",
            "## Body",
            body,
            "",
            "---",
            "",
        ]
    )


def export_substack_messages() -> None:
    logger = logging.getLogger(__name__)

    credentials = get_credentials()
    service = build_gmail_service(credentials)

    label_id = find_label_id(service=service, label_name=SUBSTACK_LABEL_NAME)
    if not label_id:
        raise RuntimeError(f'Gmail label "{SUBSTACK_LABEL_NAME}" was not found.')

    logger.info('Found label "%s" with id %s', SUBSTACK_LABEL_NAME, label_id)
    message_ids = list_message_ids_by_label(service=service, label_id=label_id)
    logger.info("Found %s messages with label %s", len(message_ids), SUBSTACK_LABEL_NAME)

    messages = [extract_export_message(service=service, message_id=message_id) for message_id in message_ids]

    SUBSTACK_EXPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    SUBSTACK_EXPORT_PATH.write_text(render_markdown(messages), encoding="utf-8")
    logger.info("Wrote markdown export to %s", SUBSTACK_EXPORT_PATH)


def main() -> None:
    configure_logging()
    export_substack_messages()


if __name__ == "__main__":
    main()
