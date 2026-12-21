# 分类变化矩阵分析报告

## 数据范围与匹配口径

- 来源：第一版原始分类 `commits.csv` 和第二版 `outputs/commit_classification_v2.csv`。
- 使用完整 `commit_hash` 做一对一匹配，并验证哈希唯一、两份数据集哈希集合相同，以及第一版类别和 Merge 标记一致；不使用标题匹配记录。
- 仅纳入 `is_merge_commit=false` 的普通提交。Merge Commit 全部排除，不参与矩阵统计。
- 矩阵行是第一版类别，列是第二版类别；单元格为转换数量。标题样例仅从同一完整哈希对应的原始提交记录读取。

## 分类变化矩阵

| V1 \ V2 | Bug Fix | Feature | Documentation | Refactoring | Dependency | Test | Release | Maintenance | CI/CD | Compatibility | Other | Row total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Bug Fix | 471 | 0 | 90 | 0 | 3 | 71 | 0 | 0 | 6 | 7 | 0 | 648 |
| Feature | 0 | 214 | 125 | 2 | 6 | 126 | 6 | 9 | 10 | 18 | 27 | 543 |
| Documentation | 0 | 0 | 417 | 0 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 423 |
| Refactoring | 0 | 0 | 4 | 64 | 0 | 6 | 0 | 0 | 2 | 0 | 0 | 76 |
| Dependency | 0 | 0 | 0 | 0 | 32 | 0 | 0 | 0 | 1 | 1 | 3 | 37 |
| Test | 0 | 0 | 1 | 0 | 4 | 210 | 0 | 0 | 0 | 0 | 0 | 215 |
| Other | 2 | 9 | 255 | 38 | 129 | 6 | 189 | 84 | 49 | 56 | 2126 | 2943 |
| Column total | 473 | 223 | 892 | 104 | 180 | 419 | 195 | 93 | 68 | 82 | 2156 | 4885 |

## 第一版 Other → 第二版各类别

包括保留为 Other 的数量，便于核对第一版 Other 的完整去向。

| V2 category | Commit count |
|---|---|
| Bug Fix | 2 |
| Feature | 9 |
| Documentation | 255 |
| Refactoring | 38 |
| Dependency | 129 |
| Test | 6 |
| Release | 189 |
| Maintenance | 84 |
| CI/CD | 49 |
| Compatibility | 56 |
| Other | 2126 |
| Total | 2943 |

## 第一版非 Other 类别 → 第二版 Other

| V1 non-Other category | To V2 Other |
|---|---|
| Bug Fix | 0 |
| Feature | 27 |
| Documentation | 0 |
| Refactoring | 0 |
| Dependency | 3 |
| Test | 0 |
| Total | 30 |

## 第一版非 Other 类别之间相互转换

下表列出所有非零的跨类别转换（不含转入或转出 Other）。

| V1 category | Transition | V2 category | Commit count |
|---|---|---|---|
| Bug Fix | -> | Documentation | 90 |
| Bug Fix | -> | Dependency | 3 |
| Bug Fix | -> | Test | 71 |
| Bug Fix | -> | CI/CD | 6 |
| Bug Fix | -> | Compatibility | 7 |
| Feature | -> | Documentation | 125 |
| Feature | -> | Refactoring | 2 |
| Feature | -> | Dependency | 6 |
| Feature | -> | Test | 126 |
| Feature | -> | Release | 6 |
| Feature | -> | Maintenance | 9 |
| Feature | -> | CI/CD | 10 |
| Feature | -> | Compatibility | 18 |
| Documentation | -> | Dependency | 6 |
| Refactoring | -> | Documentation | 4 |
| Refactoring | -> | Test | 6 |
| Refactoring | -> | CI/CD | 2 |
| Dependency | -> | CI/CD | 1 |
| Dependency | -> | Compatibility | 1 |
| Test | -> | Documentation | 1 |
| Test | -> | Dependency | 4 |
| Total |  |  | 504 |

## 类别自身保持不变

| Unchanged category | Commit count |
|---|---|
| Bug Fix | 471 |
| Feature | 214 |
| Documentation | 417 |
| Refactoring | 64 |
| Dependency | 32 |
| Test | 210 |
| Other | 2126 |
| Total unchanged | 3534 |

## 指定统计数字的相互解释

| Check | Calculation | Result |
|---|---|---|
| V1 Other total | 2,943 = 2,126 (Other -> Other) + 817 (Other -> non-Other) | PASS |
| V2 Other total | 2,156 = 2,126 (V1 Other -> V2 Other) + 30 (V1 non-Other -> V2 Other) | PASS |
| V1 Other reclassified | 817 = sum of all V1 Other transitions except Other -> Other | PASS |
| Total category changes | 1,351 = 817 + 30 + 504 (non-Other inter-class transitions) | PASS |
| Ordinary-commit coverage | 4,885 matrix cells counted across all rows and columns | PASS |

## 数量最多的类别转换：真实标题样例

按非对角线转换数量由高到低列出前 12 种转换；每种最多列 5 条。每条例子均以完整哈希匹配后从原始数据取标题。

### Other -> Documentation: 255 commits

| Full commit hash | Original subject |
|---|---|
| `d2f6bdecc835475c3cfbb83565ea879d7b2712ca` | Clarify decode_unicode behaviour in iter_{content,lines} docstrings (#7365) |
| `a389aaad453ac4c0b9f8af4a72429de164810654` | Update maintainers in the AUTHORS.rst (#7191) |
| `8ff173b186f135670879db9fbe1e68a6b5209c89` | Clarify error description in cloning instructions |
| `e946665c5953ab40e6dbb29cc8c496ee625fdadd` | Update advanced.rst |
| `6badbac6e0d6b5a53872f26401761ad37a9002b8` | Update HISTORY.md |

### Other -> Release: 189 commits

| Full commit hash | Original subject |
|---|---|
| `6e83187b8feb273ed4c6cdab5efd8d54901dfab3` | v2.34.2 |
| `b7b549b54571d03950b16afd2d01bc6ff0348224` | v2.34.1 |
| `0b401c76b6e80a4eecf3c690085b2553f6e261ca` | v2.34.0 |
| `f7822f7c4185b45527f171095c4edf8777efe51b` | v2.34.0.dev1 |
| `111d2b77790bf49943c0dfa09b365371c24aec7e` | v2.33.1 |

### Other -> Dependency: 129 commits

| Full commit hash | Original subject |
|---|---|
| `76dfda3dbbe33933fa68700320ad889a3b97aa6a` | Bump the actions group with 2 updates (#7640) |
| `3c7baaa05ab4aa49cc819ce3a819d260de19c157` | Bump the actions group with 4 updates (#7636) |
| `611c6162cbc4ac2020a2f91c7cfa4f3abf9bbb60` | Bump the actions group with 3 updates (#7628) |
| `dae7ef63b4df6eded86637f251fc4e3a06c3b479` | Bump https://github.com/astral-sh/ruff-pre-commit (#7616) |
| `6af0b94158bbe10c45e754e85f9701f401e6aa9c` | Bump https://github.com/astral-sh/ruff-pre-commit (#7608) |

### Feature -> Test: 126 commits

| Full commit hash | Original subject |
|---|---|
| `8f6cda9969f4a98c45ea2922f6bcbefc02256202` | Add tests for hasattr/getattr usage on LookupDict (#7401) |
| `16df2a09173b17a82d607c31a6826b7c5dd0fc57` | Move pytest pin to support 9.x series (#7364) |
| `00600b38f45dc234f825f609cea63d24e7e690af` | Update publish workflow and add test pypi option |
| `7bc45877a86192af77645e156eb3744f95b47dae` | Add new test to check netrc auth leak (#6962) |
| `c65c780849563c891f35ffc98d3198b71011c012` | Add two more tests exercising the adapter (#6936) |

### Feature -> Documentation: 125 commits

| Full commit hash | Original subject |
|---|---|
| `185f587a78e2d2df31ae8af8c95d97a012213df7` | Cleanup docs and add i18n wrappers (#7354) |
| `5f338446f9eabd956e7e132668f330d9de4fc368` | Update docstring for Session.verify to include string support (#6859) (#6865) |
| `59f8aa2adf1d3d06bcbf7ce6b13743a1639a5401` | Add netrc file search information to authentication documentation (#6876) |
| `b5bd0f14cc6fe12a712d21d7881aab59d0dd9951` | docs: add label to socks heading |
| `aa4cc78627bcf8ff87b73422ec06748d833c7a15` | Add note about adapter prefix match to docs (#6465) |

### Bug Fix -> Documentation: 90 commits

| Full commit hash | Original subject |
|---|---|
| `d38495c90653496c3c81f31e8f9bef162b400b44` | Fix link to AI Policy in CONTRIBUTING.md (#7576) |
| `e8d2c015eecda8273612dd4562425e00cd164ba5` | docs: Fix missing hook output in docs example (#7421) |
| `753fd08c5eacce0aa0df73fe47e49525c67e0a29` | docs: fix FAQ grammar in httplib2 example |
| `3f07f990ac74f1e1691ba17ef8c14007f05846ab` | Fix typo in documentation for verify |
| `c799b8167a13416833ad3b4f3298261a477e826f` | docs: fix dead links to kenreitz.org |

### Other -> Maintenance: 84 commits

| Full commit hash | Original subject |
|---|---|
| `7407309c8a8a73aa2f4337184025d440bbedab7a` | Packaging: DRY out extras definition (#7277) |
| `e331a288f369973f5de0ec8901c94cae4fa87286` | Remove unused extraction call (#7292) |
| `ad959acfcfa77c3d9360a5f62df4a4789eed0fb3` | Remove old macOS runners |
| `827b87b9bee88793051b6c7bb6639bb6d72a0654` | Formatting (#5910) |
| `2c2138e811487b13020eb331482fb991fd399d4e` | Update setup.py (#5780) |

### Bug Fix -> Test: 71 commits

| Full commit hash | Original subject |
|---|---|
| `4443b1a847b190010c2972a658924b98b5db6360` | Fix unintended test extra (#7306) |
| `5b4b64c3467fd7a3c03f91ee641aaa348b6bed3b` | Add more tests to prevent regression of CVE 2024 47081 |
| `cc23d1c6445d61c1e6905cae4861d6e3c3244274` | Fix compatibility with pytest 8 |
| `5fc10bf1f5185f330f8471c738ce753b3e231008` | Fix httpbin pin for test suite |
| `ec84f2c539d952499e0207849dfd3f73e2c11324` | Fixes to test |

### Other -> Compatibility: 56 commits

| Full commit hash | Original subject |
|---|---|
| `b294b08fe3b08df9f646f64d1250f96193dab066` | Consider urllib3 version has 3 numbers at most (#7375) (#7376) |
| `90fee0876aea97c639b3bf698d83a12876d2f160` | Revert caching a default SSLContext (#6767) |
| `e18879932287c2bf4bcee4ddf6ccb8a69b6fc656` | Don't create default SSLContext if ssl module isn't present (#6724) |
| `b1d73ddb509a3a2d3e10744e85f9cdebdbde90f0` | Don't use default SSLContext with custom poolmanager kwargs |
| `c0813a2d910ea6b4f8438b91d315b8d181302356` | Use TLS settings in selecting connection pool |

### Other -> CI/CD: 49 commits

| Full commit hash | Original subject |
|---|---|
| `74c56d5ffb0ad718dbd011b983d056c994355d7d` | Inline pre-commit linting (#7539) |
| `661970d171d9c3e12e4c789c4768db647d8c4da0` | Disable commonly ignored Pyright linting rules (#7497) |
| `6ec76b4a36fba4a32fb72f5f9ba04e632635e477` | Ruff rule UP038 has been removed (#7393) |
| `a2ce3d8ace060b0c8446bc956e3853806dd4e3bb` | Remove harden runner from publish workflow (#7207) |
| `cb2c800518423e0042789ab09f8f6e719428a444` | Migrate build system to PEP 517 (#7012) |

### Other -> Refactoring: 38 commits

| Full commit hash | Original subject |
|---|---|
| `1a7d1406cb4a7658436fb65ce87a991a73e71273` | cleanups |
| `be295ba4d45143960b8ed2688884699b14dcbf25` | Simplify config |
| `b0c19226c6b54557ad3037f01493ffea0585e71c` | simplify |
| `f422ace07e92d79308f2e72897126971c37a3414` | clean up codeblock styles |
| `11b9b24ac9c6d7e2231493b3d8723de7715b0f2e` | Some code cleanups. |

### Feature -> Other: 27 commits

| Full commit hash | Original subject |
|---|---|
| `dc9dbdfb3434c6e58d48fd102f93e5342308817e` | Formalize 3.15 support (#7422) |
| `f6c0619d892a41dcf84933810ffda89e9f6b10d4` | Disable requests[security] and remove 3.5 support references |
| `68e581f1b5b4425a0ee950a2433fc3c92e671d0f` | drop 3.4 support |
| `4942b40496b5c1b7dc4b3e14360dd68e8633554a` | Improve discoverability of OAuth 2 support |
| `7700ecae14930fd078e28e35425661d46778bfa9` | Support responses like `HTTP/1.1 404 Unicode chars` (#3385) |

## 完整性校验

- Input rows: 6,497 in each CSV; all 6,497 full hashes are unique and the hash sets match exactly.
- For every matched hash, original `commit_type` and `is_merge_commit` agree between source and v2 output.
- Merge Commit rows excluded: 1,612; ordinary rows in matrix: 4,885.
- Each matrix row sum equals its first-version ordinary-commit count; each column sum equals its second-version ordinary-commit count.
- Row and column grand totals both equal 4,885. All reconciliation identities above pass.
