import argparse
import csv
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path


FIELD_SEPARATOR = "\x1f"
RECORD_SEPARATOR = "\x1e"
CSV_FIELDS = [
    "commit_hash",
    "parent_hashes",
    "author_name",
    "author_email",
    "author_date",
    "author_date_raw",
    "author_timestamp",
    "committer_date",
    "committer_date_raw",
    "committer_timestamp",
    "subject",
    "is_merge_commit",
    "commit_type",
]

TYPE_RULES = [
    (
        "Bug Fix",
        re.compile(
            r"\b(?:bug|fix|fixes|fixed|fixing|regression|resolve|resolves|resolved|close|closes|closed)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "Feature",
        re.compile(
            r"\b(?:feat|feature|add|adds|added|implement|implements|implemented|support|supports|introduce|introduces)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "Documentation",
        re.compile(r"\b(?:doc|docs|documentation|readme)\b", re.IGNORECASE),
    ),
    (
        "Refactoring",
        re.compile(r"\b(?:refactor|refactoring|cleanup|restructure)\b", re.IGNORECASE),
    ),
    (
        "Dependency",
        re.compile(
            r"\b(?:dependabot|dependency|dependencies|deps|requirements|pip)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "Test",
        re.compile(r"\b(?:test|tests|testing|pytest|unittest)\b", re.IGNORECASE),
    ),
]


class CommitHistoryAnalyzer:
    """Extract and validate commit metadata from a repository's main branch."""

    def __init__(self, repo_path: Path, workspace_dir: Path) -> None:
        self.repo_path = repo_path.resolve()
        self.workspace_dir = workspace_dir.resolve()
        self.output_path = self.workspace_dir / "commits.csv"

    @staticmethod
    def classify_subject(subject: str) -> str:
        for commit_type, pattern in TYPE_RULES:
            if pattern.search(subject):
                return commit_type
        return "Other"

    @staticmethod
    def parse_records(output: str, hash_length: int) -> list[dict[str, str]]:
        commits = []
        hash_pattern = re.compile(rf"[0-9a-f]{{{hash_length}}}")

        for record in output.split(RECORD_SEPARATOR):
            record = record.strip("\r\n")
            if not record:
                continue

            fields = record.split(FIELD_SEPARATOR)
            if len(fields) != 9:
                raise ValueError(
                    f"Expected 9 fields in a Git record, received {len(fields)}."
                )

            (
                commit_hash,
                parents,
                author_name,
                author_email,
                author_date_raw,
                committer_date_raw,
                author_timestamp,
                committer_timestamp,
                subject,
            ) = fields
            parent_hashes = parents.split() if parents else []
            if not hash_pattern.fullmatch(commit_hash):
                raise ValueError(f"Git returned an invalid full commit hash: {commit_hash!r}")
            if any(not hash_pattern.fullmatch(parent) for parent in parent_hashes):
                raise ValueError(f"Git returned an invalid parent hash for {commit_hash}.")

            normalized_dates = []
            for label, timestamp_value in (
                ("author_timestamp", author_timestamp),
                ("committer_timestamp", committer_timestamp),
            ):
                try:
                    timestamp = int(timestamp_value)
                    normalized_date = datetime.fromtimestamp(
                        timestamp, tz=timezone.utc
                    ).isoformat(timespec="seconds")
                except (ValueError, OverflowError, OSError) as exc:
                    raise ValueError(
                        f"Invalid {label} for commit {commit_hash}: {timestamp_value!r}"
                    ) from exc
                normalized_dates.append(normalized_date)

            commits.append(
                {
                    "commit_hash": commit_hash,
                    "parent_hashes": " ".join(parent_hashes),
                    "author_name": author_name,
                    "author_email": author_email,
                    "author_date": normalized_dates[0],
                    "author_date_raw": author_date_raw,
                    "author_timestamp": author_timestamp,
                    "committer_date": normalized_dates[1],
                    "committer_date_raw": committer_date_raw,
                    "committer_timestamp": committer_timestamp,
                    "subject": subject,
                    "is_merge_commit": str(len(parent_hashes) > 1).lower(),
                    "commit_type": CommitHistoryAnalyzer.classify_subject(subject),
                }
            )

        return commits

    def _git(self, *args: str) -> str:
        result = subprocess.run(
            ["git", "-C", str(self.repo_path), *args],
            check=True,
            capture_output=True,
            encoding="utf-8",
            errors="surrogateescape",
        )
        return result.stdout.strip()

    def extract(self) -> list[dict[str, str]]:
        if not self.repo_path.is_dir():
            raise FileNotFoundError(f"Repository directory not found: {self.repo_path}")

        repository_root = Path(self._git("rev-parse", "--show-toplevel")).resolve()
        if repository_root != self.repo_path:
            raise ValueError(f"Path is not a Git repository root: {self.repo_path}")

        self._git("rev-parse", "--verify", "refs/heads/main")
        object_format = self._git("rev-parse", "--show-object-format")
        hash_lengths = {"sha1": 40, "sha256": 64}
        if object_format not in hash_lengths:
            raise ValueError(f"Unsupported Git object format: {object_format}")

        pretty_format = (
            f"%H{FIELD_SEPARATOR}%P{FIELD_SEPARATOR}%an{FIELD_SEPARATOR}%ae"
            f"{FIELD_SEPARATOR}%aI{FIELD_SEPARATOR}%cI{FIELD_SEPARATOR}%at"
            f"{FIELD_SEPARATOR}%ct{FIELD_SEPARATOR}%s"
            f"{RECORD_SEPARATOR}"
        )
        output = self._git("log", f"--format={pretty_format}", "main")
        return self.parse_records(output, hash_lengths[object_format])

    @staticmethod
    def validate(commits: list[dict[str, str]]) -> None:
        if not commits:
            raise ValueError("No commits were extracted from main.")

        hashes = [commit["commit_hash"] for commit in commits]
        if len(hashes) != len(set(hashes)):
            raise ValueError("Duplicate commit hashes were found.")

        for commit in commits:
            if not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", commit["commit_hash"]):
                raise ValueError(f"Invalid full commit hash: {commit['commit_hash']!r}")
            parent_count = len(commit["parent_hashes"].split())
            expected_merge_value = str(parent_count > 1).lower()
            if commit["is_merge_commit"] != expected_merge_value:
                raise ValueError(
                    f"Merge flag does not match parent count for {commit['commit_hash']}."
                )
            for date_field, timestamp_field in (
                ("author_date", "author_timestamp"),
                ("committer_date", "committer_timestamp"),
            ):
                try:
                    expected_date = datetime.fromtimestamp(
                        int(commit[timestamp_field]), tz=timezone.utc
                    ).isoformat(timespec="seconds")
                except (ValueError, OverflowError, OSError) as exc:
                    raise ValueError(
                        f"Invalid {timestamp_field} for {commit['commit_hash']}."
                    ) from exc
                if commit[date_field] != expected_date:
                    raise ValueError(
                        f"{date_field} does not match {timestamp_field} "
                        f"for {commit['commit_hash']}."
                    )

    def write_csv(self, commits: list[dict[str, str]]) -> None:
        self.workspace_dir.mkdir(parents=True, exist_ok=True)
        with self.output_path.open(
            "w", encoding="utf-8", errors="surrogateescape", newline=""
        ) as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=CSV_FIELDS)
            writer.writeheader()
            writer.writerows(commits)

    def verify_csv(self, expected_count: int) -> int:
        with self.output_path.open(
            "r", encoding="utf-8", errors="surrogateescape", newline=""
        ) as csv_file:
            reader = csv.DictReader(csv_file)
            if reader.fieldnames != CSV_FIELDS:
                raise ValueError("CSV header does not match the expected fields.")
            rows = list(reader)

        self.validate(rows)
        if len(rows) != expected_count:
            raise ValueError(
                f"CSV row count mismatch: expected {expected_count}, found {len(rows)}."
            )
        return len(rows)

    def run(self) -> None:
        commits = self.extract()
        self.validate(commits)
        self.write_csv(commits)
        verified_count = self.verify_csv(len(commits))
        merge_count = sum(
            commit["is_merge_commit"] == "true" for commit in commits
        )

        print(f"Extracted commits: {verified_count}")
        print(f"Merge commits: {merge_count}")
        print(f"Unique full commit hashes: {len({c['commit_hash'] for c in commits})}")
        print(f"CSV rows verified: {verified_count}")
        print(f"Output: {self.output_path}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Export commit metadata reachable from the repository's main branch."
    )
    default_repo = Path(__file__).resolve().parent.parent / "requests-source"
    parser.add_argument(
        "--repo",
        type=Path,
        default=default_repo,
        help="Path to the root of the cloned Requests repository.",
    )
    args = parser.parse_args()

    analyzer = CommitHistoryAnalyzer(args.repo, Path(__file__).resolve().parent)
    analyzer.run()


if __name__ == "__main__":
    main()
