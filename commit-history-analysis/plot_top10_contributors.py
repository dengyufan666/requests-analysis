import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib import font_manager


WORKSPACE = Path(__file__).resolve().parent
INPUT_PATH = WORKSPACE / "contributors.csv"
OUTPUT_PATH = WORKSPACE / "outputs" / "figures" / "top10_contributors.png"
EXPECTED_IDENTITY_COUNT = 803
EXPECTED_TOTAL = 6497
EXPECTED_TOP10_TOTAL = 4665
CHINESE_FONT_CANDIDATES = ("Microsoft YaHei", "SimHei", "Microsoft JhengHei")


def load_top_contributors(
    path: Path,
) -> tuple[list[dict[str, str | int]], int]:
    with path.open("r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        required_fields = {"author_name", "author_email", "commit_count"}
        missing_fields = required_fields.difference(reader.fieldnames or [])
        if missing_fields:
            raise ValueError(
                f"{path}: missing required columns: {', '.join(sorted(missing_fields))}"
            )
        rows = list(reader)

    if len(rows) != EXPECTED_IDENTITY_COUNT:
        raise ValueError(
            f"{path}: found {len(rows)} author identities; "
            f"expected {EXPECTED_IDENTITY_COUNT}. Chart generation stopped."
        )

    contributors: list[dict[str, str | int]] = []
    seen_emails: set[str] = set()
    for row_number, row in enumerate(rows, start=2):
        name = (row["author_name"] or "").strip()
        email = (row["author_email"] or "").strip()
        try:
            commit_count = int(row["commit_count"])
        except (TypeError, ValueError) as exc:
            raise ValueError(
                f"{path}: row {row_number} has an invalid commit_count."
            ) from exc

        if not name or not email:
            raise ValueError(
                f"{path}: row {row_number} is missing author_name or author_email."
            )
        if email in seen_emails:
            raise ValueError(
                f"{path}: duplicate author_email {email!r}; "
                "chart generation stopped."
            )
        if commit_count < 0:
            raise ValueError(
                f"{path}: row {row_number} has a negative commit_count."
            )

        seen_emails.add(email)
        contributors.append(
            {
                "author_name": name,
                "author_email": email,
                "commit_count": commit_count,
            }
        )

    total = sum(int(row["commit_count"]) for row in contributors)
    if total != EXPECTED_TOTAL:
        raise ValueError(
            f"{path}: commit_count total is {total:,}; "
            f"expected {EXPECTED_TOTAL:,}. Chart generation stopped."
        )

    contributors.sort(
        key=lambda row: (
            -int(row["commit_count"]),
            str(row["author_email"]).casefold(),
        )
    )
    top_ten = contributors[:10]
    top_ten_emails = {str(row["author_email"]) for row in top_ten}
    if len(top_ten) != 10 or len(top_ten_emails) != 10:
        raise ValueError(
            f"{path}: Top 10 contains fewer than 10 distinct email identities."
        )

    top_ten_total = sum(int(row["commit_count"]) for row in top_ten)
    if top_ten_total != EXPECTED_TOP10_TOTAL:
        raise ValueError(
            f"{path}: Top 10 total is {top_ten_total:,}; "
            f"expected {EXPECTED_TOP10_TOTAL:,}. Chart generation stopped."
        )

    return top_ten, total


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
    contributors: list[dict[str, str | int]], font_name: str
) -> None:
    plt.rcParams["font.family"] = font_name
    plt.rcParams["axes.unicode_minus"] = False

    labels = [
        f"{row['author_name']}\n{row['author_email']}" for row in contributors
    ]
    counts = [int(row["commit_count"]) for row in contributors]

    fig, ax = plt.subplots(figsize=(14, 8))
    fig.subplots_adjust(left=0.36, right=0.94, top=0.89, bottom=0.12)
    bars = ax.barh(
        labels,
        counts,
        color="#3B6F8F",
        edgecolor="#284C62",
        linewidth=0.6,
        height=0.66,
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

    ax.set_title("Requests 项目 Top 10 开发者提交数量", fontsize=16, pad=16)
    ax.set_xlabel("提交数量", fontsize=12, labelpad=8)
    ax.set_ylabel("作者身份（姓名 / 邮箱）", fontsize=12, labelpad=10)
    ax.tick_params(axis="y", labelsize=9, pad=8)
    ax.tick_params(axis="x", labelsize=9)
    ax.set_xlim(0, max(counts) * 1.16)
    ax.grid(axis="x", color="#D8DEE3", linewidth=0.7, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#89949C")
    ax.spines["bottom"].set_color("#89949C")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT_PATH, dpi=180, facecolor="white")
    plt.close(fig)


def main() -> None:
    top_ten, total = load_top_contributors(INPUT_PATH)
    font_name = select_chinese_font()
    create_chart(top_ten, font_name)

    print(f"Input: {INPUT_PATH}")
    print(f"Author identities: {EXPECTED_IDENTITY_COUNT}; total commits: {total:,}")
    print(f"Top 10 total: {sum(int(row['commit_count']) for row in top_ten):,}")
    print("Top 10 contributors (sorted by commit_count descending):")
    for rank, row in enumerate(top_ten, start=1):
        print(
            f"{rank:>2}. {row['author_name']} <{row['author_email']}>: "
            f"{int(row['commit_count']):,}"
        )
    print(f"Chinese font: {font_name}")
    print(f"Output: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
