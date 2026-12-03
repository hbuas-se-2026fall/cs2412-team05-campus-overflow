# Scrum Master 过程核对记录 · 2026-12-03


> 整理人：彭耀阳（`pengyaoyang111` / SM），由 AI 助手协助核对。时间均为北京时间（UTC+8）。
> 数据来源：GitHub REST API（`develop` 分支的 commits / pulls / reviews / comments 与仓库文件）。
> **时点快照声明：本文数据采集于 2026-12-03 10:00–10:24，基线为 `develop@c40ab17`。此后（11:28 / 11:37）#96、#98、#68 相继合并，develop HEAD 推进至 `d94b4e2`、main HEAD 推进至 `3d5faed`（v1.0.1）；这些后续变更不在本文统计范围内，故下表保留采集时点的值，而非当前值。**
> 本记录用于核对验收清单 §7 的 T2（全员贡献材料）与 T3（会议纪要归档），**不替代真实会议纪要，不代任何人确认参会人或补签声明，也不改变验收清单的勾选状态**。

## 0. 核对基线

| 项目 | 本次核对结果（采集时点 2026-12-03 10:00–10:24） |
| --- | --- |
| 仓库 | `hbuas-se-2026fall/cs2412-team05-campus-overflow` |
| develop HEAD（采集时点） | `c40ab17ae15c4f2d054a8074a788e545038109e3`（PR #95 合并后）；当前已推进至 `d94b4e23b495e0907536181b3bd6e61c8b74592e` |
| main HEAD（采集时点） | `1c699a2f0bab32c8d1f2a8109bd89157f814a8b4`；当前已推进至 `3d5faed0964d8bd77666329929d652fb1353d4d9`（#68 合并，v1.0.1） |
| PR 状态（采集时点） | 采集时 #96 / #98（develop）、#68（develop → main）未合并；三者均已于 2026-12-03 11:28–11:37 合并 |
| 贡献统计口径 | 贡献图按 develop 分支、**排除 merge commit**、按 commit author 归属；本文 commit 数用同一口径，可用 `git log --author=<账号> --no-merges origin/develop` 复核 |

## 1. T2 · 逐人贡献核对（develop 提交 + 评审留痕）

验收清单 §7 T2 的完成条件写的是「每人至少有 1 次本人提交 + 1 次对他人 PR 的评审；组长代录的 hello 文件不能当作本人提交证据」。下面按这个口径逐人核对。

### 1.1 develop 分支本人署名提交（`--no-merges`）

| 成员（GitHub 账号） | 本人署名 commit 数 | 最早 / 最近提交 | 代表提交（可点击核对） |
| --- | --- | --- | --- |
| 林恺洋 `Lin-Kaiyang2412` | 33 | 2026-10-22 → 2026-12-03 | `f13f5b7` 初始化基线 → `1296645` #100 截图归档 |
| 朱淦 `zgabcd1` | 26 | 2026-10-23 → 2026-11-26 | `b89990a` #18 本人材料 → `c40ab17` #95 纪要归档 |
| 彭咸哲 `lemonripe` | 11 | 2026-10-26 → 2026-10-31 | `7a974d4` #20 回答投票 → `4238311` #56 组员B材料 |
| 帅博文 `Borair` / `EricShuai` | 7 | 2026-10-23 → 2026-11-04 | `7510b89` #16 前端监控 → `7d386c4` #65 角色承诺与技能矩阵 |
| 彭耀阳 `pengyaoyang111`（SM） | 6 | 2026-10-27 → 2026-11-26 | `0e645db` #30 团队材料 → `f77f218` #99 访谈归因更正 |

> 说明：以上数字与 GitHub 贡献图一致，采集自 `GET /repos/.../commits?sha=develop&author=<账号>` 并按 `--no-merges` 口径去重；`Committer: GitHub` 的 squash 合并提交按 author 归属，仍算本人提交。

### 1.2 对他人 PR 的正式评审

引用仓库内已有的全量评审汇总 [`docs/team/review-records.md`](../team/review-records.md)（朱淦维护，快照 2026-11-12，覆盖当时全部 25 个 PR）：

| 成员 | 评审次数 | Approve | Request changes | 行级意见 | 满足「≥1 次对他人 PR 评审」 |
| --- | --- | --- | --- | --- | --- |
| `zgabcd1` | 17 | 10 | 2 | 13 | 是 |
| `Lin-Kaiyang2412` | 6 | 6 | 0 | 0 | 是 |
| `pengyaoyang111` | 6 | 4 | 0 | 0 | 是 |
| `lemonripe` | 5 | 5 | 0 | 0 | 是 |
| `Borair` | 4 | 3 | 1 | 0 | 是 |

该快照之后新增的评审（截至 2026-12-03 采集时）：#96 / #98 / #68 上 `pengyaoyang111` 已用 APPROVED 覆盖 11-26 的 CHANGES_REQUESTED；#96 / #98 上 `Lin-Kaiyang2412` 与 `pengyaoyang111` 均有 APPROVED。因此 **5 人在「本人提交 ≥1 且对他人 PR 评审 ≥1」这一条上均有据可查**。

### 1.3 三类成员材料文件（`docs/team/`）

| 类别 | 文件数 | 覆盖账号 |
| --- | --- | --- |
| `hello-*.md` | 5 | `Borair`、`Lin-Kaiyang2412`、`lemonripe`、`pengyaoyang111`、`zgabcd1` |
| `role-commitment-*.md` | 5 | `Borair`、`Lin-Kaiyang2412`、`lemonripe`、`pengyaoyang`、`zhugan` |
| `skill-matrix-*.md` | 5 | 同上 |

**证据强弱仍需区分（照抄验收清单 T2 的提醒）：** 文件齐全 ≠ 每人都在自己账号下提交过本人材料。已知 `#58` 中的 hello 由组长代录，朱淦（`ff7ce9b`）、彭耀阳（`4958ccd`）后来分别以本人账号独立提交；其余成员的「本人提交」证据以 §1.1 的 develop commit 为准，不以代录文件代替。本记录**不把代录文件计为本人贡献证据**。

## 2. T3 · 会议纪要归档核对与更正

### 2.1 事实：纪要已归档，但清单写法过期

验收清单 §4「每日站会 / 周会」写「`docs/meetings/` 尚无纪要」，§7 T3 写「`docs/meetings/` 为空」。核对 `develop@c40ab17` 的实际目录：

| 文件 | 内容 | 参会人确认状态 |
| --- | --- | --- |
| `2026-10-26-sprint-1-planning.md` | Sprint 1 计划会（主持 SM、记录 PO） | 待 5 位成员本人确认 |
| `2026-10-27-sprint-3-retro.md` | Sprint 3 回顾会 | 待本人确认 |
| `2026-10-27-sprint-3-review.md` | Sprint 3 评审会 | 待本人确认 |
| `2026-10-28-sprint-4-planning.md` | Sprint 4 计划会 | 待本人确认 |
| `meeting-minutes-template.md` | 纪要模板（非纪要） | — |

来源：#93（Sprint 3 回顾会，林恺洋）、#95（Sprint 1/4 计划会与 Sprint 3 评审会，朱淦）两个已合并 PR。**4 份纪要已归档，目录为空的说法已不成立。**

### 2.2 但 T3 仍未闭环

四份纪要由 Sprint 过程记录整理而成，文首均注明「内容依据 Sprint 过程记录整理」，末尾均有「参会者确认：待确认，需各成员本人在 PR 或群内回复确认」。因此：

- **已完成**：把历次站会 / 评审会 / 计划会的纪要整理归档到 `docs/meetings/`；
- **未完成**：逐位参会人本人确认（4 份纪要 × 各自参会者名单）。

这与 #96 里 PO 的说法一致——T3 应表述为「**纪要已归档（#93/#95）；参会人逐人确认待补**」，而不是「纪要为空」，也不能写成「T3 已完成」。

### 2.3 建议的清单改法（供 PO 采纳，SM 不代改勾选）

| 位置 | 现写法 | 建议改为 |
| --- | --- | --- |
| §4「每日站会 / 周会」 | 待确认归档；`docs/meetings/` 尚无纪要 | 部分：4 份纪要已归档（#93/#95）；参会人逐人确认待补（见本文 §2） |
| §7 T3 | `docs/meetings/` 为空；补录历次站会/评审纪要 | 纪要已归档（#93/#95，4 份）；余「参会人逐人确认」待 5 位成员本人回复，SM 汇总后更新 |
| §2.2 既有文档资产 | 会议纪要未列入 | 会议纪要：`docs/meetings/` 4 份（#93/#95），参会人待确认 |

## 3. 仍不能由 SM 代做的项（如实记录）

| 项 | 状态 | 为什么不能代做 |
| --- | --- | --- |
| 4 份纪要的参会人确认 | 待 5 位成员本人回复 | 参会事实只有本人能确认，代签等于编造 |
| §6 第 4 条 AI 声明补齐 | 仍缺 9 个 PR（分属他人名下） | 声明是作者本人的承诺，PO/QA/SM 代填等于造假 |
| T1 服务器部署验证 | deploy job 仍 skipped | 仓库 secrets / variables 为 0，需管理员配置真实服务器 |
| T4 `CO_FIELD_KEY` 默认值整改 | 待生产用 `deploy/.env` 覆盖 | 需管理员在生产环境操作 |
| §6 第 3 条直推 main 的披露 | 保持不勾选 + 主动披露 | 属历史事实，SM 无权改成「通过」 |

## 4. 复核方法

```bash
# 按账号统计 develop 上的本人提交（排除 merge commit）
git log --no-merges --author='pengyaoyang111' origin/develop

# 逐人核对评审（GitHub API）
gh api repos/hbuas-se-2026fall/cs2412-team05-campus-overflow/pulls/96/reviews \
  --jq '.[] | [.user.login, .state, .submitted_at] | @tsv'

# 会议纪要目录
git ls-tree -r --name-only origin/develop docs/meetings/
```

---

*本记录由 SM 整理，随新增证据更新。所有「已完成」结论均附可复核的提交号或 PR 号；所有需要本人确认的事项均保持「待确认」，不代签。*
