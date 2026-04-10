import unittest

from gmail_substack_manager.queries import (
    build_clear_important_query,
    build_linkedin_label_query,
    build_substack_label_query,
    build_welcome_cleanup_query,
)


class QueryBuilderTests(unittest.TestCase):
    def test_build_substack_label_query(self) -> None:
        self.assertEqual(build_substack_label_query(), "from:substack.com -label:Substack")

    def test_build_linkedin_label_query(self) -> None:
        self.assertEqual(
            build_linkedin_label_query(),
            "(from:linkedin.com OR from:linkedinmail.com OR from:e.linkedin.com OR "
            "from:mail.linkedin.com) -label:LinkedIn",
        )

    def test_build_clear_important_query(self) -> None:
        self.assertEqual(build_clear_important_query(), "is:important")

    def test_build_welcome_cleanup_query(self) -> None:
        self.assertEqual(build_welcome_cleanup_query(), "label:Substack subject:Welcome")
