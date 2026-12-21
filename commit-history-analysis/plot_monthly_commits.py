import csv
from datetime import date, datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib import font_manager


WORKSPACE = Path(__file__).resolve().parent
INPUT_PATH = WORKSPACE / "monthly_commits.csv"
OUTPUT_PATH = WORKSPACE / "outputs" / "figures" / "monthly_commits.png"
EXPECTED_TOTAL = 6497
CHINESE_FONT_CANDIDATES = ("Microsoft YaHei", "SimHei", "Microsoft JhengHei")


def load_monthly_counts(
    path: Path,
) -> tuple[list[date], list[int], int, int]:
    with path.open("r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        required_fields = {"year_month", "commit_count"}
        missing_fields = required_fields.difference(reader.fieldnames or [])
        if missing_fields:
            raise ValueError(
                f"{path}: missing required columns: {', '.join(sorted(missing_fields))}"
            )
        rows = list(reader)

    if not rows:
        raise ValueError(f"{path}: no monthly commit rows found.")

    counts_by_month: dict[date, int] = {}
    for row_number, row in enumerate(rows, start=2):
        try:
            parsed_month = datetime.strptime(row["year_month"], "%Y-%m").date()
            month = date(parsed_month.year, parsed_month.month, 1)
            count = int(row["commit_count"])
        except (TypeError, ValueError) as exc:
            raise ValueError(
                f"{path}: row {row_number} has invalid year_month or commit_count."
            ) from exc
        if month.strftime("%Y-%m") != row["year_month"]:
            raise ValueError(
                f"{path}: row {row_number} year_month must use YYYY-MM format."
            )

        if count < 0:
            raise ValueError(f"{path}: row {row_number} has a negative commit_count.")
        if month in counts_by_month:
            raise ValueError(f"{path}: duplicate month {row['year_month']!r}.")
        counts_by_month[month] = count

    original_total = sum(counts_by_month.values())
    if original_total != EXPECTED_TOTAL:
        raise ValueError(
            f"{path}: original commit_count total is {original_total:,}; "
            f"expected {EXPECTED_TOTAL:,}. Chart generation stopped."
        )

    first_month = min(counts_by_month)
    last_month = max(counts_by_month)
    months = []
    counts = []
    current = first_month
    while current <= last_month:
        months.append(current)
        counts.append(counts_by_month.get(current, 0))
        if current.month == 12:
            current = date(current.year + 1, 1, 1)
        else:
            current = date(current.year, current.month + 1, 1)

    if len(months) != (
        (last_month.year - first_month.year) * 12
        + last_month.month
        - first_month.month
        + 1
    ):
        raise ValueError("Filled monthly dates are not continuous.")

    filled_total = sum(counts)
    if filled_total != EXPECTED_TOTAL:
        raise ValueError(
            f"Filled monthly commit_count total is {filled_total:,}; "
            f"expected {EXPECTED_TOTAL:,}. Chart generation stopped."
        )

    return months, counts, len(counts_by_month), original_total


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


def create_chart(months: list[date], counts: list[int], font_name: str) -> None:
    plt.rcParams["font.family"] = font_name
    plt.rcParams["axes.unicode_minus"] = False

    fig, ax = plt.subplots(figsize=(13, 7))
    fig.subplots_adjust(left=0.09, right=0.98, top=0.88, bottom=0.18)
    ax.plot(
        months,
        counts,
        color="#356F8F",
        linewidth=1.25,
        marker="o",
        markersize=2.6,
        markerfacecolor="#356F8F",
        markeredgewidth=0,
        zorder=3,
    )

    ax.set_title("Requests 项目月度提交数量变化趋势", fontsize=16, pad=16)
    ax.set_xlabel("月份", fontsize=12, labelpad=8)
    ax.set_ylabel("提交数量", fontsize=12, labelpad=8)
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.set_xlim(months[0], months[-1])
    ax.set_ylim(bottom=0)
    ax.grid(axis="y", color="#D8DEE3", linewidth=0.7, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#89949C")
    ax.spines["bottom"].set_color("#89949C")

    fig.text(
        0.5,
        0.055,
        "注：CSV 未列出的月份已在绘图数据中补为 0；原始 CSV 未修改。",
        ha="center",
        va="center",
        fontsize=10,
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT_PATH, dpi=180, facecolor="white")
    plt.close(fig)


def main() -> None:
    months, counts, original_month_count, original_total = load_monthly_counts(
        INPUT_PATH
    )
    font_name = select_chinese_font()
    create_chart(months, counts, font_name)
    print(f"Input: {INPUT_PATH}")
    print(
        f"Month range: {months[0]:%Y-%m} to {months[-1]:%Y-%m}"
    )
    print(
        f"Months: {original_month_count} original; {len(months)} after filling."
    )
    print(f"Commit totals: original {original_total:,}; filled {sum(counts):,}.")
    print(f"Chinese font: {font_name}")
    print(f"Output: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
