# Requests commit history extraction

This first-stage tool reads the real Git history in the local Requests clone and
exports commit metadata to `commits.csv`. It does not modify the source
repository. It uses only Python's standard library and the installed Git
command-line client.

## Data source and scope

- Source: the local clone in `..\requests-source` by default.
- Scope: every commit reachable from the local `main` branch, including merge
  commits. Git lists each reachable commit once.
- Dates: `author_date` and `committer_date` are normalized to UTC from Git's
  Unix timestamps. `author_date_raw` and `committer_date_raw` preserve Git's
  original ISO-like output exactly, and the corresponding `*_timestamp` fields
  preserve the source epoch seconds.
- Traceability: `commit_hash` and `parent_hashes` contain full object IDs.
- Merge definition: a commit with more than one parent has
  `is_merge_commit=true`; other commits are `false`.

The `CommitHistoryAnalyzer` class is the analysis entity for this project. In this phase it
encapsulates Git-history extraction, commit-type classification, integrity
checks, and CSV export so that later statistics can build on a single validated
dataset.

## Commit-type rules

Classification inspects the commit **subject only**, uses case-insensitive
whole-word keyword matching, and assigns the first matching category in this
order:

1. **Bug Fix**: `bug`, `fix`, `fixes`, `fixed`, `fixing`, `regression`,
   `resolve`, `resolves`, `resolved`, `close`, `closes`, `closed`
2. **Feature**: `feat`, `feature`, `add`, `adds`, `added`, `implement`,
   `implements`, `implemented`, `support`, `supports`, `introduce`, `introduces`
3. **Documentation**: `doc`, `docs`, `documentation`, `readme`
4. **Refactoring**: `refactor`, `refactoring`, `cleanup`, `restructure`
5. **Dependency**: `dependabot`, `dependency`, `dependencies`, `deps`,
   `requirements`, `pip`
6. **Test**: `test`, `tests`, `testing`, `pytest`, `unittest`
7. **Other**: no keyword above appears in the subject

These are deterministic text rules, not a judgment about a change's intent.
Overlapping matches use the order above; unrecognized subjects remain `Other`.

## Run

From this directory:

```powershell
python analyze_commits.py
```

To specify a different clone:

```powershell
python analyze_commits.py --repo "C:\path\to\Requests"
```

The script writes `commits.csv` beside itself. It checks full hash format,
duplicate hashes, timezone-aware dates, merge flags against parent counts,
expected CSV columns, and the exported row count. The CSV is generated from the
repository at the time the command is run; record the clone revision when using
it in a report:

```powershell
git -C ..\requests-source rev-parse main
```

## CSV fields

`commit_hash`, `parent_hashes`, `author_name`, `author_email`, `author_date`,
`author_date_raw`, `author_timestamp`, `committer_date`, `committer_date_raw`,
`committer_timestamp`, `subject`, `is_merge_commit`, and `commit_type`.

The row count is the number of commits reachable from `main`, not a claim about
unique human contributors or bug counts. Later analyses should state their own
aggregation rules, such as whether to count merge commits. A historical commit
in this repository has an invalid timezone in its raw Git date (for example
`+051800`, rendered as `+518:00`). The raw value is retained rather than
silently repaired; the Unix timestamp provides an unambiguous UTC date for
time-based analysis.

## Annual commit counts

Run the annual summary from this directory:

```powershell
python analyze_yearly_commits.py
```

This second-stage script reads the existing `commits.csv` only; it does not
re-run Git or modify that source CSV. It writes `yearly_commits.csv` with
`year` and `commit_count` columns. The year is taken from `committer_date`
(UTC), every CSV row is counted including merge commits, and output years are
sorted ascending. A missing or unparseable date, a missing required column, or
an empty input is reported as an error instead of being skipped. The program
also verifies that output years are unique and ascending and that yearly counts
sum to the number of input rows.

## Developer contribution counts

Run the contributor summary from this directory:

```powershell
python analyze_contributors.py
```

The script reads the existing `commits.csv` only and writes
`contributors.csv`. It groups by `author_email` after trimming surrounding
whitespace and comparing case-insensitively. All rows are counted, including
merge commits. If one email is associated with multiple names, `author_name`
shows the most frequent name (ties are resolved alphabetically), while
`author_name_variants` lists the observed names.

An email is reported as missing when it is empty after trimming. A non-empty
email is reported as malformed if it has surrounding whitespace or does not
match the documented minimal pattern `non-whitespace@non-whitespace.domain`
(a dot is required in the domain). These checks are a transparent data-quality
rule, not full RFC email validation. Records with malformed emails are still
counted under their normalized email. A record with no email cannot be safely
grouped with other records, so it remains a separate identity using its commit
hash in `identity_key`; it is not silently discarded or combined with other
unknown authors. `email_status` and the run summary report these cases and
missing author names.

The output is sorted by `commit_count` descending, then by email and name for
deterministic ties. The sum of contributor counts is checked against the number
of input commits.

## Monthly commit counts

Run the monthly summary from this directory:

```powershell
python analyze_monthly_commits.py
```

The script reads the existing `commits.csv` only and writes
`monthly_commits.csv` with `year_month` (`YYYY-MM`) and `commit_count` columns.
Each row is grouped by the year and month in `committer_date` (UTC); every input
commit is counted, including merge commits. Only months containing commits are
listed, in ascending order. Missing or unparseable dates, a missing required
column, or empty input are reported as errors rather than silently skipped.
The output is checked for unique ascending months and a total matching the
number of input commits.

## Merge and regular commit structure

Run the commit structure summary from this directory:

```powershell
python analyze_commit_structure.py
```

The script reads the existing `commits.csv` only and writes
`commit_structure.csv` and `yearly_commit_structure.csv`. It accepts only
`true` or `false` (case-insensitive, surrounding whitespace ignored) in
`is_merge_commit`; missing or unrecognized values cause an explicit error.
Every row is counted once, including merge commits. The overall percentage is
the type count divided by all input commits, formatted to two decimal places.
The yearly file groups by the year in `committer_date` (UTC), with separate
ordinary-commit and merge-commit counts in ascending year order. The program
checks that both overall and yearly totals equal the number of input records.
