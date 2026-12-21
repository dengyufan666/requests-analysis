import unittest

from analyze_contributors import summarize_contributors


class ContributorStatisticsTests(unittest.TestCase):
    def test_groups_by_email_and_sorts_by_commit_count(self) -> None:
        commits = [
            {
                "commit_hash": "a" * 40,
                "author_name": "Alice",
                "author_email": "alice@example.com",
                "is_merge_commit": "false",
            },
            {
                "commit_hash": "b" * 40,
                "author_name": "Alice",
                "author_email": "alice@example.com",
                "is_merge_commit": "true",
            },
            {
                "commit_hash": "c" * 40,
                "author_name": "Bob",
                "author_email": "bob@example.com",
                "is_merge_commit": "false",
            },
        ]

        contributors, stats = summarize_contributors(commits)

        self.assertEqual(
            [(row["author_email"], row["commit_count"]) for row in contributors],
            [("alice@example.com", 2), ("bob@example.com", 1)],
        )
        self.assertEqual(stats["commit_count"], 3)

    def test_same_email_with_multiple_names_stays_one_identity(self) -> None:
        commits = [
            {
                "commit_hash": "d" * 40,
                "author_name": "Casey",
                "author_email": "Casey@Example.com",
                "is_merge_commit": "false",
            },
            {
                "commit_hash": "e" * 40,
                "author_name": "C. Casey",
                "author_email": "casey@example.com",
                "is_merge_commit": "false",
            },
            {
                "commit_hash": "f" * 40,
                "author_name": "Casey",
                "author_email": "casey@example.com",
                "is_merge_commit": "false",
            },
        ]

        contributors, _ = summarize_contributors(commits)

        self.assertEqual(len(contributors), 1)
        self.assertEqual(contributors[0]["commit_count"], 3)
        self.assertEqual(contributors[0]["author_name"], "Casey")
        self.assertEqual(contributors[0]["author_name_variants"], "C. Casey | Casey")

    def test_missing_and_malformed_emails_are_reported_not_dropped(self) -> None:
        commits = [
            {
                "commit_hash": "1" * 40,
                "author_name": "Known",
                "author_email": "known@example.com",
                "is_merge_commit": "false",
            },
            {
                "commit_hash": "2" * 40,
                "author_name": "No Email",
                "author_email": "",
                "is_merge_commit": "false",
            },
            {
                "commit_hash": "3" * 40,
                "author_name": "Malformed",
                "author_email": "private@com",
                "is_merge_commit": "true",
            },
        ]

        contributors, stats = summarize_contributors(commits)

        self.assertEqual(sum(row["commit_count"] for row in contributors), 3)
        self.assertEqual(stats["missing_email_records"], 1)
        self.assertEqual(stats["malformed_email_records"], 1)
        self.assertEqual(stats["email_issue_records"], 2)
        self.assertEqual(
            {row["email_status"] for row in contributors},
            {"valid", "missing", "malformed"},
        )


if __name__ == "__main__":
    unittest.main()
