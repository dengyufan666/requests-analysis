import csv
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Mapping


@dataclass
class _ContributorGroup:
    author_email: str
    email_statuses: set[str] = field(default_factory=set)
    name_counts: Counter[str] = field(default_factory=Counter)
    name_variants: set[str] = field(default_factory=set)
    commit_count: int = 0


CONTRIBUTOR_FIELDS = [
    "author_name",
    "author_email",
    "commit_count",
    "author_name_variants",
    "identity_key",
    "email_status",
]
EMAIL_PATTERN = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
REQUIRED_FIELDS = {
    "commit_hash",
    "author_name",
    "author_email",
    "is_merge_commit",
}


def summarize_contributors(
    commits: Iterable[Mapping[str, str]],
) -> tuple[list[dict[str, str | int]], dict[str, int]]:
    groups: dict[str, _ContributorGroup] = {}
    seen_hashes: set[str] = set()
    missing_email_records = 0
    malformed_email_records = 0
    missing_name_records = 0
    author_info_issue_records = 0
    commit_count = 0

    for row_number, commit in enumerate(commits, start=2):
        commit_count += 1
        commit_hash = (commit.get("commit_hash") or "").strip()
        if not commit_hash:
            raise ValueError(f"Input row {row_number}: commit_hash is missing.")
        if commit_hash in seen_hashes:
            raise ValueError(f"Input row {row_number}: duplicate commit_hash {commit_hash}.")
        seen_hashes.add(commit_hash)

        author_name = (commit.get("author_name") or "").strip()
        if not author_name:
            missing_name_records += 1

        raw_email = commit.get("author_email") or ""
        normalized_email = raw_email.strip().casefold()
        if not normalized_email:
            email_status = "missing"
            missing_email_records += 1
            identity_key = f"missing-email:{commit_hash}"
        else:
            email_status = "valid"
            if (
                raw_email != raw_email.strip()
                or not EMAIL_PATTERN.fullmatch(normalized_email)
            ):
                email_status = "malformed"
                malformed_email_records += 1
            identity_key = normalized_email

        if not author_name or email_status != "valid":
            author_info_issue_records += 1

        group = groups.setdefault(
            identity_key,
            _ContributorGroup(author_email=normalized_email),
        )
        group.commit_count += 1
        group.email_statuses.add(email_status)
        if author_name:
            group.name_counts[author_name] += 1
            group.name_variants.add(author_name)

    if commit_count == 0:
        raise ValueError("Input CSV contains no commit records.")

    contributor_rows = []
    for identity_key, group in groups.items():
        name_counts = group.name_counts
        if name_counts:
            author_name = min(
                name_counts,
                key=lambda name: (-name_counts[name], name.casefold(), name),
            )
        else:
            author_name = ""

        name_variants = sorted(
            group.name_variants, key=lambda name: (name.casefold(), name)
        )
        email_statuses = group.email_statuses
        email_status = (
            "malformed"
            if "malformed" in email_statuses
            else "missing"
            if "missing" in email_statuses
            else "valid"
        )
        contributor_rows.append(
            {
                "author_name": author_name,
                "author_email": group.author_email,
                "commit_count": group.commit_count,
                "author_name_variants": " | ".join(name_variants),
                "identity_key": identity_key,
                "email_status": email_status,
            }
        )

    contributor_rows.sort(
        key=lambda row: (
            -int(row["commit_count"]),
            str(row["author_email"]),
            str(row["author_name"]).casefold(),
            str(row["identity_key"]),
        )
    )
    return contributor_rows, {
        "commit_count": commit_count,
        "author_count": len(contributor_rows),
        "missing_email_records": missing_email_records,
        "malformed_email_records": malformed_email_records,
        "email_issue_records": missing_email_records + malformed_email_records,
        "missing_name_records": missing_name_records,
        "author_info_issue_records": author_info_issue_records,
    }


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

        commits = list(reader)

    for row_number, commit in enumerate(commits, start=2):
        merge_value = (commit.get("is_merge_commit") or "").strip().lower()
        if merge_value not in {"true", "false"}:
            raise ValueError(
                f"{commits_path}: row {row_number}, commit "
                f"{commit.get('commit_hash', '<unknown>')}: "
                f"invalid is_merge_commit value {merge_value!r}."
            )
    return commits


def write_contributors(
    output_path: Path, contributors: list[dict[str, str | int]]
) -> None:
    with output_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CONTRIBUTOR_FIELDS)
        writer.writeheader()
        writer.writerows(contributors)


def main() -> None:
    workspace_dir = Path(__file__).resolve().parent
    commits_path = workspace_dir / "commits.csv"
    output_path = workspace_dir / "contributors.csv"

    commits = read_commits(commits_path)
    contributors, stats = summarize_contributors(commits)
    write_contributors(output_path, contributors)

    total_by_contributors = sum(
        int(contributor["commit_count"]) for contributor in contributors
    )
    if total_by_contributors != stats["commit_count"]:
        raise ValueError(
            f"Contributor counts sum to {total_by_contributors}, but input has "
            f"{stats['commit_count']} commits."
        )

    print(f"Input commits: {stats['commit_count']}")
    print(f"Contributor identities: {stats['author_count']}")
    print(f"Sum of contributor commit counts: {total_by_contributors}")
    print(f"Missing author email records: {stats['missing_email_records']}")
    print(f"Malformed author email records: {stats['malformed_email_records']}")
    print(f"Email issue records total: {stats['email_issue_records']}")
    print(f"Missing author name records: {stats['missing_name_records']}")
    print(f"Records with any author information issue: {stats['author_info_issue_records']}")
    print(f"Output: {output_path}")


if __name__ == "__main__":
    main()
