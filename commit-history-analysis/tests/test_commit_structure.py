import unittest

from analyze_commit_structure import analyze_commit_structure


def make_commit(
    commit_hash: str, is_merge_commit: str, committer_date: str
) -> dict[str, str]:
    return {
        "commit_hash": commit_hash,
        "is_merge_commit": is_merge_commit,
        "committer_date": committer_date,
    }


class CommitStructureTests(unittest.TestCase):
    def test_counts_types_percentages_years_and_total(self) -> None:
        commits = [
            make_commit("a" * 40, "false", "2021-12-01T00:00:00+00:00"),
            make_commit("b" * 40, "true", "2021-12-02T00:00:00+00:00"),
            make_commit("c" * 40, "false", "2022-01-03T00:00:00+00:00"),
            make_commit("d" * 40, "false", "2022-02-04T00:00:00+00:00"),
        ]

        structure_rows, yearly_rows, total = analyze_commit_structure(commits)

        self.assertEqual(
            structure_rows,
            [
                {
                    "commit_type": "Regular Commit",
                    "commit_count": 3,
                    "percentage": "75.00%",
                },
                {
                    "commit_type": "Merge Commit",
                    "commit_count": 1,
                    "percentage": "25.00%",
                },
            ],
        )
        self.assertEqual(
            yearly_rows,
            [
                {
                    "year": 2021,
                    "regular_commit_count": 1,
                    "merge_commit_count": 1,
                },
                {
                    "year": 2022,
                    "regular_commit_count": 2,
                    "merge_commit_count": 0,
                },
            ],
        )
        self.assertEqual(total, 4)
        self.assertEqual(
            sum(row["commit_count"] for row in structure_rows), total
        )
        self.assertEqual(
            sum(
                row["regular_commit_count"] + row["merge_commit_count"]
                for row in yearly_rows
            ),
            total,
        )

    def test_missing_or_unrecognized_merge_flag_fails(self) -> None:
        for flag in ("", "yes", "1"):
            with self.subTest(flag=flag):
                with self.assertRaisesRegex(ValueError, "is_merge_commit"):
                    analyze_commit_structure(
                        [make_commit("e" * 40, flag, "2022-01-01T00:00:00+00:00")]
                    )


if __name__ == "__main__":
    unittest.main()
