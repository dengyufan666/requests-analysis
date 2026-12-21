# 历史提交分析图表准备检查

本文件记录图表所需数据与展示约束；本次仅检查，没有生成图表，也没有修改现有 CSV、分类程序、报告正文或 `requests-source`。

项目根目录绝对路径：`C:\Users\15369\Desktop\Requests-Analysis\commit-history-analysis`。下表路径均相对于该目录。

## 1. 数据文件检查

CSV 文件以文本形式存储字段值。下表中的“数据类型”说明其语义类型和建议读取类型：计数、年份读取为整数；比例字段保留百分号文本或转换为数值；哈希、日期、姓名和类别按文本读取。

| 文件 | 实际路径 | 数据行数（不含表头） | 字段与语义类型 |
|---|---|---:|---|
| `yearly_commits.csv` | `commit-history-analysis\yearly_commits.csv` | 16 | `year`：年份整数；`commit_count`：整数 |
| `monthly_commits.csv` | `commit-history-analysis\monthly_commits.csv` | 185 | `year_month`：`YYYY-MM` 文本；`commit_count`：整数 |
| `contributors.csv` | `commit-history-analysis\contributors.csv` | 803 | `author_name`、`author_email`、`author_name_variants`、`identity_key`、`email_status`：文本；`commit_count`：整数 |
| `commit_structure.csv` | `commit-history-analysis\commit_structure.csv` | 2 | `commit_type`：类别文本；`commit_count`：整数；`percentage`：带 `%` 的比例文本 |
| `yearly_commit_structure.csv` | `commit-history-analysis\yearly_commit_structure.csv` | 16 | `year`、`regular_commit_count`、`merge_commit_count`：整数 |
| `outputs\commit_classification_v2.csv` | `commit-history-analysis\outputs\commit_classification_v2.csv` | 6,497 | `commit_hash`：完整哈希文本；`author_name`、`committer_date`、`original_commit_type`、`new_commit_type`、`matched_categories`、`original_matched_categories`：文本；`is_merge_commit`：`true`/`false` 文本布尔值 |
| `outputs\classification_transition_analysis.md` | `commit-history-analysis\outputs\classification_transition_analysis.md` | 不适用（Markdown 报告） | “分类变化矩阵”中的行是 7 个第一版类别，列是 11 个第二版内容类别，单元格为转换数量；矩阵限定为 4,885 条普通提交 |
| `outputs\classification_comparison.csv`（图表建议所需） | `commit-history-analysis\outputs\classification_comparison.csv` | 20 | `classification_version`、`scope`、`category`、`percentage`：文本；`commit_count`、`denominator`：整数 |

上述 CSV 路径和字段名均按当前文件实测。所有文件均存在。`monthly_commits.csv` 只列有提交的月份；作连续时间轴时，可在图表准备层补出缺失月份并以 0 显示，不应改写原始 CSV。

## 2. 图表建议、数据字段与报告位置

| 图表 | 数据文件与字段 | 建议图表类型 | 建议插入位置 |
|---|---|---|---|
| 年度提交数量 | `yearly_commits.csv`：`year`、`commit_count` | 柱状图；如强调变化趋势可用折线图 | `history_analysis_section.md` 的 **3.1 年度提交数量与趋势**，年度统计表之后、月度高峰表之前 |
| 月度提交趋势 | `monthly_commits.csv`：`year_month`、`commit_count` | 按年月排序的折线图；时间轴补齐无提交月份时仅在绘图层填 0 | **3.1** 的月度高峰表之后 |
| Top 10 开发者邮箱身份 | `contributors.csv`：`author_name`、`author_email`、`commit_count`；先取按 `commit_count` 降序排列的前 10 行 | 横向条形图；标签同时显示作者名称和邮箱身份，必要时缩短邮箱显示但保留可辨识性 | **3.2 开发者贡献分布**，Top 10 表格之后 |
| 总体普通 / Merge 结构 | `commit_structure.csv`：`commit_type`、`commit_count`、`percentage` | 二分类条形图或环形图；须明确比例分母为全部 6,497 条提交 | **3.3 Merge Commit 与普通提交**，总体比例说明之后 |
| 年度普通 / Merge 结构 | `yearly_commit_structure.csv`：`year`、`regular_commit_count`、`merge_commit_count` | 按年份堆叠柱状图；若显示比例，每年以该年的普通提交与 Merge Commit 合计为分母 | **3.3** 的年度结构表之后 |
| 第二版内容类别分布 | `classification_comparison.csv`：筛选 `classification_version=v2`、`scope=Regular commits (content only)`，使用 `category`、`commit_count`、`percentage`；`denominator` 应为 4,885 | 按数量降序的横向条形图 | **3.4 第二版普通提交内容类型**，类别统计表之后 |
| 新旧分类变化矩阵 | `classification_transition_analysis.md`：“分类变化矩阵”表；行对应第一版类别，列对应第二版类别，颜色值取矩阵计数 | 热力图（heatmap），显示类别名及数量或提供色阶图例 | **4.3 新旧分类变化矩阵与 Other 变化**，矩阵说明之后、Other 转换细表之前 |

## 3. 绘图口径检查

- **不完整年度：**年度表中的 2011 年从 2 月 13 日开始，2026 年数据截至 12 月 3 日。年度图应将这两年标为不完整年度；不要将其与完整年度作未经说明的总量比较。
- **开发者身份：**Top 10 依据 `author_email` 分组。相同 `author_name` 对应的不同邮箱是不同身份，不能仅按姓名合并。当前 Top 10 中 Kenneth Reitz 和 Ian Cordasco 均各有两个邮箱身份。
- **提交结构：**普通提交和 Merge Commit 应以不同颜色或系列展示。`commit_structure.csv` 的总体比例以 6,497 为分母；年度结构图每年的比例以当年合计为分母。
- **第二版内容分类：**`commit_classification_v2.csv` 有 6,497 行，其中 1,612 行是 Merge Commit。若直接从该文件绘制内容类型图，必须先筛选 `is_merge_commit=false`；最终普通提交分类分母为 **4,885**。更直接的汇总来源是 `classification_comparison.csv` 中指定的 v2 内容行。
- **分类变化矩阵：**矩阵只适用于普通提交，共 **4,885** 条；不得将 Merge Commit 加入矩阵或把 Merge Commit 当作内容类别。
- **百分比：**图中每个百分比必须标明分母。贡献者百分比如需展示，以全部 6,497 条提交为分母；普通提交分类以 4,885 为分母。

## 4. 本次范围

- 检查了 6 个 CSV 的实际存在性、路径、字段、行数和字段语义类型。
- 对分类变化矩阵确认了普通提交范围及 4,885 条总数口径。
- 核对了报告正文的图表建议和建议插入章节。
- 未创建图表，未编辑现有统计 CSV、分类程序或报告正文。