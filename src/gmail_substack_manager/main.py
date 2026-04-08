import logging

from googleapiclient.discovery import Resource

from gmail_substack_manager.auth import get_credentials
from gmail_substack_manager.config import (
    DRY_RUN,
    PREVIEW_LIMIT,
    SUBSTACK_LABEL_NAME,
    TRASH_WELCOME_EMAILS,
)
from gmail_substack_manager.gmail_client import (
    MessageSummary,
    batch_add_label,
    build_gmail_service,
    fetch_message_summaries,
    list_message_ids,
    trash_messages,
)
from gmail_substack_manager.labels import get_or_create_substack_label
from gmail_substack_manager.queries import (
    build_substack_label_query,
    build_welcome_cleanup_query,
)


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s %(name)s: %(message)s",
    )


def print_message_summary(summary: MessageSummary) -> None:
    print(f"message id: {summary.message_id}")
    print(f"From: {summary.from_value}")
    print(f"Subject: {summary.subject}")
    print(f"Date: {summary.date}")
    print("-" * 80)


def print_preview(title: str, message_ids: list[str], summaries: list[MessageSummary]) -> None:
    print(title)
    print(f"Total matching messages: {len(message_ids)}")
    print(f"Showing up to the first {PREVIEW_LIMIT} examples:")

    if not summaries:
        print("No matching messages found.")
        print("=" * 80)
        return

    for summary in summaries:
        print_message_summary(summary)

    print("=" * 80)


def preview_messages(service: Resource, message_ids: list[str]) -> list[MessageSummary]:
    preview_ids = message_ids[:PREVIEW_LIMIT]
    return fetch_message_summaries(service=service, message_ids=preview_ids)


def run_substack_label_flow(service: Resource) -> None:
    logger = logging.getLogger(__name__)
    label_query = build_substack_label_query()
    logger.info("Searching for unlabeled Substack messages with query: %s", label_query)

    label_id = get_or_create_substack_label(service)
    message_ids = list_message_ids(service=service, query=label_query)
    summaries = preview_messages(service=service, message_ids=message_ids)

    if DRY_RUN:
        print_preview(
            title=f"DRY RUN: messages that would receive the '{SUBSTACK_LABEL_NAME}' label",
            message_ids=message_ids,
            summaries=summaries,
        )
        return

    if not message_ids:
        print_preview(
            title=f"No messages found for label '{SUBSTACK_LABEL_NAME}'",
            message_ids=message_ids,
            summaries=summaries,
        )
        return

    batch_add_label(service=service, message_ids=message_ids, label_id=label_id)
    logger.info("Applied label '%s' to %s messages", SUBSTACK_LABEL_NAME, len(message_ids))
    print_preview(
        title=f"Applied label '{SUBSTACK_LABEL_NAME}' to matching messages",
        message_ids=message_ids,
        summaries=summaries,
    )


def run_welcome_cleanup_flow(service: Resource) -> None:
    logger = logging.getLogger(__name__)
    cleanup_query = build_welcome_cleanup_query()
    logger.info("Searching welcome-email cleanup candidates with query: %s", cleanup_query)

    message_ids = list_message_ids(service=service, query=cleanup_query)
    summaries = preview_messages(service=service, message_ids=message_ids)
    print_preview(
        title="Cleanup preview: welcome emails that would be trashed",
        message_ids=message_ids,
        summaries=summaries,
    )

    if not TRASH_WELCOME_EMAILS:
        logger.info("TRASH_WELCOME_EMAILS is False; leaving welcome emails untouched")
        return

    if DRY_RUN:
        logger.info("DRY_RUN is True; skipping welcome email trash operation")
        return

    if not message_ids:
        return

    trash_messages(service=service, message_ids=message_ids)
    logger.info("Trashed %s welcome emails", len(message_ids))


def main() -> None:
    configure_logging()
    logger = logging.getLogger(__name__)

    credentials = get_credentials()
    service = build_gmail_service(credentials)
    logger.info("DRY_RUN=%s, TRASH_WELCOME_EMAILS=%s", DRY_RUN, TRASH_WELCOME_EMAILS)

    run_substack_label_flow(service=service)
    run_welcome_cleanup_flow(service=service)


if __name__ == "__main__":
    main()
