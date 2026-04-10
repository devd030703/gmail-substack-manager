import logging

from gmail_substack_manager.auth import get_credentials
from gmail_substack_manager.config import DRY_RUN, LINKEDIN_LABEL_NAME
from gmail_substack_manager.gmail_client import batch_add_label, build_gmail_service, list_message_ids
from gmail_substack_manager.labels import get_or_create_label
from gmail_substack_manager.preview import print_preview, preview_messages
from gmail_substack_manager.queries import build_linkedin_label_query


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s %(name)s: %(message)s",
    )


def main() -> None:
    configure_logging()
    logger = logging.getLogger(__name__)

    credentials = get_credentials()
    service = build_gmail_service(credentials)

    label_query = build_linkedin_label_query()
    logger.info("Searching LinkedIn-related messages with query: %s", label_query)

    label_id = get_or_create_label(service=service, label_name=LINKEDIN_LABEL_NAME)
    message_ids = list_message_ids(service=service, query=label_query)
    summaries = preview_messages(service=service, message_ids=message_ids)

    if DRY_RUN:
        print_preview(
            title=f"DRY RUN: messages that would receive the '{LINKEDIN_LABEL_NAME}' label",
            message_ids=message_ids,
            summaries=summaries,
        )
        return

    if not message_ids:
        print_preview(
            title=f"No messages found for label '{LINKEDIN_LABEL_NAME}'",
            message_ids=message_ids,
            summaries=summaries,
        )
        return

    batch_add_label(service=service, message_ids=message_ids, label_id=label_id)
    logger.info("Applied label '%s' to %s messages", LINKEDIN_LABEL_NAME, len(message_ids))
    print_preview(
        title=f"Applied label '{LINKEDIN_LABEL_NAME}' to matching messages",
        message_ids=message_ids,
        summaries=summaries,
    )


if __name__ == "__main__":
    main()
