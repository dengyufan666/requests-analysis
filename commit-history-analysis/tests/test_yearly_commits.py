import unittest

from analyze_yearly_commits import summarize_yearly_commits


class YearlyCommitStatisticsTests(unittest.TestCase):
    def test_groups_commits_by_committer_year_in_ascending_order(self) -> None:
        commits = [
            {
                "commit_hash": "a" * 40,
                "committer_date": "2022-01-03T00:00:00+00:00",
                "is_merge_commit": "false",
            },
            {
                "commit_hash": "b" * 40,
                "committer_date": "2020-12-31T23:59:59+00:00",
                "is_merge_commit": "true",
            },
            {
                "commit_hash": "c" * 40,
                "committer_date": "2022-05-10T12:30:00+00:00",
                "is_merge_commit": "false",
            },
        ]

        self.assertEqual(
            summarize_yearly_commits(commits),
            [
                {"year": 2020, "commit_count": 1},
                {"year": 2022, "commit_count": 2},
            ],
        )

    def test_unparseable_committer_date_is_reported(self) -> None:
        commits = [
            {
                "commit_hash": "d" * 40,
                "committer_date": "not-a-date",
            }
        ]

        with self.assertRaisesRegex(ValueError, "cannot parse committer_date"):
            summarize_yearly_commits(commits)


if __name__ == "__main__":
    unittest.main()
