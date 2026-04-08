from gmail_substack_manager.config import SUBSTACK_LABEL_NAME


def build_substack_label_query() -> str:
    return f"from:substack.com -label:{SUBSTACK_LABEL_NAME}"


def build_welcome_cleanup_query() -> str:
    return f"label:{SUBSTACK_LABEL_NAME} subject:Welcome"
