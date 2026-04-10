from googleapiclient.discovery import Resource

from gmail_substack_manager.config import PREVIEW_LIMIT
from gmail_substack_manager.gmail_client import MessageSummary, fetch_message_summaries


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
