import unittest

from analyze_monthly_commits import summarize_monthly_commits


class MonthlyCommitStatisticsTests(unittest.TestCase):
    def test_groups_across_months_and_years_and_counts_same_month(self) -> None:
        commits = [
            {
                "commit_hash": "a" * 40,
                "committer_date": "2022-01-03T00:00:00+00:00",
                "is_merge_commit": "false",
            },
            {
                "commit_hash": "b" * 40,
                "committer_date": "2021-12-31T23:59:59+00:00",
                "is_merge_commit": "true",
            },
            {
                "commit_hash": "c" * 40,
                "committer_date": "2022-01-15T12:30:00+00:00",
                "is_merge_commit": "false",
            },
            {
                "commit_hash": "d" * 40,
                "committer_date": "2022-02-01T10:00:00+00:00",
                "is_merge_commit": "false",
            },
            {
                "commit_hash": "e" * 40,
                "committer_date": "2023-01-01T00:00:00+00:00",
                "is_merge_commit": "false",
            },
        ]

        self.assertEqual(
            summarize_monthly_commits(commits),
            [
                {"year_month": "2021-12", "commit_count": 1},
                {"year_month": "2022-01", "commit_count": 2},
                {"year_month": "2022-02", "commit_count": 1},
                {"year_month": "2023-01", "commit_count": 1},
            ],
        )

    def test_unparseable_committer_date_is_reported(self) -> None:
        commits = [
            {
                "commit_hash": "f" * 40,
                "committer_date": "not-a-date",
            }
        ]

        with self.assertRaisesRegex(ValueError, "cannot parse committer_date"):
            summarize_monthly_commits(commits)


if __name__ == "__main__":
    unittest.main()
