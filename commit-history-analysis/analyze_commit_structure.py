import csv
from datetime import datetime
from pathlib import Path
from typing import Iterable, Mapping


COMMIT_STRUCTURE_FIELDS = ["commit_type", "commit_count", "percentage"]
YEARLY_STRUCTURE_FIELDS = [
    "year",
    "regular_commit_count",
    "merge_commit_count",
]
REGULAR_COMMIT = "Regular Commit"
MERGE_COMMIT = "Merge Commit"
REQUIRED_FIELDS = {"commit_hash", "is_merge_commit", "committer_date"}


def analyze_commit_structure(
    commits: Iterable[Mapping[str, str]], source_label: str = "commits.csv"
) -> tuple[list[dict[str, str | int]], list[dict[str, int]], int]:
    commit_counts = {REGULAR_COMMIT: 0, MERGE_COMMIT: 0}
    yearly_counts: dict[int, dict[str, int]] = {}
    seen_hashes: set[str] = set()
    total_commits = 0

    for row_number, commit in enumerate(commits, start=2):
        total_commits += 1
        commit_hash = (commit.get("commit_hash") or "").strip()
        if not commit_hash:
            raise ValueError(
                f"{source_label}: row {row_number}: commit_hash is missing."
            )
        if commit_hash in seen_hashes:
            raise ValueError(
                f"{source_label}: row {row_number}: duplicate commit_hash "
                f"{commit_hash}."
            )
        seen_hashes.add(commit_hash)

        merge_value = (commit.get("is_merge_commit") or "").strip().lower()
        if merge_value not in {"true", "false"}:
            raise ValueError(
                f"{source_label}: row {row_number}, commit {commit_hash}: "
                f"is_merge_commit is missing or unrecognized: {merge_value!r}."
            )

        date_value = commit.get("committer_date")
        if not date_value:
            raise ValueError(
                f"{source_label}: row {row_number}, commit {commit_hash}: "
                "committer_date is missing."
            )
        try:
            committer_date = datetime.fromisoformat(date_value)
        except ValueError as exc:
            raise ValueError(
                f"{source_label}: row {row_number}, commit {commit_hash}: "
                f"cannot parse committer_date {date_value!r}."
            ) from exc
        if committer_date.tzinfo is None:
            raise ValueError(
                f"{source_label}: row {row_number}, commit {commit_hash}: "
                f"committer_date must include a timezone: {date_value!r}."
            )

        commit_type = MERGE_COMMIT if merge_value == "true" else REGULAR_COMMIT
        commit_counts[commit_type] += 1
        year_counts = yearly_counts.setdefault(
            committer_date.year,
            {REGULAR_COMMIT: 0, MERGE_COMMIT: 0},
        )
        year_counts[commit_type] += 1

    if total_commits == 0:
        raise ValueError(f"{source_label}: no commit records were found.")

    structure_rows = [
        {
            "commit_type": commit_type,
            "commit_count": commit_counts[commit_type],
            "percentage": f"{commit_counts[commit_type] / total_commits * 100:.2f}%",
        }
        for commit_type in (REGULAR_COMMIT, MERGE_COMMIT)
    ]
    yearly_rows = [
        {
            "year": year,
            "regular_commit_count": yearly_counts[year][REGULAR_COMMIT],
            "merge_commit_count": yearly_counts[year][MERGE_COMMIT],
        }
        for year in sorted(yearly_counts)
    ]

    if sum(commit_counts.values()) != total_commits:
        raise ValueError("Commit type counts do not match the input row count.")
    if sum(
        row["regular_commit_count"] + row["merge_commit_count"]
        for row in yearly_rows
    ) != total_commits:
        raise ValueError("Yearly commit counts do not match the input row count.")

    return structure_rows, yearly_rows, total_commits


def read_commits(commits_path: Path) -> list[dict[str, str]]:
    with commits_path.open(
        "r", encoding="utf-8", errors="surrogateescape", newline=""
    ) as csv_file:
        reader = csv.DictReader(csv_file)
        missing_fields = REQUIRED_FIELDS.difference(reader.fieldnames or [])
        if missing_fields:
            missing = ", ".join(sorted(missing_fields))
            raise ValueError(
                f"{commits_path}: required CSV column(s) missing: {missing}."
            )
        return list(reader)


def write_csv(path: Path, fields: list[str], rows: list[dict[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def verify_commit_structure(path: Path, expected_total: int) -> None:
    with path.open("r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        if reader.fieldnames != COMMIT_STRUCTURE_FIELDS:
            raise ValueError(f"{path}: unexpected CSV columns.")
        rows = list(reader)

    if [row["commit_type"] for row in rows] != [REGULAR_COMMIT, MERGE_COMMIT]:
        raise ValueError(f"{path}: expected one row for each commit type.")
    if sum(int(row["commit_count"]) for row in rows) != expected_total:
        raise ValueError(f"{path}: commit counts do not match the input total.")
    for row in rows:
        expected_percentage = (
            f"{int(row['commit_count']) / expected_total * 100:.2f}%"
        )
        if row["percentage"] != expected_percentage:
            raise ValueError(f"{path}: invalid percentage for {row['commit_type']}.")


def verify_yearly_structure(path: Path, expected_total: int) -> None:
    with path.open("r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        if reader.fieldnames != YEARLY_STRUCTURE_FIELDS:
            raise ValueError(f"{path}: unexpected CSV columns.")
        rows = list(reader)

    years = [int(row["year"]) for row in rows]
    if years != sorted(years) or len(years) != len(set(years)):
        raise ValueError(f"{path}: years are not unique and ascending.")
    yearly_total = sum(
        int(row["regular_commit_count"]) + int(row["merge_commit_count"])
        for row in rows
    )
    if yearly_total != expected_total:
        raise ValueError(f"{path}: yearly counts do not match the input total.")


def main() -> None:
    workspace_dir = Path(__file__).resolve().parent
    commits_path = workspace_dir / "commits.csv"
    structure_path = workspace_dir / "commit_structure.csv"
    yearly_path = workspace_dir / "yearly_commit_structure.csv"

    commits = read_commits(commits_path)
    structure_rows, yearly_rows, total_commits = analyze_commit_structure(
        commits, str(commits_path)
    )
    write_csv(structure_path, COMMIT_STRUCTURE_FIELDS, structure_rows)
    write_csv(yearly_path, YEARLY_STRUCTURE_FIELDS, yearly_rows)
    verify_commit_structure(structure_path, total_commits)
    verify_yearly_structure(yearly_path, total_commits)

    for row in structure_rows:
        print(
            f"{row['commit_type']}: {row['commit_count']} "
            f"({row['percentage']})"
        )
    print(f"Total commits: {total_commits}")
    print(f"Yearly rows: {len(yearly_rows)}")
    print(f"Output: {structure_path}")
    print(f"Output: {yearly_path}")


if __name__ == "__main__":
    main()
