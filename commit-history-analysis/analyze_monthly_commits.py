import csv
from datetime import datetime
from pathlib import Path
from typing import Iterable, Mapping


MONTHLY_FIELDS = ["year_month", "commit_count"]


def summarize_monthly_commits(
    commits: Iterable[Mapping[str, str]], source_label: str = "commits.csv"
) -> list[dict[str, str | int]]:
    monthly_counts: dict[str, int] = {}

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

        year_month = committer_date.strftime("%Y-%m")
        monthly_counts[year_month] = monthly_counts.get(year_month, 0) + 1

    if not monthly_counts:
        raise ValueError(f"{source_label}: no commit records were found.")

    return [
        {"year_month": year_month, "commit_count": monthly_counts[year_month]}
        for year_month in sorted(monthly_counts)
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


def write_monthly_csv(
    output_path: Path, monthly_rows: list[dict[str, str | int]]
) -> None:
    with output_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=MONTHLY_FIELDS)
        writer.writeheader()
        writer.writerows(monthly_rows)


def verify_monthly_csv(
    output_path: Path, expected_total: int
) -> list[dict[str, str | int]]:
    with output_path.open("r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        if reader.fieldnames != MONTHLY_FIELDS:
            raise ValueError(f"{output_path}: unexpected CSV columns.")

        rows = [
            {"year_month": row["year_month"], "commit_count": int(row["commit_count"])}
            for row in reader
        ]

    year_months = [str(row["year_month"]) for row in rows]
    if (
        year_months != sorted(year_months)
        or len(year_months) != len(set(year_months))
    ):
        raise ValueError(f"{output_path}: months are not unique and ascending.")

    actual_total = sum(int(row["commit_count"]) for row in rows)
    if actual_total != expected_total:
        raise ValueError(
            f"{output_path}: total {actual_total} does not match "
            f"input commit count {expected_total}."
        )
    return rows


def main() -> None:
    workspace_dir = Path(__file__).resolve().parent
    commits_path = workspace_dir / "commits.csv"
    output_path = workspace_dir / "monthly_commits.csv"

    commits = read_commits(commits_path)
    monthly_rows = summarize_monthly_commits(commits, str(commits_path))
    write_monthly_csv(output_path, monthly_rows)
    verified_rows = verify_monthly_csv(output_path, len(commits))

    print(f"Input commits: {len(commits)}")
    print(f"Monthly total: {sum(int(row['commit_count']) for row in verified_rows)}")
    print(f"Months: {len(verified_rows)}")
    print(f"Output: {output_path}")


if __name__ == "__main__":
    main()
