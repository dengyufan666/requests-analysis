import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib import font_manager


WORKSPACE = Path(__file__).resolve().parent
INPUT_PATH = WORKSPACE / "yearly_commit_structure.csv"
YEARLY_TOTALS_PATH = WORKSPACE / "yearly_commits.csv"
OUTPUT_PATH = WORKSPACE / "outputs" / "figures" / "yearly_commit_structure.png"
EXPECTED_YEARS = list(range(2011, 2027))
EXPECTED_REGULAR_TOTAL = 4885
EXPECTED_MERGE_TOTAL = 1612
EXPECTED_TOTAL = 6497
CHINESE_FONT_CANDIDATES = ("Microsoft YaHei", "SimHei", "Microsoft JhengHei")


def read_csv_rows(path: Path, required_fields: set[str]) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        missing_fields = required_fields.difference(reader.fieldnames or [])
        if missing_fields:
            raise ValueError(
                f"{path}: missing required columns: {', '.join(sorted(missing_fields))}"
            )
        return list(reader)


def load_yearly_structure(
    path: Path, yearly_totals_path: Path
) -> tuple[list[int], list[int], list[int]]:
    rows = read_csv_rows(
        path, {"year", "regular_commit_count", "merge_commit_count"}
    )
    if len(rows) != len(EXPECTED_YEARS):
        raise ValueError(
            f"{path}: found {len(rows)} years; expected {len(EXPECTED_YEARS)}. "
            "Chart generation stopped."
        )

    years: list[int] = []
    regular_counts: list[int] = []
    merge_counts: list[int] = []
    for row_number, row in enumerate(rows, start=2):
        try:
            year = int(row["year"])
            regular_count = int(row["regular_commit_count"])
            merge_count = int(row["merge_commit_count"])
        except (TypeError, ValueError) as exc:
            raise ValueError(
                f"{path}: row {row_number} has an invalid year or commit count."
            ) from exc
        if regular_count < 0 or merge_count < 0:
            raise ValueError(
                f"{path}: row {row_number} contains a negative commit count."
            )
        years.append(year)
        regular_counts.append(regular_count)
        merge_counts.append(merge_count)

    if years != EXPECTED_YEARS:
        raise ValueError(
            f"{path}: expected ascending years 2011-2026; found {years}."
        )

    yearly_rows = read_csv_rows(yearly_totals_path, {"year", "commit_count"})
    try:
        yearly_totals = {
            int(row["year"]): int(row["commit_count"]) for row in yearly_rows
        }
    except (TypeError, ValueError) as exc:
        raise ValueError(
            f"{yearly_totals_path}: year and commit_count must contain integers."
        ) from exc
    if len(yearly_totals) != len(yearly_rows):
        raise ValueError(
            f"{yearly_totals_path}: duplicate years found; chart generation stopped."
        )
    if set(yearly_totals) != set(EXPECTED_YEARS):
        raise ValueError(
            f"{yearly_totals_path}: yearly totals must cover 2011-2026."
        )

    for year, regular_count, merge_count in zip(
        years, regular_counts, merge_counts
    ):
        structure_total = regular_count + merge_count
        if structure_total != yearly_totals[year]:
            raise ValueError(
                f"{path}: {year} component total is {structure_total:,}, "
                f"but {yearly_totals_path} reports {yearly_totals[year]:,}. "
                "Chart generation stopped."
            )

    regular_total = sum(regular_counts)
    merge_total = sum(merge_counts)
    combined_total = regular_total + merge_total
    if regular_total != EXPECTED_REGULAR_TOTAL:
        raise ValueError(
            f"{path}: regular commit total is {regular_total:,}; "
            f"expected {EXPECTED_REGULAR_TOTAL:,}. Chart generation stopped."
        )
    if merge_total != EXPECTED_MERGE_TOTAL:
        raise ValueError(
            f"{path}: Merge Commit total is {merge_total:,}; "
            f"expected {EXPECTED_MERGE_TOTAL:,}. Chart generation stopped."
        )
    if combined_total != EXPECTED_TOTAL:
        raise ValueError(
            f"{path}: combined total is {combined_total:,}; "
            f"expected {EXPECTED_TOTAL:,}. Chart generation stopped."
        )

    return years, regular_counts, merge_counts


def select_chinese_font() -> str:
    for font_name in CHINESE_FONT_CANDIDATES:
        try:
            font_path = font_manager.findfont(
                font_name, fallback_to_default=False
            )
        except ValueError:
            continue
        if Path(font_path).is_file():
            return font_name

    raise RuntimeError(
        "No supported Chinese font was found. Install Microsoft YaHei, SimHei, "
        "or Microsoft JhengHei before generating the chart."
    )


def create_chart(
    years: list[int],
    regular_counts: list[int],
    merge_counts: list[int],
    font_name: str,
) -> None:
    plt.rcParams["font.family"] = font_name
    plt.rcParams["axes.unicode_minus"] = False

    totals = [
        regular_count + merge_count
        for regular_count, merge_count in zip(regular_counts, merge_counts)
    ]
    fig, ax = plt.subplots(figsize=(13, 7))
    fig.subplots_adjust(left=0.09, right=0.98, top=0.86, bottom=0.2)

    ax.bar(
        years,
        regular_counts,
        color="#3B6F8F",
        edgecolor="#284C62",
        linewidth=0.5,
        width=0.72,
        label="普通提交",
        zorder=3,
    )
    ax.bar(
        years,
        merge_counts,
        bottom=regular_counts,
        color="#D28B3C",
        edgecolor="#8C5A26",
        linewidth=0.5,
        width=0.72,
        label="Merge Commit",
        zorder=3,
    )

    for year, total in zip(years, totals):
        ax.annotate(
            f"{total:,}",
            (year, total),
            xytext=(0, 4),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=8,
        )

    ax.set_title(
        "Requests 项目年度提交结构（普通提交与 Merge Commit）",
        fontsize=16,
        pad=16,
    )
    ax.set_xlabel("年份", fontsize=12, labelpad=8)
    ax.set_ylabel("提交数量", fontsize=12, labelpad=8)
    ax.set_xticks(years)
    ax.set_xticklabels([str(year) for year in years], fontsize=9)
    ax.set_ylim(0, max(totals) * 1.16)
    ax.set_xlim(2010.4, 2026.6)
    ax.grid(axis="y", color="#D8DEE3", linewidth=0.7, zorder=0)
    ax.legend(frameon=False, loc="upper right", ncol=2, fontsize=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#89949C")
    ax.spines["bottom"].set_color("#89949C")

    fig.text(
        0.5,
        0.055,
        "注：2011 年为不完整年度（数据从 2011-02-13 开始）；"
        "2026 年为不完整年度（数据截至 2026-12-03）。",
        ha="center",
        va="center",
        fontsize=10,
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT_PATH, dpi=180, facecolor="white")
    plt.close(fig)


def main() -> None:
    years, regular_counts, merge_counts = load_yearly_structure(
        INPUT_PATH, YEARLY_TOTALS_PATH
    )
    font_name = select_chinese_font()
    create_chart(years, regular_counts, merge_counts, font_name)
    print(f"Input: {INPUT_PATH}")
    print(f"Cross-check: {YEARLY_TOTALS_PATH}")
    print(f"Years: {len(years)} ({years[0]}-{years[-1]})")
    print(
        f"Totals: regular {sum(regular_counts):,}; "
        f"Merge Commit {sum(merge_counts):,}; "
        f"combined {sum(regular_counts) + sum(merge_counts):,}"
    )
    print(f"Chinese font: {font_name}")
    print(f"Output: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
