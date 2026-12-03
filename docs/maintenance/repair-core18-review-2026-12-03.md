# Supplemental audit of the 18 core changes (2026-12-03)

Result: all 18 items reviewed; 15 ported as separate commits; 3 withheld. The previous five batches covered later fixes, not these 18 foundations. Deferring the initial snapshot as a whole left the previous review incomplete.

## Catalog provenance

Reconstructed snapshot `d0585bb` adds exactly 18 headings to `gitlog.md`. This is a repository-derived catalog; the original Dot chat report cannot be checked. Snapshot recovery labels do not establish original commit chronology. The integration starts at `6513ad6` and preserves the five previously delivered batches.

## Item dispositions

| Original item | Change | Disposition | Commit or reason |
|---|---|---|---|
| 1 | Query Skill 渐进披露并保留规则 | Ported | `0bada387` |
| 2 | 原始源码字节摘要与新鲜度一致 | Ported | `2d5f31d9` |
| 3 | Review 测试采用系统临时目录 | Ported | `9e10e4a5` |
| 4 | 学习排除项报告、模块后缀与防误清空 | Ported | `b25bbb5e` |
| 5 | 真实预算和源码截断标记 | Ported | `8d3e4fe1` |
| 6 | 复杂签名的完整函数体范围 | Withheld | Four additional failing checks in the complete Development comparison; parser ablation recovers all four. |
| 7 | 函数头扫描优化 | Withheld | Depends on the withheld callable-body parser. |
| 8 | 路径后缀候选成本优化 | Ported | `28d29fdb` |
| 9 | 完整增量依赖发现与事务回滚 | Ported | `933427bf` |
| 10 | 必须源码读取与摘要/身份校验 | Ported | `158114a8` |
| 11 | 真实且版本化的规模维护夹具 | Ported | `7aa14485` |
| 12 | 操作证据过滤注释和字面量 | Ported | `4fcf4b21` |
| 13 | 保留显式命名的同 owner 方法 | Ported | `f91bbc94` |
| 14 | 消费保留的主 owner 方法子集 | Ported | `111a5c57` |
| 15 | 保留方法的完整 callable 边界 | Ported | `f1020fe3` |
| 16 | 保留报告路径大小写与精确身份 | Ported | `a4c685f9` |
| 17 | 既有同 owner 组合的完整边界认证 | Ported | `c0a632cd` |
| 18 | 保守的代码排除项投影 | Withheld | Structural controls pass; the independent public exclusion control already works on main. No serving defect established. |

## Independent public evidence

- A 2001-caller CLI fixture starts with 2001 calls in both versions. Refresh leaves 2000 on baseline and all 2001 on final. The existing three-hop policy remains; incomplete discovery refuses before index mutation.
- When a required dependent source is missing, baseline reports success and changes indexed tables. Final refuses and preserves all five indexed tables. Outer CLI bookkeeping changes the SQLite file even on refusal: the guarantee is index transaction rollback, not byte-for-byte archive or filesystem atomicity. Actual-read races, changed digests, aliases/symlinks and explicit retirement have independent controls.
- Fresh CRLF learning on main can produce an already-stale actual query_handoff. Final source-byte identity controls pass while retaining text parse_source callers and Rust support. Existing normalized indexes need an explicit scoped merge relearn, without --replace.
- Compact guard queries return exact complete source slices for both primary-owner methods. Third-file competition no longer displaces the second primary-owner method; this does not establish completeness for three cross-file targets.
- The public code-symbol list drops phantom comment/literal operation records while retaining the real call and physical line. Unsupported syntax retains legacy fallback with explicit gaps.

## Final validation

- Full regression: 204 modules, 1277 tests; 1271 passed, 4 skipped, 2 existing expected failures, zero unexpected failures.
- Skips: optional ArkAnalyzer absent, two opt-in real host/model tests, and the case-distinct report subcase requiring a case-sensitive filesystem. Mixed-case real reading and controlled exact-path tests ran. No real model was called.
- The unchanged classified Development pack remains 168/231, with zero new failing variants or checks. The 63 existing failures remain and the overall capability gate still fails. This is not external promotion evidence.
- The rejected 17-item trial reached 169/231 but added four failed checks to a previously failing native-result-listener case. Only removing the body-parser family restores those checks; removing operations, portfolios or truncation does not. Items 6 and 7 are withheld. Oracle, weights, thresholds and case wording were not tuned.
- CI scale gate passes at 100k searchable entities and 300k edges: latency, query plans and incremental maintenance. Fixture v2 initializes real maintenance source separately and exposes counts. Maintenance timing is not directly comparable with v1.
- Every Python file is at most 500 lines. Query Skill is 120 lines and retains all 15 current reference files, fixing the prior repository-design failure. Syntax, whitespace and local-module dependencies of all 15 commit trees pass.
- No historical consumed sealed holdout was read or rerun. Evaluation pack and Oracle are unchanged.

## Relationship to the previous review

The [previous branch review](repair-branch-review-2026-12-03.md) records the state at `6513ad6`. Its snapshot deferrals did not constitute a deep review of all foundations or the other 140 coupled code changes. This supplement closes the repository-derived 18-item catalog: 15 ported, 3 retained on the original branch. Other later experimental/coupled changes are still not integrated; deferral is not a no-value judgment.

## Audit artifacts

- [Original headings, evidence and commit mapping](repair-core18-review-2026-12-03.json)
- [Public CLI/source/index-table/ablation controls](repair-core18-public-controls-2026-12-03.json)
- [Full regression, per-check Development comparison, scale result and source manifest](repair-core18-validation-2026-12-03.json)
- Durable independent public regressions: `tests/test_core18_public_handoff.py`, `tests/core18_public_fixtures.json`.
