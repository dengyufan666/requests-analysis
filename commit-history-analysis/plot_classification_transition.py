from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager


WORKSPACE = Path(__file__).resolve().parent
INPUT_PATH = WORKSPACE / "outputs" / "classification_transition_analysis.md"
OUTPUT_PATH = (
    WORKSPACE / "outputs" / "figures" / "classification_transition_heatmap.png"
)
EXPECTED_ROW_CATEGORIES = [
    "Bug Fix",
    "Feature",
    "Documentation",
    "Refactoring",
    "Dependency",
    "Test",
    "Other",
]
EXPECTED_COLUMN_CATEGORIES = [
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
]
EXPECTED_TOTAL = 4885
EXPECTED_V1_OTHER_TOTAL = 2943
EXPECTED_V2_OTHER_TOTAL = 2156
EXPECTED_CHANGES = 1351
EXPECTED_UNCHANGED = 3534
CHINESE_FONT_CANDIDATES = ("Microsoft YaHei", "SimHei", "Microsoft JhengHei")


def split_markdown_row(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def load_transition_matrix(
    path: Path,
) -> tuple[list[str], list[str], np.ndarray, list[int], list[int]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    try:
        section_start = lines.index("## 分类变化矩阵")
    except ValueError as exc:
        raise ValueError(
            f"{path}: missing the '## 分类变化矩阵' section; "
            "chart generation stopped."
        ) from exc

    table_lines: list[str] = []
    for line in lines[section_start + 1 :]:
        if line.strip().startswith("|"):
            table_lines.append(line.strip())
        elif table_lines:
            break
    if len(table_lines) < 3:
        raise ValueError(
            f"{path}: the complete transition matrix table was not found."
        )

    header = split_markdown_row(table_lines[0])
    if len(header) < 3 or header[0] != "V1 \\ V2" or header[-1] != "Row total":
        raise ValueError(
            f"{path}: unexpected transition matrix header: {header!r}."
        )
    column_categories = header[1:-1]
    if column_categories != EXPECTED_COLUMN_CATEGORIES:
        raise ValueError(
            f"{path}: unexpected v2 category columns: {column_categories!r}."
        )

    matrix_rows: list[list[int]] = []
    row_categories: list[str] = []
    reported_row_totals: list[int] = []
    reported_column_totals: list[int] | None = None
    for line in table_lines[2:]:
        cells = split_markdown_row(line)
        if len(cells) != len(header):
            raise ValueError(
                f"{path}: matrix row has {len(cells)} cells; "
                f"expected {len(header)}: {line}"
            )
        try:
            values = [int(value) for value in cells[1:]]
        except ValueError as exc:
            raise ValueError(
                f"{path}: matrix row contains a non-integer count: {line}"
            ) from exc

        if cells[0] == "Column total":
            reported_column_totals = values[:-1]
            if values[-1] != EXPECTED_TOTAL:
                raise ValueError(
                    f"{path}: reported grand total is {values[-1]:,}; "
                    f"expected {EXPECTED_TOTAL:,}."
                )
            continue

        row_categories.append(cells[0])
        matrix_rows.append(values[:-1])
        reported_row_totals.append(values[-1])

    if row_categories != EXPECTED_ROW_CATEGORIES:
        raise ValueError(
            f"{path}: unexpected or incomplete v1 category rows: "
            f"{row_categories!r}."
        )
    if reported_column_totals is None:
        raise ValueError(f"{path}: matrix column totals are missing.")

    matrix = np.asarray(matrix_rows, dtype=int)
    if matrix.shape != (
        len(EXPECTED_ROW_CATEGORIES),
        len(EXPECTED_COLUMN_CATEGORIES),
    ):
        raise ValueError(
            f"{path}: parsed matrix shape is {matrix.shape}; expected "
            f"{len(EXPECTED_ROW_CATEGORIES)}x{len(EXPECTED_COLUMN_CATEGORIES)}."
        )
    if np.any(matrix < 0):
        raise ValueError(f"{path}: matrix contains negative counts.")

    calculated_row_totals = matrix.sum(axis=1).tolist()
    if calculated_row_totals != reported_row_totals:
        raise ValueError(
            f"{path}: row totals do not match matrix cells: "
            f"calculated={calculated_row_totals}, "
            f"reported={reported_row_totals}."
        )
    calculated_column_totals = matrix.sum(axis=0).tolist()
    if calculated_column_totals != reported_column_totals:
        raise ValueError(
            f"{path}: column totals do not match matrix cells: "
            f"calculated={calculated_column_totals}, "
            f"reported={reported_column_totals}."
        )

    grand_total = int(matrix.sum())
    if grand_total != EXPECTED_TOTAL:
        raise ValueError(
            f"{path}: matrix total is {grand_total:,}; "
            f"expected {EXPECTED_TOTAL:,}."
        )
    v1_other_total = calculated_row_totals[row_categories.index("Other")]
    v2_other_total = calculated_column_totals[
        column_categories.index("Other")
    ]
    if v1_other_total != EXPECTED_V1_OTHER_TOTAL:
        raise ValueError(
            f"{path}: v1 Other row total is {v1_other_total:,}; "
            f"expected {EXPECTED_V1_OTHER_TOTAL:,}."
        )
    if v2_other_total != EXPECTED_V2_OTHER_TOTAL:
        raise ValueError(
            f"{path}: v2 Other column total is {v2_other_total:,}; "
            f"expected {EXPECTED_V2_OTHER_TOTAL:,}."
        )

    shared_categories = set(row_categories).intersection(column_categories)
    unchanged = sum(
        int(matrix[row_categories.index(category), column_categories.index(category)])
        for category in shared_categories
    )
    changes = grand_total - unchanged
    if unchanged != EXPECTED_UNCHANGED:
        raise ValueError(
            f"{path}: unchanged count is {unchanged:,}; "
            f"expected {EXPECTED_UNCHANGED:,}."
        )
    if changes != EXPECTED_CHANGES:
        raise ValueError(
            f"{path}: changed count is {changes:,}; "
            f"expected {EXPECTED_CHANGES:,}."
        )

    return (
        row_categories,
        column_categories,
        matrix,
        calculated_row_totals,
        calculated_column_totals,
    )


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
    row_categories: list[str],
    column_categories: list[str],
    matrix: np.ndarray,
    font_name: str,
) -> None:
    plt.rcParams["font.family"] = font_name
    plt.rcParams["axes.unicode_minus"] = False

    fig, ax = plt.subplots(figsize=(15, 8.5))
    fig.subplots_adjust(left=0.16, right=0.87, top=0.86, bottom=0.19)
    image = ax.imshow(matrix, cmap="Blues", aspect="auto", interpolation="nearest")

    ax.set_xticks(np.arange(len(column_categories)))
    ax.set_xticklabels(column_categories, rotation=0, ha="center", fontsize=9)
    ax.set_yticks(np.arange(len(row_categories)))
    ax.set_yticklabels(row_categories, fontsize=10)
    ax.set_xlabel("第二版分类", fontsize=12, labelpad=10)
    ax.set_ylabel("第一版分类", fontsize=12, labelpad=10)
    ax.set_title("Requests 项目提交分类优化变化矩阵", fontsize=16, pad=18)

    threshold = float(matrix.max()) * 0.55
    for row_index in range(matrix.shape[0]):
        for column_index in range(matrix.shape[1]):
            value = int(matrix[row_index, column_index])
            ax.text(
                column_index,
                row_index,
                f"{value:,}",
                ha="center",
                va="center",
                color="white" if value > threshold else "#1F2933",
                fontsize=8.5,
            )

    colorbar = fig.colorbar(image, ax=ax, fraction=0.035, pad=0.025)
    colorbar.set_label("提交数量", fontsize=10, labelpad=8)
    colorbar.ax.tick_params(labelsize=9)
    ax.set_xticks(np.arange(-0.5, len(column_categories), 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(row_categories), 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.2)
    ax.tick_params(which="minor", bottom=False, left=False)
    ax.tick_params(axis="x", pad=8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.text(
        0.5,
        0.055,
        "注：仅统计 4,885 条普通提交，不含 Merge Commit；"
        "对角线单元格表示分类保持不变。",
        ha="center",
        va="center",
        fontsize=10,
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT_PATH, dpi=180, facecolor="white")
    plt.close(fig)


def main() -> None:
    (
        row_categories,
        column_categories,
        matrix,
        row_totals,
        column_totals,
    ) = load_transition_matrix(INPUT_PATH)
    font_name = select_chinese_font()
    create_chart(row_categories, column_categories, matrix, font_name)

    unchanged = sum(
        int(matrix[row_categories.index(category), column_categories.index(category)])
        for category in set(row_categories).intersection(column_categories)
    )
    print(f"Input: {INPUT_PATH}")
    print(f"Matrix dimensions: {matrix.shape[0]} x {matrix.shape[1]}")
    print(f"Cell total: {int(matrix.sum()):,}")
    print(f"V1 Other row total: {row_totals[row_categories.index('Other')]:,}")
    print(
        f"V2 Other column total: "
        f"{column_totals[column_categories.index('Other')]:,}"
    )
    print(f"Changed: {int(matrix.sum()) - unchanged:,}; unchanged: {unchanged:,}")
    print(f"Chinese font: {font_name}")
    print(f"Output: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
