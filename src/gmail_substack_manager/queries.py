from gmail_substack_manager.config import LINKEDIN_LABEL_NAME, SUBSTACK_LABEL_NAME


def build_substack_label_query() -> str:
    return f"from:substack.com -label:{SUBSTACK_LABEL_NAME}"


def build_linkedin_label_query() -> str:
    linkedin_sender_query = (
        "(from:linkedin.com OR from:linkedinmail.com OR from:e.linkedin.com OR from:mail.linkedin.com)"
    )
    return f"{linkedin_sender_query} -label:{LINKEDIN_LABEL_NAME}"


def build_clear_important_query() -> str:
    return "is:important"


def build_welcome_cleanup_query() -> str:
    return f"label:{SUBSTACK_LABEL_NAME} subject:Welcome"
