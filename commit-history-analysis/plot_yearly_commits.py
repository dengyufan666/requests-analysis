import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib import font_manager


WORKSPACE = Path(__file__).resolve().parent
INPUT_PATH = WORKSPACE / "yearly_commits.csv"
OUTPUT_PATH = WORKSPACE / "outputs" / "figures" / "yearly_commits.png"
EXPECTED_TOTAL = 6497
EXPECTED_YEARS = list(range(2011, 2027))
CHINESE_FONT_CANDIDATES = ("Microsoft YaHei", "SimHei", "Microsoft JhengHei")


def load_yearly_counts(path: Path) -> tuple[list[int], list[int]]:
    with path.open("r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        required_fields = {"year", "commit_count"}
        missing_fields = required_fields.difference(reader.fieldnames or [])
        if missing_fields:
            raise ValueError(
                f"{path}: missing required columns: {', '.join(sorted(missing_fields))}"
            )

        rows = list(reader)

    if not rows:
        raise ValueError(f"{path}: no yearly commit rows found.")

    try:
        years = [int(row["year"]) for row in rows]
        counts = [int(row["commit_count"]) for row in rows]
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{path}: year and commit_count must contain integers.") from exc

    if years != sorted(years):
        raise ValueError(f"{path}: years must be in ascending order.")
    if years != EXPECTED_YEARS:
        raise ValueError(
            f"{path}: expected years 2011-2026, found "
            f"{years[0]}-{years[-1]} with {len(years)} rows."
        )
    if any(count < 0 for count in counts):
        raise ValueError(f"{path}: commit_count values cannot be negative.")

    total = sum(counts)
    if total != EXPECTED_TOTAL:
        raise ValueError(
            f"{path}: commit_count total is {total:,}; expected {EXPECTED_TOTAL:,}. "
            "Chart generation stopped."
        )

    return years, counts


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


def create_chart(years: list[int], counts: list[int], font_name: str) -> None:
    plt.rcParams["font.family"] = font_name
    plt.rcParams["axes.unicode_minus"] = False

    fig, ax = plt.subplots(figsize=(13, 7))
    fig.subplots_adjust(left=0.09, right=0.98, top=0.88, bottom=0.18)

    colors = [
        "#B77A2E" if year in {2011, 2026} else "#3B6F8F"
        for year in years
    ]
    bars = ax.bar(
        years,
        counts,
        color=colors,
        edgecolor="#284C62",
        linewidth=0.6,
        width=0.72,
        zorder=3,
    )

    for bar, count in zip(bars, counts):
        ax.annotate(
            f"{count:,}",
            (bar.get_x() + bar.get_width() / 2, bar.get_height()),
            xytext=(0, 4),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=8.5,
        )

    ax.set_title(
        "Requests 项目年度提交数量分布（2011—2026）",
        fontsize=16,
        pad=16,
    )
    ax.set_xlabel("年份", fontsize=12, labelpad=8)
    ax.set_ylabel("提交数量", fontsize=12, labelpad=8)
    ax.set_xticks(years)
    ax.set_xticklabels([str(year) for year in years], fontsize=9)
    ax.set_ylim(0, max(counts) * 1.18)
    ax.set_xlim(2010.4, 2026.6)
    ax.grid(axis="y", color="#D8DEE3", linewidth=0.7, zorder=0)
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
    years, counts = load_yearly_counts(INPUT_PATH)
    font_name = select_chinese_font()
    create_chart(years, counts, font_name)
    print(f"Input: {INPUT_PATH}")
    print(f"Rows: {len(years)}; total commits: {sum(counts):,}")
    print(f"Chinese font: {font_name}")
    print(f"Output: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
