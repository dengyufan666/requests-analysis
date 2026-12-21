# 分类变化矩阵独立数据验证

## 方法与数据结构

本报告直接读取第一版 `commits.csv` 与第二版 `outputs/commit_classification_v2.csv`，以完整 `commit_hash` 精确匹配；矩阵数值从匹配记录逐条计数生成。Markdown 矩阵仅用于最后逐格对照，未作为重建矩阵的数据来源。

| 文件 | 记录数 | 关键字段 |
|---|---:|---|
| `commits.csv` | 6,497 | `commit_hash`, `commit_type`, `is_merge_commit` |
| `outputs/commit_classification_v2.csv` | 6,497 | `commit_hash`, `new_commit_type`, `is_merge_commit` |

完整哈希字段为两份 CSV 的 `commit_hash`。第一版分类字段为 `commit_type`；第二版分类字段为 `new_commit_type`；两版均以 `is_merge_commit` 标识 Merge Commit。

## 哈希与匹配检查

| 检查项 | 第一版 | 第二版 |
|---|---:|---:|
| 记录数 | 6,497 | 6,497 |
| 缺失哈希记录 | 0 | 0 |
| 唯一哈希数 | 6,497 | 6,497 |
| 重复哈希值个数 | 0 | 0 |
| 非 40 位十六进制哈希个数 | 0 | 0 |
| 仅存在于该版本的哈希数 | 0 | 0 |
| 精确匹配且两边唯一的哈希数 | 6,497 | 6,497 |

- V1 独有哈希：无
- V2 独有哈希：无
- 缺失哈希记录：V1 0，V2 0。
- 重复哈希值：V1 无；V2 无。
- Merge 标识解析错误记录数：0；两版 Merge 标识不一致的匹配哈希数：0。
- 同一完整哈希下第一版 `commit_type` 与第二版 `original_commit_type` 不一致数：0。

## 独立重建的完整分类变化矩阵

行是第一版分类，列是第二版分类。只纳入完整哈希唯一匹配且两版均标记为非 Merge 的记录；所有指定类别均显式保留，包括零值单元格。

| V1 \\ V2 | Bug Fix | Feature | Documentation | Refactoring | Dependency | Test | Release | Maintenance | CI/CD | Compatibility | Other | Row total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Bug Fix | 471 | 0 | 90 | 0 | 3 | 71 | 0 | 0 | 6 | 7 | 0 | 648 |
| Feature | 0 | 214 | 125 | 2 | 6 | 126 | 6 | 9 | 10 | 18 | 27 | 543 |
| Documentation | 0 | 0 | 417 | 0 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 423 |
| Refactoring | 0 | 0 | 4 | 64 | 0 | 6 | 0 | 0 | 2 | 0 | 0 | 76 |
| Dependency | 0 | 0 | 0 | 0 | 32 | 0 | 0 | 0 | 1 | 1 | 3 | 37 |
| Test | 0 | 0 | 1 | 0 | 4 | 210 | 0 | 0 | 0 | 0 | 0 | 215 |
| Other | 2 | 9 | 255 | 38 | 129 | 6 | 189 | 84 | 49 | 56 | 2126 | 2943 |
| Column total | 473 | 223 | 892 | 104 | 180 | 419 | 195 | 93 | 68 | 82 | 2156 | 4885 |

## 与 Markdown 原矩阵逐格比对（全部 77 格）

每格的独立计数均来自 CSV 精确哈希匹配结果；“报告值”仅从原 Markdown 完整矩阵表读取。

| 第一版分类 | 第二版分类 | CSV 独立计数 | Markdown 报告值 | 结果 |
|---|---|---:|---:|---|
| Bug Fix | Bug Fix | 471 | 471 | 一致 |
| Bug Fix | Feature | 0 | 0 | 一致 |
| Bug Fix | Documentation | 90 | 90 | 一致 |
| Bug Fix | Refactoring | 0 | 0 | 一致 |
| Bug Fix | Dependency | 3 | 3 | 一致 |
| Bug Fix | Test | 71 | 71 | 一致 |
| Bug Fix | Release | 0 | 0 | 一致 |
| Bug Fix | Maintenance | 0 | 0 | 一致 |
| Bug Fix | CI/CD | 6 | 6 | 一致 |
| Bug Fix | Compatibility | 7 | 7 | 一致 |
| Bug Fix | Other | 0 | 0 | 一致 |
| Feature | Bug Fix | 0 | 0 | 一致 |
| Feature | Feature | 214 | 214 | 一致 |
| Feature | Documentation | 125 | 125 | 一致 |
| Feature | Refactoring | 2 | 2 | 一致 |
| Feature | Dependency | 6 | 6 | 一致 |
| Feature | Test | 126 | 126 | 一致 |
| Feature | Release | 6 | 6 | 一致 |
| Feature | Maintenance | 9 | 9 | 一致 |
| Feature | CI/CD | 10 | 10 | 一致 |
| Feature | Compatibility | 18 | 18 | 一致 |
| Feature | Other | 27 | 27 | 一致 |
| Documentation | Bug Fix | 0 | 0 | 一致 |
| Documentation | Feature | 0 | 0 | 一致 |
| Documentation | Documentation | 417 | 417 | 一致 |
| Documentation | Refactoring | 0 | 0 | 一致 |
| Documentation | Dependency | 6 | 6 | 一致 |
| Documentation | Test | 0 | 0 | 一致 |
| Documentation | Release | 0 | 0 | 一致 |
| Documentation | Maintenance | 0 | 0 | 一致 |
| Documentation | CI/CD | 0 | 0 | 一致 |
| Documentation | Compatibility | 0 | 0 | 一致 |
| Documentation | Other | 0 | 0 | 一致 |
| Refactoring | Bug Fix | 0 | 0 | 一致 |
| Refactoring | Feature | 0 | 0 | 一致 |
| Refactoring | Documentation | 4 | 4 | 一致 |
| Refactoring | Refactoring | 64 | 64 | 一致 |
| Refactoring | Dependency | 0 | 0 | 一致 |
| Refactoring | Test | 6 | 6 | 一致 |
| Refactoring | Release | 0 | 0 | 一致 |
| Refactoring | Maintenance | 0 | 0 | 一致 |
| Refactoring | CI/CD | 2 | 2 | 一致 |
| Refactoring | Compatibility | 0 | 0 | 一致 |
| Refactoring | Other | 0 | 0 | 一致 |
| Dependency | Bug Fix | 0 | 0 | 一致 |
| Dependency | Feature | 0 | 0 | 一致 |
| Dependency | Documentation | 0 | 0 | 一致 |
| Dependency | Refactoring | 0 | 0 | 一致 |
| Dependency | Dependency | 32 | 32 | 一致 |
| Dependency | Test | 0 | 0 | 一致 |
| Dependency | Release | 0 | 0 | 一致 |
| Dependency | Maintenance | 0 | 0 | 一致 |
| Dependency | CI/CD | 1 | 1 | 一致 |
| Dependency | Compatibility | 1 | 1 | 一致 |
| Dependency | Other | 3 | 3 | 一致 |
| Test | Bug Fix | 0 | 0 | 一致 |
| Test | Feature | 0 | 0 | 一致 |
| Test | Documentation | 1 | 1 | 一致 |
| Test | Refactoring | 0 | 0 | 一致 |
| Test | Dependency | 4 | 4 | 一致 |
| Test | Test | 210 | 210 | 一致 |
| Test | Release | 0 | 0 | 一致 |
| Test | Maintenance | 0 | 0 | 一致 |
| Test | CI/CD | 0 | 0 | 一致 |
| Test | Compatibility | 0 | 0 | 一致 |
| Test | Other | 0 | 0 | 一致 |
| Other | Bug Fix | 2 | 2 | 一致 |
| Other | Feature | 9 | 9 | 一致 |
| Other | Documentation | 255 | 255 | 一致 |
| Other | Refactoring | 38 | 38 | 一致 |
| Other | Dependency | 129 | 129 | 一致 |
| Other | Test | 6 | 6 | 一致 |
| Other | Release | 189 | 189 | 一致 |
| Other | Maintenance | 84 | 84 | 一致 |
| Other | CI/CD | 49 | 49 | 一致 |
| Other | Compatibility | 56 | 56 | 一致 |
| Other | Other | 2126 | 2126 | 一致 |

## 行合计与列合计校验

### 第一版普通提交分类行合计

| 第一版类别 | 矩阵行合计 | CSV 普通提交类别计数 | 结果 |
|---|---:|---:|---|
| Bug Fix | 648 | 648 | 一致 |
| Feature | 543 | 543 | 一致 |
| Documentation | 423 | 423 | 一致 |
| Refactoring | 76 | 76 | 一致 |
| Dependency | 37 | 37 | 一致 |
| Test | 215 | 215 | 一致 |
| Other | 2943 | 2943 | 一致 |

### 第二版普通提交分类列合计

| 第二版类别 | 矩阵列合计 | CSV 普通提交类别计数 | 结果 |
|---|---:|---:|---|
| Bug Fix | 473 | 473 | 一致 |
| Feature | 223 | 223 | 一致 |
| Documentation | 892 | 892 | 一致 |
| Refactoring | 104 | 104 | 一致 |
| Dependency | 180 | 180 | 一致 |
| Test | 419 | 419 | 一致 |
| Release | 195 | 195 | 一致 |
| Maintenance | 93 | 93 | 一致 |
| CI/CD | 68 | 68 | 一致 |
| Compatibility | 82 | 82 | 一致 |
| Other | 2156 | 2156 | 一致 |

## 指定统计校验

| 项目 | 实际值 | 预期值 | 结果 |
|---|---:|---:|---|
| matched_regular | 4,885 | 4,885 | 通过 |
| matrix_total | 4,885 | 4,885 | 通过 |
| v1_other | 2,943 | 2,943 | 通过 |
| v2_other | 2,156 | 2,156 | 通过 |
| diagonal | 3,534 | 3,534 | 通过 |
| off_diagonal | 1,351 | 1,351 | 通过 |

## 绘图脚本独立审查

对 `plot_classification_transition.py` 进行代码检查。脚本读取 Markdown 矩阵作为绘图输入；本次独立 CSV 重建与 77 格逐一比对验证了该输入矩阵的数据一致性。

| 检查项 | 结果 |
|---|---|
| uses parsed matrix as image data | 通过 |
| sets x ticks from v2 categories | 通过 |
| sets y labels from v1 categories | 通过 |
| x-axis label identifies v2 | 通过 |
| y-axis label identifies v1 | 通过 |
| annotates each cell in nested matrix loops | 通过 |
| adds a labeled colorbar | 通过 |
| explains diagonal as unchanged | 通过 |
| restricts plotted population to ordinary commits | 通过 |

- 矩阵方向：`imshow(matrix)` 中行索引对应第一版类别，列索引对应第二版类别；符合要求。
- 坐标轴：x 轴标签取 `column_categories`（第二版），y 轴标签取 `row_categories`（第一版）；未发现转置。
- 单元格标注：嵌套遍历矩阵全部行列并写入对应 `matrix[row, column]` 值；没有类别省略。
- 色条：颜色映射使用 `Blues`，并标注提交数量；图注将对角线解释为分类保持不变，语义准确。

## 结论

**最终结论：通过。**

两版 CSV 的哈希匹配、普通提交范围、矩阵边际合计、6 项指定数字、77 个矩阵单元格及绘图方向检查均通过。
