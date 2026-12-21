# 第二版提交类型分类报告

## 数据范围与结构分离

- 输入：工作区现有 `commits.csv`，共 **6,497** 条；没有重新抓取 Git 历史。
- 第一版 `Other`：**4,286** 条，其中 Merge Commit **1,343** 条、普通提交 **2,943** 条。
- 第一版 Merge Commit 中另有 **269** 条曾被内容关键词归入其他类别。
- 第二版结构：普通提交 **4,885** 条，Merge Commit **1,612** 条。
- Merge Commit 只依据 `is_merge_commit` 识别，统一作为结构类型输出；不进入内容类别匹配。
- 普通提交的内容类型计数总和为 **4,885**，分母为 **4,885**。Merge/Regular 结构比例的分母为全部 **6,497** 条。
- `commit_classification_v2.csv` 保留每条完整哈希、第一版类别、第二版类别、第二版所有匹配候选及第一版所有匹配类别。

## 规则差异与优先级

第一版对所有提交统一应用 Bug Fix、Feature、Documentation、Refactoring、Dependency、Test 六组关键词；按规则列表顺序命中首类，其余归为 Other。因而部分 Merge Commit 在第一版被内容关键词分类。第二版先拆出 Merge Commit，再对普通提交使用以下优先级（从高到低）：

1. Release
2. Dependency
3. Documentation
4. Test
5. CI/CD
6. Compatibility
7. Bug Fix
8. Refactoring
9. Maintenance
10. Feature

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

第一版 Other 中，Merge Commit **1,343** 条被第二版单独识别为结构类型；普通提交 **2,943** 条进入内容分类。第一版 Other 普通提交中有 **817** 条获得了第二版内容类别，另有 **2,126** 条仍为 Other。

| 从第一版 Other 普通提交重新分类到 | 数量 | 一个真实标题样例（含完整哈希） |
|---|---:|---|
| Release | 189 | `6e83187b8feb273ed4c6cdab5efd8d54901dfab3` — v2.34.2 |
| Dependency | 129 | `76dfda3dbbe33933fa68700320ad889a3b97aa6a` — Bump the actions group with 2 updates (#7640) |
| Documentation | 255 | `d2f6bdecc835475c3cfbb83565ea879d7b2712ca` — Clarify decode_unicode behaviour in iter_{content,lines} docstrings (#7365) |
| Test | 6 | `55da533a87afe188282b7f8dfbadeb30c21743d8` — Defer the trustme import until inside the fixture |
| CI/CD | 49 | `74c56d5ffb0ad718dbd011b983d056c994355d7d` — Inline pre-commit linting (#7539) |
| Compatibility | 56 | `b294b08fe3b08df9f646f64d1250f96193dab066` — Consider urllib3 version has 3 numbers at most (#7375) (#7376) |
| Bug Fix | 2 | `466a70f7c1ff4a268df3ff2f28a8afb78046b8bd` — Fixup the remaining references to timeline.json. |
| Refactoring | 38 | `1a7d1406cb4a7658436fb65ce87a991a73e71273` — cleanups |
| Maintenance | 84 | `7407309c8a8a73aa2f4337184025d440bbedab7a` — Packaging: DRY out extras definition (#7277) |
| Feature | 9 | `cee8fae65efc1d4557d1b2291963a729444a5f42` — Adding header name to exception |

第二版普通提交 Other 为 **2,156** 条；它由第一版 Other 中未重分类的普通提交，以及少量第一版其他内容类别中无法在第二版标题规则下可靠识别的提交组成。

| 第二版普通提交类别 | 数量 | 占普通提交比例 |
|---|---:|---:|
| Release | 195 | 3.99% |
| Dependency | 180 | 3.68% |
| Documentation | 892 | 18.26% |
| Test | 419 | 8.58% |
| CI/CD | 68 | 1.39% |
| Compatibility | 82 | 1.68% |
| Bug Fix | 473 | 9.68% |
| Refactoring | 104 | 2.13% |
| Maintenance | 93 | 1.90% |
| Feature | 223 | 4.56% |
| Other | 2156 | 44.14% |

其中第二版 Other 为 **2,156 / 4,885 = 44.14%**。此比例不是以 6,497 为分母。

## 第一版冲突及第二版冲突处理

按第一版原始六组正则完整扫描全部标题，**402** 条标题命中多个第一版类别。常见冲突类别组合如下（组合次数不互斥）：

- Feature / Test: 139
- Bug Fix / Test: 83
- Bug Fix / Documentation: 68
- Feature / Documentation: 62
- Bug Fix / Feature: 30
- Documentation / Refactoring: 17
- Refactoring / Test: 8
- Feature / Dependency: 7

第一版冲突示例：

| 完整 commit_hash | subject | 第一版全部命中 |
|---|---|---|
| `e8d2c015eecda8273612dd4562425e00cd164ba5` | docs: Fix missing hook output in docs example (#7421) | Bug Fix; Documentation |
| `8f6cda9969f4a98c45ea2922f6bcbefc02256202` | Add tests for hasattr/getattr usage on LookupDict (#7401) | Feature; Test |
| `16df2a09173b17a82d607c31a6826b7c5dd0fc57` | Move pytest pin to support 9.x series (#7364) | Feature; Test |
| `185f587a78e2d2df31ae8af8c95d97a012213df7` | Cleanup docs and add i18n wrappers (#7354) | Feature; Documentation; Refactoring |
| `4443b1a847b190010c2972a658924b98b5db6360` | Fix unintended test extra (#7306) | Bug Fix; Test |

第二版普通提交中有 **659** 条命中多个候选类别。按明确优先级选择最终类别，同时保留全部候选：

| 完整 commit_hash | subject | matched_categories | new_commit_type |
|---|---|---|---|
| `76dfda3dbbe33933fa68700320ad889a3b97aa6a` | Bump the actions group with 2 updates (#7640) | Dependency; CI/CD | Dependency |
| `d38495c90653496c3c81f31e8f9bef162b400b44` | Fix link to AI Policy in CONTRIBUTING.md (#7576) | Documentation; Bug Fix | Documentation |
| `8f6cda9969f4a98c45ea2922f6bcbefc02256202` | Add tests for hasattr/getattr usage on LookupDict (#7401) | Test; Feature | Test |
| `185f587a78e2d2df31ae8af8c95d97a012213df7` | Cleanup docs and add i18n wrappers (#7354) | Documentation; Refactoring; Feature | Documentation |
| `cbce031327be4f1b4b5fd041ff4dcaa8efa2ce53` | Add Zizmor workflow and make initial updates | CI/CD; Feature | CI/CD |
| `4443b1a847b190010c2972a658924b98b5db6360` | Fix unintended test extra (#7306) | Test; Bug Fix | Test |
| `389eea58dfb2f2ee096421a812e3af29c0298951` | Cleanup extracted file after extract_zipped_path test (#7305) | Test; Refactoring | Test |
| `00600b38f45dc234f825f609cea63d24e7e690af` | Update publish workflow and add test pypi option | Test; CI/CD; Feature | Test |

第二版类别比例使用各自明确分母：第一版所有内容类使用全部提交数；第二版结构类使用全部提交数；第二版内容类只使用普通提交数。

## 修改前后类别数量与比例

### 第一版（全部提交为分母：6,497）

| 类别 | 数量 | 占全部提交 |
|---|---:|---:|
| Bug Fix | 759 | 11.68% |
| Feature | 590 | 9.08% |
| Documentation | 470 | 7.23% |
| Refactoring | 81 | 1.25% |
| Dependency | 77 | 1.19% |
| Test | 234 | 3.60% |
| Other | 4286 | 65.97% |

### 第二版结构（全部提交为分母：6,497）

| 结构 | 数量 | 占全部提交 |
|---|---:|---:|
| Regular Commit | 4885 | 75.19% |
| Merge Commit | 1612 | 24.81% |

### 第二版内容类别（仅普通提交为分母：4,885）

| 类别 | 数量 | 占普通提交 |
|---|---:|---:|
| Release | 195 | 3.99% |
| Dependency | 180 | 3.68% |
| Documentation | 892 | 18.26% |
| Test | 419 | 8.58% |
| CI/CD | 68 | 1.39% |
| Compatibility | 82 | 1.68% |
| Bug Fix | 473 | 9.68% |
| Refactoring | 104 | 2.13% |
| Maintenance | 93 | 1.90% |
| Feature | 223 | 4.56% |
| Other | 2156 | 44.14% |

第二版普通提交中有 **1,351** 条最终类别与第一版 `commit_type` 不同。此数包含从第一版其他内容类别重新归类的普通提交；Merge Commit 的结构拆分另行统计，不计入普通提交的内容重分类数。

## `classification_comparison.csv` 口径

该文件以 `classification_version` 和 `scope` 区分三种统计：

1. `v1 / All commits (including merges)`：第一版单一内容标签，分母 6,497。
2. `v2 / Commit structure`：Regular Commit 与 Merge Commit，分母 6,497。
3. `v2 / Regular commits (content only)`：第二版内容标签，分母 4885。

每行同时保存 `denominator` 和两位小数的 `percentage`，避免把排除 Merge Commit 的内容类别比例误认为以全部提交为分母。

## 局限性

- 分类只依据提交标题，不能代替 PR 描述、Issue、差异代码或人工语义审核。
- Release、依赖、CI/CD 等规则依赖项目标题中明确的文件名、包名和动作词；未识别的生态系统名称会保留 Other。
- 版本号可能指依赖版本而非 Requests 发布；因此 Release 规则要求独立版本标题或 changelog/history 发布上下文。
- 标题可能同时描述文档、测试和缺陷。优先级使最终类别可复现，但单类别统计会丢失次要语义；完整候选已保存在 CSV。
- `Other` 表示规则无法可靠分类，不等同于提交本身没有意义。
- 本次不修改 `analyze_commits.py`、`commits.csv`、其他既有统计 CSV 或 `requests-source`。
