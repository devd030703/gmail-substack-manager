import logging

from gmail_substack_manager.auth import get_credentials
from gmail_substack_manager.config import (
    CLEAR_IMPORTANT_DRY_RUN,
    CLEAR_IMPORTANT_PREVIEW_LIMIT,
    IMPORTANT_LABEL_ID,
)
from gmail_substack_manager.gmail_client import (
    MessageSummary,
    batch_remove_label,
    build_gmail_service,
    fetch_message_summaries,
    list_message_ids,
)
from gmail_substack_manager.queries import build_clear_important_query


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


def main() -> None:
    configure_logging()
    logger = logging.getLogger(__name__)

    credentials = get_credentials()
    service = build_gmail_service(credentials)

    query = build_clear_important_query()
    logger.info("Searching for important messages with query: %s", query)

    message_ids = list_message_ids(service=service, query=query)
    print(f"Total matching messages: {len(message_ids)}")

    if CLEAR_IMPORTANT_DRY_RUN:
        preview_ids = message_ids[:CLEAR_IMPORTANT_PREVIEW_LIMIT]
        summaries = fetch_message_summaries(service=service, message_ids=preview_ids)
        print(
            f"DRY RUN: showing the first {CLEAR_IMPORTANT_PREVIEW_LIMIT} important messages "
            "that would have the IMPORTANT label removed"
        )
        if not summaries:
            print("No matching messages found.")
            return

        for summary in summaries:
            print_message_summary(summary)
        return

    if not message_ids:
        logger.info("No important messages found; nothing to change")
        return

    batch_remove_label(
        service=service,
        message_ids=message_ids,
        label_id=IMPORTANT_LABEL_ID,
    )
    logger.info("Removed the IMPORTANT label from %s messages", len(message_ids))


if __name__ == "__main__":
    main()
