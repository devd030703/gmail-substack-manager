import base64
import re
from dataclasses import dataclass
from html import unescape
from html.parser import HTMLParser
from typing import Any

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import Resource, build

from gmail_substack_manager.config import (
    BATCH_MODIFY_CHUNK_SIZE,
    CLEAR_IMPORTANT_BATCH_MODIFY_CHUNK_SIZE,
    SEARCH_PAGE_SIZE,
    USER_ID,
)


@dataclass(slots=True)
class MessageSummary:
    message_id: str
    from_value: str
    subject: str
    date: str
    snippet: str


@dataclass(slots=True)
class ExportMessage:
    message_id: str
    thread_id: str
    from_value: str
    subject: str
    date: str
    snippet: str
    body: str


class HTMLToTextParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.chunks: list[str] = []
        self.ignored_tag_stack: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style"}:
            self.ignored_tag_stack.append(tag)
            return

        if tag in {"p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6"}:
            self.chunks.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if self.ignored_tag_stack and self.ignored_tag_stack[-1] == tag:
            self.ignored_tag_stack.pop()
            return

        if tag in {"p", "div", "li", "tr"}:
            self.chunks.append("\n")

    def handle_data(self, data: str) -> None:
        if not self.ignored_tag_stack:
            self.chunks.append(data)


def build_gmail_service(credentials: Credentials) -> Resource:
    return build("gmail", "v1", credentials=credentials)


def list_message_ids(
    service: Resource,
    query: str,
) -> list[str]:
    message_ids: list[str] = []
    page_token: str | None = None

    while True:
        response = (
            service.users()
            .messages()
            .list(
                userId=USER_ID,
                q=query,
                maxResults=SEARCH_PAGE_SIZE,
                pageToken=page_token,
            )
            .execute()
        )
        messages = response.get("messages", [])
        message_ids.extend(message["id"] for message in messages if "id" in message)
        page_token = response.get("nextPageToken")

        if not page_token:
            return message_ids


def list_message_ids_by_label(service: Resource, label_id: str) -> list[str]:
    message_ids: list[str] = []
    page_token: str | None = None

    while True:
        response = (
            service.users()
            .messages()
            .list(
                userId=USER_ID,
                labelIds=[label_id],
                maxResults=SEARCH_PAGE_SIZE,
                pageToken=page_token,
            )
            .execute()
        )
        messages = response.get("messages", [])
        message_ids.extend(message["id"] for message in messages if "id" in message)
        page_token = response.get("nextPageToken")

        if not page_token:
            return message_ids


def fetch_message_summary(service: Resource, message_id: str) -> MessageSummary:
    response = (
        service.users()
        .messages()
        .get(
            userId=USER_ID,
            id=message_id,
            format="metadata",
            metadataHeaders=["From", "Subject", "Date"],
        )
        .execute()
    )
    headers = response.get("payload", {}).get("headers", [])
    header_map = {
        header["name"].lower(): header["value"]
        for header in headers
        if "name" in header and "value" in header
    }
    return MessageSummary(
        message_id=response["id"],
        from_value=header_map.get("from", ""),
        subject=header_map.get("subject", ""),
        date=header_map.get("date", ""),
        snippet=response.get("snippet", ""),
    )


def fetch_message_summaries(
    service: Resource,
    message_ids: list[str],
) -> list[MessageSummary]:
    return [fetch_message_summary(service=service, message_id=message_id) for message_id in message_ids]


def fetch_full_message(service: Resource, message_id: str) -> dict[str, Any]:
    return (
        service.users()
        .messages()
        .get(
            userId=USER_ID,
            id=message_id,
            format="full",
        )
        .execute()
    )


def extract_export_message(service: Resource, message_id: str) -> ExportMessage:
    response = fetch_full_message(service=service, message_id=message_id)
    payload = response.get("payload", {})
    headers = payload.get("headers", [])
    header_map = {
        header["name"].lower(): header["value"]
        for header in headers
        if "name" in header and "value" in header
    }

    return ExportMessage(
        message_id=response["id"],
        thread_id=response.get("threadId", ""),
        from_value=header_map.get("from", ""),
        subject=header_map.get("subject", ""),
        date=header_map.get("date", ""),
        snippet=response.get("snippet", ""),
        body=extract_best_effort_body(payload),
    )


def decode_body_data(data: str) -> str:
    padded = data + ("=" * (-len(data) % 4))
    decoded = base64.urlsafe_b64decode(padded.encode("utf-8"))
    return decoded.decode("utf-8", errors="replace")


def extract_best_effort_body(payload: dict[str, Any]) -> str:
    plain_parts, html_parts = collect_body_parts(payload)

    if plain_parts:
        return normalize_text("\n\n".join(plain_parts))

    if html_parts:
        readable_html = "\n\n".join(html_to_text(part) for part in html_parts)
        return normalize_text(readable_html)

    return ""


def collect_body_parts(payload: dict[str, Any]) -> tuple[list[str], list[str]]:
    plain_parts: list[str] = []
    html_parts: list[str] = []

    mime_type = payload.get("mimeType", "")
    body = payload.get("body", {})
    data = body.get("data")

    if data:
        decoded = decode_body_data(data)
        if mime_type == "text/plain":
            plain_parts.append(decoded)
        elif mime_type == "text/html":
            html_parts.append(decoded)

    for part in payload.get("parts", []):
        part_plain, part_html = collect_body_parts(part)
        plain_parts.extend(part_plain)
        html_parts.extend(part_html)

    return plain_parts, html_parts


def html_to_text(value: str) -> str:
    parser = HTMLToTextParser()
    parser.feed(value)
    parser.close()
    return normalize_text(unescape("".join(parser.chunks)))


def normalize_text(value: str) -> str:
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    value = re.sub(r"\n{3,}", "\n\n", value)
    lines = [line.strip() for line in value.split("\n")]
    return "\n".join(lines).strip()


def batch_add_label(
    service: Resource,
    message_ids: list[str],
    label_id: str,
) -> None:
    for start in range(0, len(message_ids), BATCH_MODIFY_CHUNK_SIZE):
        chunk = message_ids[start : start + BATCH_MODIFY_CHUNK_SIZE]
        (
            service.users()
            .messages()
            .batchModify(
                userId=USER_ID,
                body={
                    "ids": chunk,
                    "addLabelIds": [label_id],
                },
            )
            .execute()
        )


def batch_remove_label(
    service: Resource,
    message_ids: list[str],
    label_id: str,
) -> None:
    for start in range(0, len(message_ids), CLEAR_IMPORTANT_BATCH_MODIFY_CHUNK_SIZE):
        chunk = message_ids[start : start + CLEAR_IMPORTANT_BATCH_MODIFY_CHUNK_SIZE]
        (
            service.users()
            .messages()
            .batchModify(
                userId=USER_ID,
                body={
                    "ids": chunk,
                    "removeLabelIds": [label_id],
                },
            )
            .execute()
        )


def trash_messages(service: Resource, message_ids: list[str]) -> None:
    for message_id in message_ids:
        (
            service.users()
            .messages()
            .trash(
                userId=USER_ID,
                id=message_id,
            )
            .execute()
        )
