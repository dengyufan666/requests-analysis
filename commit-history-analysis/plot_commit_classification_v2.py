import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib import font_manager


WORKSPACE = Path(__file__).resolve().parent
INPUT_PATH = WORKSPACE / "outputs" / "classification_comparison.csv"
OUTPUT_PATH = WORKSPACE / "outputs" / "figures" / "commit_classification_v2.png"
EXPECTED_CATEGORIES = {
    "Bug Fix",
    "Feature",
    "Documentation",
    "Refactoring",
    "Dependency",
    "Test",
    "Release",
    "Maintenance",
    "CI/CD",
    "Compatibility",
    "Other",
}
EXPECTED_SCOPE = "Regular commits (content only)"
EXPECTED_DENOMINATOR = 4885
EXPECTED_TOTAL = 4885
EXPECTED_OTHER_COUNT = 2156
EXPECTED_OTHER_PERCENTAGE = 44.14
PERCENTAGE_SUM_TOLERANCE = 0.05
CHINESE_FONT_CANDIDATES = ("Microsoft YaHei", "SimHei", "Microsoft JhengHei")


def load_v2_regular_categories(
    path: Path,
) -> list[tuple[str, int, float]]:
    required_fields = {
        "classification_version",
        "scope",
        "category",
        "commit_count",
        "denominator",
        "percentage",
    }
    with path.open("r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        missing_fields = required_fields.difference(reader.fieldnames or [])
        if missing_fields:
            raise ValueError(
                f"{path}: missing required columns: {', '.join(sorted(missing_fields))}"
            )
        rows = list(reader)

    selected_rows = [
        row
        for row in rows
        if row["classification_version"] == "v2"
        and row["scope"] == EXPECTED_SCOPE
    ]
    if len(selected_rows) != len(EXPECTED_CATEGORIES):
        raise ValueError(
            f"{path}: found {len(selected_rows)} v2 regular-content rows; "
            f"expected {len(EXPECTED_CATEGORIES)}. Chart generation stopped."
        )

    categories: list[tuple[str, int, float]] = []
    seen_categories: set[str] = set()
    for row in selected_rows:
        category = row["category"]
        if category in seen_categories:
            raise ValueError(
                f"{path}: duplicate v2 regular-content category {category!r}."
            )
        seen_categories.add(category)
        try:
            count = int(row["commit_count"])
            denominator = int(row["denominator"])
            percentage = float(row["percentage"].rstrip("%"))
        except (AttributeError, TypeError, ValueError) as exc:
            raise ValueError(
                f"{path}: invalid count, denominator, or percentage "
                f"for category {category!r}."
            ) from exc
        if count < 0:
            raise ValueError(
                f"{path}: category {category!r} has a negative commit_count."
            )
        if denominator != EXPECTED_DENOMINATOR:
            raise ValueError(
                f"{path}: category {category!r} uses denominator {denominator}; "
                f"expected {EXPECTED_DENOMINATOR}. Chart generation stopped."
            )
        categories.append((category, count, percentage))

    if seen_categories != EXPECTED_CATEGORIES:
        missing = sorted(EXPECTED_CATEGORIES - seen_categories)
        unexpected = sorted(seen_categories - EXPECTED_CATEGORIES)
        raise ValueError(
            f"{path}: v2 regular-content category mismatch; "
            f"missing={missing}, unexpected={unexpected}. "
            "Chart generation stopped."
        )

    total = sum(count for _, count, _ in categories)
    if total != EXPECTED_TOTAL:
        raise ValueError(
            f"{path}: v2 regular-content total is {total:,}; "
            f"expected {EXPECTED_TOTAL:,}. Chart generation stopped."
        )

    percentage_total = sum(percentage for _, _, percentage in categories)
    if abs(percentage_total - 100.0) > PERCENTAGE_SUM_TOLERANCE:
        raise ValueError(
            f"{path}: v2 regular-content percentages sum to "
            f"{percentage_total:.2f}%; expected approximately 100%. "
            "Chart generation stopped."
        )

    other_rows = [
        (count, percentage)
        for category, count, percentage in categories
        if category == "Other"
    ]
    if other_rows != [(EXPECTED_OTHER_COUNT, EXPECTED_OTHER_PERCENTAGE)]:
        raise ValueError(
            f"{path}: Other is {other_rows}; expected "
            f"{EXPECTED_OTHER_COUNT} commits ({EXPECTED_OTHER_PERCENTAGE:.2f}%). "
            "Chart generation stopped."
        )

    categories.sort(key=lambda item: (-item[1], item[0]))
    return categories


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
    categories: list[tuple[str, int, float]], font_name: str
) -> None:
    plt.rcParams["font.family"] = font_name
    plt.rcParams["axes.unicode_minus"] = False

    labels = [category for category, _, _ in categories]
    counts = [count for _, count, _ in categories]

    fig, ax = plt.subplots(figsize=(12, 8))
    fig.subplots_adjust(left=0.2, right=0.95, top=0.89, bottom=0.17)
    bars = ax.barh(
        labels,
        counts,
        color="#3B6F8F",
        edgecolor="#284C62",
        linewidth=0.6,
        height=0.68,
        zorder=3,
    )
    ax.invert_yaxis()

    for bar, count in zip(bars, counts):
        ax.annotate(
            f"{count:,}",
            (bar.get_width(), bar.get_y() + bar.get_height() / 2),
            xytext=(6, 0),
            textcoords="offset points",
            ha="left",
            va="center",
            fontsize=9,
        )

    ax.set_title(
        "Requests 项目普通提交内容分类分布（第二版）",
        fontsize=16,
        pad=16,
    )
    ax.set_xlabel("提交数量", fontsize=12, labelpad=8)
    ax.set_ylabel("提交类型", fontsize=12, labelpad=8)
    ax.tick_params(axis="y", labelsize=10, pad=7)
    ax.tick_params(axis="x", labelsize=9)
    ax.set_xlim(0, max(counts) * 1.16)
    ax.grid(axis="x", color="#D8DEE3", linewidth=0.7, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#89949C")
    ax.spines["bottom"].set_color("#89949C")

    fig.text(
        0.5,
        0.055,
        "统计范围：4,885 条普通提交，不含 Merge Commit",
        ha="center",
        va="center",
        fontsize=10,
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT_PATH, dpi=180, facecolor="white")
    plt.close(fig)


def main() -> None:
    categories = load_v2_regular_categories(INPUT_PATH)
    font_name = select_chinese_font()
    create_chart(categories, font_name)

    print(f"Input: {INPUT_PATH}")
    print(
        "Filter: classification_version == 'v2' and "
        f"scope == {EXPECTED_SCOPE!r}"
    )
    print(f"Categories: {len(categories)}; total commits: {sum(c for _, c, _ in categories):,}")
    print(f"Percentage total: {sum(p for _, _, p in categories):.2f}%")
    print("Category counts (descending):")
    for category, count, percentage in categories:
        print(f"{category}: {count:,} ({percentage:.2f}%)")
    print(f"Chinese font: {font_name}")
    print(f"Output: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
