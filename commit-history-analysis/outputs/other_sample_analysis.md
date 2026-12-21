# `Other` 提交类型抽样质量检查

## 检查范围与抽样方法

- 数据来源：工作区现有 `commits.csv`，共 6,497 条记录；本次没有重新读取 Git 历史。
- 现有 `commit_type == Other` 数量：**4,286**，与预期 4,286 一致。
- 抽样数量：**100**；固定随机种子：**20261221**。
- 分层字段：`committer_date` 的 UTC 年份。2011–2026 共 16 个有 Other 提交的年份均纳入样本。
- 分配方式：每个年份先抽 1 条；剩余 84 条按该年份 Other 提交量比例分配，使用最大余数法处理取整。每个年份内先按完整 `commit_hash` 排序，再使用 `random.Random(20261221).sample()` 无放回抽取。
- 抽样后按年份、完整哈希排序输出。100 条哈希均唯一；`commit_hash` 和 `subject` 原样保留在 `other_sample.csv`。

| 年份 | Other 总数 | 抽样数 |
|---:|---:|---:|
| 2011 | 878 | 18 |
| 2012 | 899 | 19 |
| 2013 | 512 | 11 |
| 2014 | 306 | 7 |
| 2015 | 286 | 7 |
| 2016 | 304 | 7 |
| 2017 | 441 | 10 |
| 2018 | 210 | 5 |
| 2019 | 138 | 4 |
| 2020 | 59 | 2 |
| 2021 | 42 | 2 |
| 2022 | 25 | 1 |
| 2023 | 40 | 2 |
| 2024 | 49 | 2 |
| 2025 | 29 | 1 |
| 2026 | 68 | 2 |
| **合计** | **4,286** | **100** |

## 样本标题人工归纳

以下是针对这 100 条标题的互斥归纳，按标题中最明显的主题归入一类。它们是样本的人工观察结果，不是全部 4,286 条 Other 的类别分布，也不是对提交实际代码意图的确认。

| 样本标题主题 | 数量 | 可判断程度 |
|---|---:|---|
| Merge / 集成记录 | 33 | 标题可确认是合并或集成记录；通常无法仅凭标题判断被合并改动的实际类型 |
| Release / 版本记录 | 9 | 版本号或 changelog/history 标题明确指向版本相关工作 |
| 依赖更新 | 6 | 标题明确提到更新或升级 urllib/urllib3、CodeQL Action 等 |
| 文档 / 编辑 | 9 | 标题明确提到 quick start、注释、AUTHORS、changelog、`.rst` 文档或文档内容 |
| 维护 / 重构 / 配置 | 12 | 标题明确提到清理、移除未用代码、格式、配置或整理 |
| CI/CD / 工作流 | 2 | 标题明确提到 AppVeyor 配置或 publish workflow |
| 主题可见，但无法可靠区分 Bug Fix、Feature 等类型 | 12 | 标题提示行为、API、兼容性或测试主题，但不足以判断动机或精确类别 |
| 仅凭标题无法判断 | 17 | 标题过于简略、含义不清或无法确定改动对象 |
| **合计** | **100** | |

代表性标题（完整哈希见同目录 `other_sample.csv`）：

- **Release / 版本**：`v0.0.4`；`Prepare changelog for 2.11.1.`
- **依赖更新**：`update urllib3`；`Bump github/codeql-action from 3.26.0 to 3.27.0`
- **文档 / 编辑**：`missing param in quick start`；`Update index.rst`
- **维护 / 配置**：`cleaner setup.py`；`Remove some unused imports.`
- **CI/CD**：`Delete appveyor.yml`；`Update publish workflow to use artifact-id instead of name`
- **主题可见但类型不确定**：`keep_alive is now disable-able!`；`don't double decode`；`Don't create default SSLContext if ssl module isn't present`
- **无法判断**：`more proper prefetch`；`typos`；`No mo' HttpError`
- **Merge / 集成**：`Merge branch 'develop' ...`；`Merge pull request #659 from Bluehorn/develop`。这些标题识别出合并本身，但不说明合并内容。

## 现有关键词规则审查

当前规则位于 `analyze_commits.py`：Bug Fix、Feature、Documentation、Refactoring、Dependency、Test，按此顺序逐条匹配；第一条命中即作为唯一分类。

### 可能遗漏

抽样中出现的标题词汇显示出以下规则缺口：

- **依赖**：`update urllib3`、`Upgrade urllib3 to 1.9.x`、`Bump github/codeql-action ...` 不含现有 Dependency 关键词，因此落入 Other。
- **发布**：`v0.0.4`、`v2.28.2`、`Prepare changelog ...` 没有 Release 类别可匹配。
- **文档**：`missing param in quick start`、`Update index.rst`、`Adding myself to AUTHORS.rst` 等没有现有 Documentation 关键词。当前 `add` 规则也不覆盖 `Adding`。
- **维护和 CI**：`cleanups` 不匹配单数 `cleanup`；`Remove some unused imports`、`Simplify tox.ini`、`Delete appveyor.yml`、`publish workflow` 等维护或自动化标题没有明确分类规则。
- **测试**：`doctest` 是一个整体单词，不匹配独立词 `test`；`fixture` 也不在 Test 规则中。
- **下划线边界**：`\b` 将下划线视为单词字符，因此标题/分支名中的 `fix_...` 不会按独立 `fix` 匹配。

这些是标题规则的候选缺口，不表示仅凭标题即可确认具体代码意图。

### 匹配顺序和重叠

用现有六组正则对全部 6,497 条标题重新检查，**402 条标题同时命中至少两个类别**。常见重叠对（重叠对的数量不能相加为总条数，因为一个标题可能命中三个类别）：

| 重叠类别 | 标题数 |
|---|---:|
| Feature / Test | 139 |
| Bug Fix / Test | 83 |
| Bug Fix / Documentation | 68 |
| Feature / Documentation | 62 |
| Bug Fix / Feature | 30 |

实际示例：

- `Add tests for hasattr/getattr usage on LookupDict` 同时命中 Feature 和 Test；当前顺序会归为 Feature。
- `docs: Fix missing hook output in docs example (#7421)` 同时命中 Bug Fix 和 Documentation；当前顺序会归为 Bug Fix。
- `Add more tests to prevent regression of CVE 2024 47081` 同时命中 Bug Fix、Feature、Test；当前顺序会归为 Bug Fix。

因此，分类结果不仅取决于关键词是否遗漏，也受第一命中优先级影响。若报告需要互斥类别，应明确优先级，或考虑保留多标签结果；尤其应避免通用的 `add` 规则压过更具体的 Test 或 Documentation 语境。

## 改进建议

1. **优先补充有样本支持的类别或规则**：Release / Versioning、Maintenance、CI/CD 在样本中有直接标题证据；依赖更新可扩展现有 Dependency 规则。对 `update`、`bump` 等通用词应结合包名、版本号或工作流上下文，避免把普通文档更新误归为依赖。
2. **将 Merge 与内容类别分开**：样本中 33 条标题明确是 Merge / 集成，但标题通常不说明被合并内容。项目已有 `is_merge_commit` 字段，因此不建议把 Merge 当成与 Bug Fix、Feature 平行的语义类型。
3. **谨慎处理 Compatibility**：样本里有 Unicode、SSLContext、urllib3 等兼容性主题，但部分标题无法说明是修复、功能还是重构。可先作为辅助标签或继续人工复核，不建议仅凭这 100 条就强行定为互斥类别。
4. **收紧类别边界并处理复合标题**：考虑对 `Add tests`、`docs: fix ...` 等明确语境设置优先规则，或输出多个标签，避免第一命中规则隐藏次要类别。
5. **保留无法判断项**：对 `typos`、`more proper prefetch` 等标题，不应自动推断为 Bug Fix、Feature 或 Documentation；若课程分析需要更高置信度，应结合 PR 描述或代码变更另行核验。

本报告只用于检查分类规则和形成改进建议。样本类别数量**不得外推为全部 4,286 条 Other 的真实类别数量**；本任务未修改分类程序、`commits.csv` 或其他已有统计结果。
