from googleapiclient.discovery import Resource

from gmail_substack_manager.config import SUBSTACK_LABEL_NAME, USER_ID


def find_label_id(service: Resource, label_name: str) -> str | None:
    response = service.users().labels().list(userId=USER_ID).execute()
    labels = response.get("labels", [])

    for label in labels:
        if label.get("name") == label_name and "id" in label:
            return label["id"]

    return None


def create_label(service: Resource, label_name: str) -> str:
    response = (
        service.users()
        .labels()
        .create(
            userId=USER_ID,
            body={
                "name": label_name,
                "labelListVisibility": "labelShow",
                "messageListVisibility": "show",
            },
        )
        .execute()
    )
    return response["id"]


def get_or_create_label(service: Resource, label_name: str) -> str:
    label_id = find_label_id(service=service, label_name=label_name)
    if label_id:
        return label_id

    return create_label(service=service, label_name=label_name)


def get_or_create_substack_label(service: Resource) -> str:
    return get_or_create_label(service=service, label_name=SUBSTACK_LABEL_NAME)
