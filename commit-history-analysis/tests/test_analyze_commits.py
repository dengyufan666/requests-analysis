import unittest
from datetime import datetime, timezone

from analyze_commits import (
    CommitHistoryAnalyzer,
    FIELD_SEPARATOR,
    RECORD_SEPARATOR,
)


class CommitClassificationTests(unittest.TestCase):
    def test_known_keywords_map_to_documented_types(self) -> None:
        examples = {
            "Fix timeout handling": "Bug Fix",
            "Add new authentication helper": "Feature",
            "Update README instructions": "Documentation",
            "Refactor adapter setup": "Refactoring",
            "Bump dependabot dependency": "Dependency",
            "Improve pytest coverage": "Test",
            "Update release metadata": "Other",
        }

        for subject, expected_type in examples.items():
            with self.subTest(subject=subject):
                self.assertEqual(
                    CommitHistoryAnalyzer.classify_subject(subject),
                    expected_type,
                )

    def test_category_precedence_is_deterministic(self) -> None:
        self.assertEqual(
            CommitHistoryAnalyzer.classify_subject("Fix test for new feature"),
            "Bug Fix",
        )

    def test_parse_preserves_malformed_git_offset_and_uses_epoch(self) -> None:
        commit_hash = "a" * 40
        parent_hash = "b" * 40
        author_timestamp = "1313584730"
        committer_timestamp = "1313584731"
        fields = [
            commit_hash,
            parent_hash,
            "Example Author",
            "author@example.com",
            "2011-09-08T02:38:50+518:00",
            "2011-09-08T02:38:51+518:00",
            author_timestamp,
            committer_timestamp,
            "Fix a parsing case",
        ]
        record = FIELD_SEPARATOR.join(fields) + RECORD_SEPARATOR

        [commit] = CommitHistoryAnalyzer.parse_records(record, 40)

        self.assertEqual(commit["author_date_raw"], fields[4])
        self.assertEqual(commit["committer_date_raw"], fields[5])
        self.assertEqual(
            commit["author_date"],
            datetime.fromtimestamp(
                int(author_timestamp), tz=timezone.utc
            ).isoformat(timespec="seconds"),
        )
        self.assertEqual(commit["is_merge_commit"], "false")


if __name__ == "__main__":
    unittest.main()
