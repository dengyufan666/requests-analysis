import csv
from datetime import datetime
from pathlib import Path
from typing import Iterable, Mapping


YEARLY_FIELDS = ["year", "commit_count"]


def summarize_yearly_commits(
    commits: Iterable[Mapping[str, str]], source_label: str = "commits.csv"
) -> list[dict[str, int]]:
    yearly_counts: dict[int, int] = {}

    for row_number, commit in enumerate(commits, start=2):
        commit_hash = commit.get("commit_hash", "<missing commit hash>")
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

        year = committer_date.year
        yearly_counts[year] = yearly_counts.get(year, 0) + 1

    if not yearly_counts:
        raise ValueError(f"{source_label}: no commit records were found.")

    return [
        {"year": year, "commit_count": yearly_counts[year]}
        for year in sorted(yearly_counts)
    ]


def read_commits(commits_path: Path) -> list[dict[str, str]]:
    with commits_path.open(
        "r", encoding="utf-8", errors="surrogateescape", newline=""
    ) as csv_file:
        reader = csv.DictReader(csv_file)
        required_fields = {"commit_hash", "committer_date"}
        missing_fields = required_fields.difference(reader.fieldnames or [])
        if missing_fields:
            missing = ", ".join(sorted(missing_fields))
            raise ValueError(
                f"{commits_path}: required CSV column(s) missing: {missing}."
            )
        return list(reader)


def write_yearly_csv(output_path: Path, yearly_rows: list[dict[str, int]]) -> None:
    with output_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=YEARLY_FIELDS)
        writer.writeheader()
        writer.writerows(yearly_rows)


def verify_yearly_csv(output_path: Path, expected_total: int) -> list[dict[str, int]]:
    with output_path.open("r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        if reader.fieldnames != YEARLY_FIELDS:
            raise ValueError(f"{output_path}: unexpected CSV columns.")

        rows = [
            {"year": int(row["year"]), "commit_count": int(row["commit_count"])}
            for row in reader
        ]

    years = [row["year"] for row in rows]
    if years != sorted(years) or len(years) != len(set(years)):
        raise ValueError(f"{output_path}: years are not unique and ascending.")

    actual_total = sum(row["commit_count"] for row in rows)
    if actual_total != expected_total:
        raise ValueError(
            f"{output_path}: total {actual_total} does not match "
            f"input commit count {expected_total}."
        )
    return rows


def main() -> None:
    workspace_dir = Path(__file__).resolve().parent
    commits_path = workspace_dir / "commits.csv"
    output_path = workspace_dir / "yearly_commits.csv"

    commits = read_commits(commits_path)
    yearly_rows = summarize_yearly_commits(commits, str(commits_path))
    write_yearly_csv(output_path, yearly_rows)
    verified_rows = verify_yearly_csv(output_path, len(commits))

    print(f"Input commits: {len(commits)}")
    print(f"Annual total: {sum(row['commit_count'] for row in verified_rows)}")
    print(f"Years: {len(verified_rows)}")
    print(f"Output: {output_path}")


if __name__ == "__main__":
    main()
