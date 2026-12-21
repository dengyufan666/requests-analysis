import unittest

from classify_commits_v2 import (
    build_comparison,
    classify_commits,
    classify_regular_subject,
)


def make_commit(
    commit_hash: str,
    subject: str,
    is_merge_commit: str = "false",
    original_commit_type: str = "Other",
) -> dict[str, str]:
    return {
        "commit_hash": commit_hash,
        "author_name": "Example Author",
        "committer_date": "2024-01-02T03:04:05+00:00",
        "is_merge_commit": is_merge_commit,
        "commit_type": original_commit_type,
        "subject": subject,
    }


class CommitClassificationV2Tests(unittest.TestCase):
    def test_new_categories_have_explicit_title_evidence(self) -> None:
        examples = {
            "v2.28.2": "Release",
            "Bump github/codeql-action from 3.26.0 to 3.27.0": "Dependency",
            "Update publish workflow to use artifact-id": "CI/CD",
            "Only pass Unicode fieldnames to urllib3": "Compatibility",
            "Update index.rst": "Documentation",
            "Defer trustme import until inside the fixture": "Test",
            "Adding space after colon": "Maintenance",
            "Adding header name to exception": "Feature",
            "Update supported copies of PyPy": "Compatibility",
            "v2.34.0.dev1": "Release",
            "Setup HISTORY for next release": "Release",
            "Bump version numbers to 2.0.0": "Release",
            "Install certifi with requests": "Dependency",
            "Inline pre-commit linting": "CI/CD",
            "Migrate build system to PEP 517": "CI/CD",
            "Remove unused module": "Maintenance",
        }

        for subject, expected in examples.items():
            with self.subTest(subject=subject):
                actual, matches = classify_regular_subject(subject)
                self.assertEqual(actual, expected)
                self.assertIn(expected, matches)

    def test_conflicts_keep_all_matches_and_use_documented_priority(self) -> None:
        subject = "Add tests for hasattr/getattr usage on LookupDict"
        category, matches = classify_regular_subject(subject)

        self.assertEqual(category, "Test")
        self.assertEqual(matches, ["Test", "Feature"])

        docs_subject = "docs: Fix missing hook output in docs example"
        docs_category, docs_matches = classify_regular_subject(docs_subject)
        self.assertEqual(docs_category, "Documentation")
        self.assertEqual(docs_matches, ["Documentation", "Bug Fix"])

    def test_merge_commit_is_not_content_classified(self) -> None:
        rows, stats = classify_commits(
            [
                make_commit(
                    "a" * 40,
                    "Fix bug and add feature",
                    is_merge_commit="true",
                    original_commit_type="Bug Fix",
                )
            ]
        )

        self.assertEqual(rows[0]["new_commit_type"], "Merge Commit")
        self.assertEqual(rows[0]["matched_categories"], "")
        self.assertEqual(stats["merge_count"], 1)
        self.assertEqual(stats["regular_count"], 0)

    def test_ambiguous_subject_remains_other_and_all_rows_are_counted(self) -> None:
        rows, stats = classify_commits(
            [
                make_commit("b" * 40, "more proper prefetch"),
                make_commit("c" * 40, "Bump urllib3 from 1.0 to 1.1"),
                make_commit(
                    "d" * 40,
                    "Merge pull request #1",
                    is_merge_commit="true",
                ),
            ]
        )

        self.assertEqual([row["new_commit_type"] for row in rows], [
            "Other",
            "Dependency",
            "Merge Commit",
        ])
        self.assertEqual(stats["total"], 3)
        self.assertEqual(stats["regular_count"], 2)
        self.assertEqual(stats["merge_count"], 1)
        self.assertEqual(sum(stats["v2_counts"].values()), 2)
        comparison = build_comparison(stats)
        structure_rows = [
            row for row in comparison if row["scope"] == "Commit structure"
        ]
        content_rows = [
            row
            for row in comparison
            if row["scope"] == "Regular commits (content only)"
        ]
        self.assertTrue(all(row["denominator"] == 3 for row in structure_rows))
        self.assertEqual(sum(row["commit_count"] for row in structure_rows), 3)
        self.assertTrue(all(row["denominator"] == 2 for row in content_rows))
        self.assertEqual(sum(row["commit_count"] for row in content_rows), 2)

    def test_generic_history_word_does_not_imply_documentation(self) -> None:
        category, matches = classify_regular_subject(
            "Prevent Response self-reference in redirect history"
        )

        self.assertEqual(category, "Other")
        self.assertEqual(matches, [])

    def test_invalid_merge_flag_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "is_merge_commit"):
            classify_commits(
                [make_commit("e" * 40, "ordinary", is_merge_commit="unknown")]
            )

    def test_duplicate_hash_is_rejected_instead_of_double_counted(self) -> None:
        commit = make_commit("f" * 40, "ordinary")
        with self.assertRaisesRegex(ValueError, "duplicate commit_hash"):
            classify_commits([commit, commit])


if __name__ == "__main__":
    unittest.main()
