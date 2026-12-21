import csv
import re
from collections import Counter
from datetime import datetime
from itertools import combinations
from pathlib import Path
from typing import Iterable, Mapping


ORIGINAL_RULES = [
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

V2_PRIORITY = [
    "Release",
    "Dependency",
    "Documentation",
    "Test",
    "CI/CD",
    "Compatibility",
    "Bug Fix",
    "Refactoring",
    "Maintenance",
    "Feature",
]

V2_RULES = [
    (
        "Release",
        (
            re.compile(
                r"^\s*v?\d+\.\d+(?:\.\d+)+(?:[.-][\w.-]+)?\s*$",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(?:prepare|cut|publish|tag|setup|set up)\b.{0,60}"
                r"\b(?:release|changelog|history)\b",
                re.IGNORECASE,
            ),
            re.compile(r"\b(?:new release|release notes?|release log)\b", re.IGNORECASE),
            re.compile(
                r"\b(?:changelog|history)\b.{0,50}\bv?\d+\.\d+(?:\.\d+)*\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(?:bump(?:ed)?|increment|set)\b.{0,35}"
                r"\bversion(?: numbers?)?\b.{0,35}\b\d+\.\d+(?:\.\d+)*\b|"
                r"\bincrement version numbers\b",
                re.IGNORECASE,
            ),
        ),
    ),
    (
        "Dependency",
        (
            re.compile(
                r"\b(?:dependabot|dependency|dependencies|deps|requirements)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(?:bump(?:ed)?|update(?:d)?|upgrade(?:d)?|pin(?:ned)?|"
                r"increase|raise|lower|downgrade|specify|set|install)\b"
                r".{0,100}\b(?:urllib3?|pyopenssl|certifi|idna|chardet|"
                r"charset[-_ ]normalizer|cryptography|codeql[-/]action|"
                r"actions/[a-z0-9_.-]+|pytest|ruff(?:-pre-commit)?|trustme|"
                r"setuptools|wheel|pip|pre-commit|httpbin|bleach|flake8|"
                r"pipenv|harden[-_]runner|lock[-_]threads|"
                r"gh-action-pypi-publish)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(?:bump|update|upgrade)\b.{0,100}"
                r"(?:https?://github\.com/\S+|\bthe actions group\b)",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(?:bump(?:ed)?|update(?:d)?|upgrade(?:d)?)\b\s+"
                r"[a-z0-9_.-]+/[a-z0-9_.-]+\s+from\s+\S+\s+to\s+\S+",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(?:update|bump|upgrade)\b.{0,50}"
                r"\b(?:pipfile\.lock|lockfile|requirements(?:\.txt)?)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(?:increase|raise|lower)\b.{0,60}"
                r"\b(?:upper|lower|minimum|maximum) limit\b.{0,60}"
                r"\b(?:urllib3?|pyopenssl|certifi|idna|chardet|pytest)\b",
                re.IGNORECASE,
            ),
        ),
    ),
    (
        "Documentation",
        (
            re.compile(
                r"\b(?:docs?|documentation|readme|authors(?:\.rst)?|"
                r"changelog|quick[ -]?start|contributors?|comments?|docstrings?|"
                r"advanced\.rst|index\.rst|api\.rst|dead links?)\b",
                re.IGNORECASE,
            ),
            re.compile(r"\.(?:rst|md)\b", re.IGNORECASE),
            re.compile(r"\bdocument(?:ed|ing|ation)?\b", re.IGNORECASE),
            re.compile(
                r"\bmention\b.{0,40}\b(?:python|behavior|documentation)\b|"
                r"\b(?:python|behavior|documentation)\b.{0,40}\bmention\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\bclarif(?:y|ies|ied|ication)\b.{0,60}"
                r"\b(?:instructions?|description|documentation|api|history)\b|"
                r"\b(?:instructions?|description|documentation|api|history)\b.{0,60}"
                r"\bclarif(?:y|ies|ied|ication)\b",
                re.IGNORECASE,
            ),
        ),
    ),
    (
        "Test",
        (
            re.compile(
                r"\b(?:test|tests|testing|pytest|unittest|doctest|fixture|coverage)\b",
                re.IGNORECASE,
            ),
        ),
    ),
    (
        "CI/CD",
        (
            re.compile(
                r"\b(?:ci/cd|workflow|appveyor|travis|circleci|jenkins|"
                r"buildkite|azure pipeline|github actions?|codeql[-/]action|"
                r"tox(?:\.ini)?|runner|actions group|pre-commit|lint(?:ing)?|"
                r"linter|pyright|mypy|ruff|makefile|build system|"
                r"build[- ]system|release tooling)\b",
                re.IGNORECASE,
            ),
            re.compile(r"\.github/workflows/", re.IGNORECASE),
        ),
    ),
    (
        "Compatibility",
        (
            re.compile(
                r"\b(?:compatib\w*|backward compatible|backwards compatible|"
                r"sslcontext|native chunking)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(?:python ?[23](?:\.\d+)?|py[23]|pypy)\b.{0,60}"
                r"\b(?:support(?:ed|ing)?|compatib\w*|drop(?:ped)?|remove(?:d)?|"
                r"work(?:s|ing)?|run(?:s|ning)?|break(?:s|ing)?|fail(?:s|ed)?|"
                r"allow(?:s|ed|ing)?)\b|"
                r"\b(?:support(?:ed|ing)?|compatib\w*|drop(?:ped)?|remove(?:d)?|"
                r"work(?:s|ing)?|run(?:s|ning)?|break(?:s|ing)?|fail(?:s|ed)?|"
                r"allow(?:s|ed|ing)?)\b"
                r".{0,60}\b(?:python ?[23](?:\.\d+)?|py[23]|pypy)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\bunicode\b.{0,60}\b(?:fieldnames?|strings?|encoding|decode|"
                r"bytes?|http auth|urls?|headers?|response|str)\b|"
                r"\b(?:fieldnames?|strings?|encoding|decode|bytes?|http auth|"
                r"urls?|headers?|response|str)\b.{0,60}\bunicode\b|"
                r"\bstr/unicode\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\bssl module\b.{0,50}\b(?:present|available|installed)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(?:tls|ssl)\b.{0,50}\b(?:settings?|certificates?|certificate bundle)\b|"
                r"\b(?:settings?|certificates?|certificate bundle)\b.{0,50}\b(?:tls|ssl)\b|"
                r"\b(?:ca )?certificate bundle\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(?:supported|supporting)\b.{0,40}"
                r"\b(?:interpreters?|python versions?|pypy)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(?:does not|doesn't|cannot|can't|won't)\s+work\b.{0,50}"
                r"\b(?:python ?[23](?:\.\d+)?|py[23]|pypy)\b|"
                r"\b(?:python ?[23](?:\.\d+)?|py[23]|pypy)\b.{0,50}"
                r"\b(?:does not|doesn't|cannot|can't|won't)\s+work\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\burllib3\b.{0,50}\bversion\b.{0,50}\b(?:numbers?|digits?)\b",
                re.IGNORECASE,
            ),
        ),
    ),
    (
        "Bug Fix",
        (
            re.compile(
                r"\b(?:bug|fix(?:es|ed|ing|up)?|regression|"
                r"resolves?|resolved|closes?|closed)\b",
                re.IGNORECASE,
            ),
            re.compile(r"(?<![A-Za-z0-9])fix[_-][A-Za-z0-9]", re.IGNORECASE),
        ),
    ),
    (
        "Feature",
        (
            re.compile(
                r"\b(?:feat|feature|add|adds|added|"
                r"implement(?:s|ed|ing)?|introduce(?:s|d|ing)?)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\badding\b.{0,60}\b(?:argument|option|header|delimiter|"
                r"utility|function|parameter|fallback|encoding|retry|api)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\bsupport(?:s|ed|ing)?\b.{0,60}\b(?:for|with|in|on)\b",
                re.IGNORECASE,
            ),
        ),
    ),
    (
        "Refactoring",
        (
            re.compile(
                r"\b(?:refactor(?:ing)?|restructure|cleanup|cleanups|"
                r"clean up|simplify|unnest)\b",
                re.IGNORECASE,
            ),
        ),
    ),
    (
        "Maintenance",
        (
            re.compile(
                r"\b(?:chore|maintenance|housekeeping|unused|whitespace|"
                r"formatting|indentation|spacing|space after|permissions?|exec permission|"
                r"setup\.py|\.gitignore|cleaner|packaging|manifest\.in|"
                r"generated wheel|setuptools|install\.ps1)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(?:remove|delete)\b.{0,50}"
                r"\b(?:old|dead|obsolete|unused|duplicate)\b",
                re.IGNORECASE,
            ),
        ),
    ),
]

ORIGINAL_CATEGORIES = [category for category, _ in ORIGINAL_RULES] + ["Other"]
V2_CONTENT_CATEGORIES = V2_PRIORITY + ["Other"]
CLASSIFICATION_FIELDS = [
    "commit_hash",
    "author_name",
    "committer_date",
    "is_merge_commit",
    "original_commit_type",
    "new_commit_type",
    "matched_categories",
    "original_matched_categories",
]
COMPARISON_FIELDS = [
    "classification_version",
    "scope",
    "category",
    "commit_count",
    "denominator",
    "percentage",
]
REQUIRED_FIELDS = {
    "commit_hash",
    "author_name",
    "committer_date",
    "is_merge_commit",
    "commit_type",
}


def match_categories(
    subject: str, rules: list[tuple[str, tuple[re.Pattern[str], ...]]]
) -> list[str]:
    matched = [
        category
        for category, patterns in rules
        if any(pattern.search(subject) for pattern in patterns)
    ]
    return sorted(matched, key=V2_PRIORITY.index)


def match_original_categories(subject: str) -> list[str]:
    return [
        category
        for category, pattern in ORIGINAL_RULES
        if pattern.search(subject)
    ]


def classify_regular_subject(subject: str) -> tuple[str, list[str]]:
    matched = match_categories(subject, V2_RULES)
    return (matched[0] if matched else "Other", matched)


def classify_commits(
    commits: Iterable[Mapping[str, str]], source_label: str = "commits.csv"
) -> tuple[list[dict[str, str]], dict[str, object]]:
    output_rows = []
    original_counts: Counter[str] = Counter()
    v2_counts: Counter[str] = Counter()
    original_pair_counts: Counter[tuple[str, str]] = Counter()
    v2_pair_counts: Counter[tuple[str, str]] = Counter()
    seen_hashes: set[str] = set()
    total = 0
    merge_count = 0
    first_other_merge = 0
    first_other_regular = 0
    changed_regular = 0
    first_other_reclassified = 0
    original_conflict_count = 0
    v2_conflict_count = 0
    original_conflict_examples = []
    v2_conflict_examples = []
    seen_v2_conflict_sets: set[tuple[str, ...]] = set()
    first_other_reclassified_counts: Counter[str] = Counter()
    first_other_reclassified_examples: dict[str, dict[str, str]] = {}

    for row_number, commit in enumerate(commits, start=2):
        total += 1
        commit_hash = (commit.get("commit_hash") or "").strip()
        if not commit_hash:
            raise ValueError(f"{source_label}: row {row_number}: commit_hash is missing.")
        if not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", commit_hash):
            raise ValueError(
                f"{source_label}: row {row_number}: invalid full commit hash "
                f"{commit_hash!r}."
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
            parsed_date = datetime.fromisoformat(date_value)
        except ValueError as exc:
            raise ValueError(
                f"{source_label}: row {row_number}, commit {commit_hash}: "
                f"cannot parse committer_date {date_value!r}."
            ) from exc
        if parsed_date.tzinfo is None:
            raise ValueError(
                f"{source_label}: row {row_number}, commit {commit_hash}: "
                f"committer_date must include a timezone."
            )

        original_type = (commit.get("commit_type") or "").strip()
        if original_type not in ORIGINAL_CATEGORIES:
            raise ValueError(
                f"{source_label}: row {row_number}, commit {commit_hash}: "
                f"unrecognized original commit_type {original_type!r}."
            )
        subject = commit.get("subject") or ""
        original_matches = match_original_categories(subject)
        original_counts[original_type] += 1
        for pair in combinations(original_matches, 2):
            original_pair_counts[pair] += 1
        if len(original_matches) > 1:
            original_conflict_count += 1
            if len(original_conflict_examples) < 5:
                original_conflict_examples.append(
                    {
                        "commit_hash": commit_hash,
                        "subject": subject,
                        "matched_categories": "; ".join(original_matches),
                    }
                )

        if original_type == "Other":
            if merge_value == "true":
                first_other_merge += 1
            else:
                first_other_regular += 1

        if merge_value == "true":
            new_type = "Merge Commit"
            matched = []
            merge_count += 1
        else:
            new_type, matched = classify_regular_subject(subject)
            v2_counts[new_type] += 1
            for pair in combinations(matched, 2):
                v2_pair_counts[pair] += 1
            if len(matched) > 1:
                v2_conflict_count += 1
                conflict_signature = tuple(matched)
                if (
                    conflict_signature not in seen_v2_conflict_sets
                    and len(v2_conflict_examples) < 8
                ):
                    seen_v2_conflict_sets.add(conflict_signature)
                    v2_conflict_examples.append(
                        {
                            "commit_hash": commit_hash,
                            "subject": subject,
                            "matched_categories": "; ".join(matched),
                            "new_commit_type": new_type,
                        }
                    )
            if new_type != original_type:
                changed_regular += 1
            if original_type == "Other" and new_type != "Other":
                first_other_reclassified += 1
                first_other_reclassified_counts[new_type] += 1
                first_other_reclassified_examples.setdefault(
                    new_type,
                    {"commit_hash": commit_hash, "subject": subject},
                )

        output_rows.append(
            {
                "commit_hash": commit_hash,
                "author_name": commit.get("author_name", ""),
                "committer_date": date_value,
                "is_merge_commit": merge_value,
                "original_commit_type": original_type,
                "new_commit_type": new_type,
                "matched_categories": "; ".join(matched),
                "original_matched_categories": "; ".join(original_matches),
            }
        )

    if total == 0:
        raise ValueError(f"{source_label}: no commit records were found.")

    regular_count = total - merge_count
    if sum(v2_counts.values()) != regular_count:
        raise ValueError("Second-version content categories do not cover all regular commits.")

    return output_rows, {
        "total": total,
        "merge_count": merge_count,
        "regular_count": regular_count,
        "first_other_merge": first_other_merge,
        "first_other_regular": first_other_regular,
        "original_counts": original_counts,
        "v2_counts": v2_counts,
        "original_pair_counts": original_pair_counts,
        "v2_pair_counts": v2_pair_counts,
        "original_conflict_count": original_conflict_count,
        "v2_conflict_count": v2_conflict_count,
        "original_conflict_examples": original_conflict_examples,
        "v2_conflict_examples": v2_conflict_examples,
        "changed_regular": changed_regular,
        "first_other_reclassified": first_other_reclassified,
        "first_other_reclassified_counts": first_other_reclassified_counts,
        "first_other_reclassified_examples": first_other_reclassified_examples,
    }


def read_commits(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", errors="surrogateescape", newline="") as handle:
        reader = csv.DictReader(handle)
        missing_fields = REQUIRED_FIELDS.difference(reader.fieldnames or [])
        if missing_fields:
            raise ValueError(
                f"{path}: missing required columns: {', '.join(sorted(missing_fields))}."
            )
        return list(reader)


def build_comparison(
    stats: Mapping[str, object]
) -> list[dict[str, str | int]]:
    total = int(stats["total"])
    regular_count = int(stats["regular_count"])
    merge_count = int(stats["merge_count"])
    original_counts = stats["original_counts"]
    v2_counts = stats["v2_counts"]
    rows: list[dict[str, str | int]] = []

    def add_row(version: str, scope: str, category: str, count: int, denominator: int) -> None:
        rows.append(
            {
                "classification_version": version,
                "scope": scope,
                "category": category,
                "commit_count": count,
                "denominator": denominator,
                "percentage": f"{count / denominator * 100:.2f}%",
            }
        )

    for category in ORIGINAL_CATEGORIES:
        add_row(
            "v1",
            "All commits (including merges)",
            category,
            int(original_counts[category]),
            total,
        )

    add_row("v2", "Commit structure", "Regular Commit", regular_count, total)
    add_row("v2", "Commit structure", "Merge Commit", merge_count, total)

    for category in V2_CONTENT_CATEGORIES:
        add_row(
            "v2",
            "Regular commits (content only)",
            category,
            int(v2_counts[category]),
            regular_count,
        )
    return rows


def write_csv(path: Path, fields: list[str], rows: list[Mapping[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def verify_classification_output(
    path: Path, expected_rows: list[dict[str, str]], stats: Mapping[str, object]
) -> None:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != CLASSIFICATION_FIELDS:
            raise ValueError(f"{path}: unexpected classification CSV columns.")
        rows = list(reader)

    if [row["commit_hash"] for row in rows] != [
        row["commit_hash"] for row in expected_rows
    ]:
        raise ValueError(f"{path}: output hashes differ from the input order.")
    if len({row["commit_hash"] for row in rows}) != int(stats["total"]):
        raise ValueError(f"{path}: duplicate or missing commit hashes.")
    merge_rows = [row for row in rows if row["is_merge_commit"] == "true"]
    regular_rows = [row for row in rows if row["is_merge_commit"] == "false"]
    if len(merge_rows) != int(stats["merge_count"]):
        raise ValueError(f"{path}: Merge Commit count changed during export.")
    if len(regular_rows) != int(stats["regular_count"]):
        raise ValueError(f"{path}: regular commit count changed during export.")
    if any(row["new_commit_type"] != "Merge Commit" for row in merge_rows):
        raise ValueError(f"{path}: merge was assigned a content category.")
    if any(not row["new_commit_type"] for row in regular_rows):
        raise ValueError(f"{path}: a regular commit has no content category.")
    if Counter(row["new_commit_type"] for row in regular_rows) != stats["v2_counts"]:
        raise ValueError(f"{path}: content category totals do not match.")


def verify_comparison_output(path: Path, stats: Mapping[str, object]) -> None:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != COMPARISON_FIELDS:
            raise ValueError(f"{path}: unexpected comparison CSV columns.")
        rows = list(reader)

    expected_groups = {
        ("v1", "All commits (including merges)"): int(stats["total"]),
        ("v2", "Commit structure"): int(stats["total"]),
        ("v2", "Regular commits (content only)"): int(stats["regular_count"]),
    }
    for key, denominator in expected_groups.items():
        group = [
            row
            for row in rows
            if (row["classification_version"], row["scope"]) == key
        ]
        if not group or any(int(row["denominator"]) != denominator for row in group):
            raise ValueError(f"{path}: invalid denominator for {key}.")
        if sum(int(row["commit_count"]) for row in group) != denominator:
            raise ValueError(
                f"{path}: category counts do not sum to denominator for {key}."
            )
        for row in group:
            expected_percentage = (
                f"{int(row['commit_count']) / denominator * 100:.2f}%"
            )
            if row["percentage"] != expected_percentage:
                raise ValueError(
                    f"{path}: invalid percentage for {key}, {row['category']}."
                )


def _format_pair_counts(pair_counts: Mapping[tuple[str, str], int]) -> str:
    top_pairs = sorted(pair_counts.items(), key=lambda item: (-item[1], item[0]))[:8]
    if not top_pairs:
        return "- No overlapping matches were found."
    return "\n".join(
        f"- {left} / {right}: {count}"
        for (left, right), count in top_pairs
    )


def _markdown_cell(value: str) -> str:
    return value.replace("|", r"\|").replace("\r", " ").replace("\n", " ")


def build_report(stats: Mapping[str, object]) -> str:
    total = int(stats["total"])
    regular_count = int(stats["regular_count"])
    merge_count = int(stats["merge_count"])
    original_counts = stats["original_counts"]
    v2_counts = stats["v2_counts"]
    original_conflicts = stats["original_conflict_examples"]
    v2_conflicts = stats["v2_conflict_examples"]
    reclassified_counts = stats["first_other_reclassified_counts"]
    reclassified_examples = stats["first_other_reclassified_examples"]

    original_table = "\n".join(
        f"| {category} | {original_counts[category]} | "
        f"{int(original_counts[category]) / total * 100:.2f}% |"
        for category in ORIGINAL_CATEGORIES
    )
    v2_table = "\n".join(
        f"| {category} | {v2_counts[category]} | "
        f"{int(v2_counts[category]) / regular_count * 100:.2f}% |"
        for category in V2_CONTENT_CATEGORIES
    )
    reclassified_table = "\n".join(
        f"| {category} | {reclassified_counts[category]} | "
        f"`{reclassified_examples[category]['commit_hash']}` — "
        f"{_markdown_cell(reclassified_examples[category]['subject'])} |"
        for category in V2_PRIORITY
        if reclassified_counts[category]
    ) or "| — | 0 | — |"
    comparison_examples = "\n".join(
        f"| `{row['commit_hash']}` | {_markdown_cell(row['subject'])} | "
        f"{row['matched_categories']} | {row['new_commit_type']} |"
        for row in v2_conflicts
    ) or "| — | No v2 conflicts | — | — |"

    old_examples = "\n".join(
        f"| `{row['commit_hash']}` | {_markdown_cell(row['subject'])} | "
        f"{row['matched_categories']} |"
        for row in original_conflicts
    ) or "| — | No original conflicts | — |"

    return f"""# 第二版提交类型分类报告

## 数据范围与结构分离

- 输入：工作区现有 `commits.csv`，共 **{total:,}** 条；没有重新抓取 Git 历史。
- 第一版 `Other`：**{int(stats['first_other_merge']) + int(stats['first_other_regular']):,}** 条，其中 Merge Commit **{int(stats['first_other_merge']):,}** 条、普通提交 **{int(stats['first_other_regular']):,}** 条。
- 第一版 Merge Commit 中另有 **{merge_count - int(stats['first_other_merge']):,}** 条曾被内容关键词归入其他类别。
- 第二版结构：普通提交 **{regular_count:,}** 条，Merge Commit **{merge_count:,}** 条。
- Merge Commit 只依据 `is_merge_commit` 识别，统一作为结构类型输出；不进入内容类别匹配。
- 普通提交的内容类型计数总和为 **{sum(v2_counts.values()):,}**，分母为 **{regular_count:,}**。Merge/Regular 结构比例的分母为全部 **{total:,}** 条。
- `commit_classification_v2.csv` 保留每条完整哈希、第一版类别、第二版类别、第二版所有匹配候选及第一版所有匹配类别。

## 规则差异与优先级

第一版对所有提交统一应用 Bug Fix、Feature、Documentation、Refactoring、Dependency、Test 六组关键词；按规则列表顺序命中首类，其余归为 Other。因而部分 Merge Commit 在第一版被内容关键词分类。第二版先拆出 Merge Commit，再对普通提交使用以下优先级（从高到低）：

{chr(10).join(f'{index}. {category}' for index, category in enumerate(V2_PRIORITY, 1))}

规则以标题中的明确语境为依据，而非仅凭通用 `update`、`change`、`add` 或 `bump` 词分类：

- **Release**：独立版本号标题，或版本号与 changelog/history 的明确发布语境。
- **Dependency**：明确依赖词，或更新/升级/固定版本的动词与已识别包名、外部依赖 URL、Actions 更新组等上下文同时出现。
- **Documentation**：文档标识、文档文件扩展名、README/AUTHORS/HISTORY/changelog/quick-start 等标题线索。
- **Test**：test、pytest、unittest、doctest、fixture、coverage 等明确测试上下文。
- **CI/CD**：workflow、AppVeyor、Travis、GitHub Actions、tox 等自动化配置上下文。
- **Compatibility**：明确兼容性、Python 版本、Unicode、SSLContext/SSL 模块可用性，或 urllib3 版本格式上下文。
- **Bug Fix**：明确 bug/fix/regression/resolve/close 等表达；也识别 `fix_...` 形式。
- **Feature**：feat/feature/add/implement/support/introduce 等明确功能表达；更具体的文档、测试、CI 或兼容性规则优先。
- **Refactoring**：refactor/restructure/cleanup/simplify/unnest 等重构表达。
- **Maintenance**：chore、未使用内容、格式/缩进/权限及明确项目配置维护。
- 没有可靠命中，或标题不足以判断时，保留 **Other**。

`matched_categories` 列按上述优先级记录普通提交命中的全部第二版候选类别；`new_commit_type` 是最终首选类别。`original_matched_categories` 记录第一版六类规则对原始标题的全部命中。Merge Commit 的 `matched_categories` 留空，表示已跳过内容分类。

## 第一版 Other 的完整构成及第二版结果

第一版 Other 中，Merge Commit **{int(stats['first_other_merge']):,}** 条被第二版单独识别为结构类型；普通提交 **{int(stats['first_other_regular']):,}** 条进入内容分类。第一版 Other 普通提交中有 **{int(stats['first_other_reclassified']):,}** 条获得了第二版内容类别，另有 **{int(stats['first_other_regular']) - int(stats['first_other_reclassified']):,}** 条仍为 Other。

| 从第一版 Other 普通提交重新分类到 | 数量 | 一个真实标题样例（含完整哈希） |
|---|---:|---|
{reclassified_table}

第二版普通提交 Other 为 **{int(v2_counts['Other']):,}** 条；它由第一版 Other 中未重分类的普通提交，以及少量第一版其他内容类别中无法在第二版标题规则下可靠识别的提交组成。

| 第二版普通提交类别 | 数量 | 占普通提交比例 |
|---|---:|---:|
{v2_table}

其中第二版 Other 为 **{int(v2_counts['Other']):,} / {regular_count:,} = {int(v2_counts['Other']) / regular_count * 100:.2f}%**。此比例不是以 6,497 为分母。

## 第一版冲突及第二版冲突处理

按第一版原始六组正则完整扫描全部标题，**{int(stats['original_conflict_count']):,}** 条标题命中多个第一版类别。常见冲突类别组合如下（组合次数不互斥）：

{_format_pair_counts(stats['original_pair_counts'])}

第一版冲突示例：

| 完整 commit_hash | subject | 第一版全部命中 |
|---|---|---|
{old_examples}

第二版普通提交中有 **{int(stats['v2_conflict_count']):,}** 条命中多个候选类别。按明确优先级选择最终类别，同时保留全部候选：

| 完整 commit_hash | subject | matched_categories | new_commit_type |
|---|---|---|---|
{comparison_examples}

第二版类别比例使用各自明确分母：第一版所有内容类使用全部提交数；第二版结构类使用全部提交数；第二版内容类只使用普通提交数。

## 修改前后类别数量与比例

### 第一版（全部提交为分母：{total:,}）

| 类别 | 数量 | 占全部提交 |
|---|---:|---:|
{original_table}

### 第二版结构（全部提交为分母：{total:,}）

| 结构 | 数量 | 占全部提交 |
|---|---:|---:|
| Regular Commit | {regular_count} | {regular_count / total * 100:.2f}% |
| Merge Commit | {merge_count} | {merge_count / total * 100:.2f}% |

### 第二版内容类别（仅普通提交为分母：{regular_count:,}）

| 类别 | 数量 | 占普通提交 |
|---|---:|---:|
{v2_table}

第二版普通提交中有 **{int(stats['changed_regular']):,}** 条最终类别与第一版 `commit_type` 不同。此数包含从第一版其他内容类别重新归类的普通提交；Merge Commit 的结构拆分另行统计，不计入普通提交的内容重分类数。

## `classification_comparison.csv` 口径

该文件以 `classification_version` 和 `scope` 区分三种统计：

1. `v1 / All commits (including merges)`：第一版单一内容标签，分母 6,497。
2. `v2 / Commit structure`：Regular Commit 与 Merge Commit，分母 6,497。
3. `v2 / Regular commits (content only)`：第二版内容标签，分母 {regular_count}。

每行同时保存 `denominator` 和两位小数的 `percentage`，避免把排除 Merge Commit 的内容类别比例误认为以全部提交为分母。

## 局限性

- 分类只依据提交标题，不能代替 PR 描述、Issue、差异代码或人工语义审核。
- Release、依赖、CI/CD 等规则依赖项目标题中明确的文件名、包名和动作词；未识别的生态系统名称会保留 Other。
- 版本号可能指依赖版本而非 Requests 发布；因此 Release 规则要求独立版本标题或 changelog/history 发布上下文。
- 标题可能同时描述文档、测试和缺陷。优先级使最终类别可复现，但单类别统计会丢失次要语义；完整候选已保存在 CSV。
- `Other` 表示规则无法可靠分类，不等同于提交本身没有意义。
- 本次不修改 `analyze_commits.py`、`commits.csv`、其他既有统计 CSV 或 `requests-source`。
"""


def main() -> None:
    workspace = Path(__file__).resolve().parent
    input_path = workspace / "commits.csv"
    output_dir = workspace / "outputs"
    output_dir.mkdir(exist_ok=True)

    commits = read_commits(input_path)
    classified, stats = classify_commits(commits, str(input_path))
    comparison = build_comparison(stats)

    classification_path = output_dir / "commit_classification_v2.csv"
    comparison_path = output_dir / "classification_comparison.csv"
    report_path = output_dir / "classification_v2_report.md"
    write_csv(classification_path, CLASSIFICATION_FIELDS, classified)
    write_csv(comparison_path, COMPARISON_FIELDS, comparison)
    verify_classification_output(classification_path, classified, stats)
    verify_comparison_output(comparison_path, stats)
    report_path.write_text(build_report(stats), encoding="utf-8")

    print(f"Input commits: {stats['total']}")
    print(
        f"First-version Other: {int(stats['first_other_merge']) + int(stats['first_other_regular'])} "
        f"(merges {stats['first_other_merge']}, regular {stats['first_other_regular']})"
    )
    print(f"Merge Commit: {stats['merge_count']}")
    print(f"Regular Commit: {stats['regular_count']}")
    print(f"Reclassified ordinary commits: {stats['changed_regular']}")
    print(f"Second-version category conflicts: {stats['v2_conflict_count']}")
    print(f"Second-version regular Other: {stats['v2_counts']['Other']}")
    print(f"Output: {classification_path}")
    print(f"Output: {comparison_path}")
    print(f"Output: {report_path}")


if __name__ == "__main__":
    main()
