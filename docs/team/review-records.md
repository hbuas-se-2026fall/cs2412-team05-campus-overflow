# 团队评审记录（Review Records）· Lab 7

> **数据快照**：2026-11-12 08:30（§0–§5 基线，覆盖当时全部 25 个 PR）＋ **2026-12-09 08:40（§6 增量复查，#71–#110）**，合计 65 个 PR。
> **生成方式**：脚本遍历 `pulls/{n}`、`pulls/{n}/reviews`、`pulls/{n}/comments`，不手工摘录，避免与 GitHub 实际记录不一致；§6 另用仓库级 `pulls/comments` 一次性取全行级意见后按 PR 聚合。
> **维护人**：朱淦（QA）。本文件只记录客观事实，不做评价性改写；结论部分单独放在 §4，§6 为 SM 追加的增量复查，维护权仍归 QA。

## 0. 这份文件解决什么问题

Lab 7 要求「评审记录」，但评审散落在 25 个 PR 里，验收时无法一眼看出三件事：

1. 每个成员评了几次、给了什么结论；
2. 有没有**行级实质意见**（只是点 Approve 和逐行指出问题，不是一回事）；
3. 评审是**发生在合并之前**，还是合并之后补的。

第 3 点尤其重要：事后补评可以补出「记录」，但补不出「过程」。本文件把三者都列出来，方便验收方自己判断。

## 1. 成员评审汇总

| 成员 | 角色 | 评审次数 | Approve | Request changes | 行级意见（inline） |
| --- | --- | --- | --- | --- | --- |
| `zgabcd1` | D · Developer + QA | 17 | 10 | 2 | **13** |
| `Lin-Kaiyang2412` | A · PO / 仓库管理员 | 6 | 6 | 0 | **0** |
| `pengyaoyang111` | SM | 6 | 4 | 0 | **0** |
| `lemonripe` | B · Developer | 5 | 5 | 0 | **0** |
| `Borair` | C · Developer | 4 | 3 | 1 | **0** |

> 合计：38 次评审、13 条行级意见。行级意见全部来自 `zgabcd1`（#64 五条、#67 三条、#69 五条），其余 4 人为 0。
> **2026-12-10 22:20 全仓复算**（截至 80 个已合并 PR）：评审事件 **128** 次（含 `COMMENTED`）/ **119** 次（剔除纯评论）；行级评论 **23** 条（`zgabcd1` 19、`Lin-Kaiyang2412` 3、`Borair` 1）。本节 §1–§5 的 38/13 是 2026-11-12 时点的快照，未改写。

## 2. 评审与合并的先后

判定口径：把每位评审人**最早一次** review 的 `submitted_at` 与该 PR 的 `merged_at` 比较。

| 阶段 | PR | 结论 |
| --- | --- | --- |
| S0–S2 | #1 #2 #3 #4 #49 #50 #51 | **7 个 PR 的评审全部晚于合并**，属事后补评 |
| S3 起 | #53 之后 | 评审早于合并，是真实的过程留痕 |

例外说明：#65（帅博文材料）由 `Lin-Kaiyang2412` 在合并前 1 分钟批准，但 `pengyaoyang111` 的 Approve 发生在合并后约 10 小时；#67 / #68 / #69 三个未合并 PR 的评审均发生在合并前，属正常流程。

**这一条建议在答辩时主动说明**，不要等被问：S0–S2 阶段团队还没有走 PR 流程的习惯，评审是后来补的；从 #53 起改为先审后合，并在分支保护里要求至少 1 个非作者 Approve。把它当成「过程改进的证据」，比当成「瑕疵」更好讲。

## 3. 评审明细

| PR | 标题 | 作者 | 目标 | 状态 | 评审人（结论 · 早于合并/晚于合并） | inline |
| --- | --- | --- | --- | --- | --- | --- |
| #1 | docs: 前端验收记录（分页/教师悬赏/学生权限） | Lin-Kaiyang2412 | main | merged | Borair Approve · 晚于合并 | 0 |
| #2 | test: Checkstyle 门禁 + 团队评审清单 v1.0 | Lin-Kaiyang2412 | main | merged | zgabcd1 Approve · 晚于合并 | 0 |
| #3 | fix: 后端错误码统一技术债 | Lin-Kaiyang2412 | main | merged | lemonripe Approve · 晚于合并 | 0 |
| #4 | docs(lab1): S0 交付物补齐：架构笔记/DDD 事件风暴/冒烟脚… | Lin-Kaiyang2412 | develop | merged | pengyaoyang111 Approve · 晚于合并 | 0 |
| #49 | docs(final): Lab8 最终交付文档 | Lin-Kaiyang2412 | develop | merged | lemonripe Approve · 晚于合并 | 0 |
| #50 | docs: 补齐 Sprint 过程记录、测试报告与答辩演示文稿 | Lin-Kaiyang2412 | develop | merged | Borair Request changes→Approve · 晚于合并 | 0 |
| #51 | docs: sync scrum/reports/final docs to… | Lin-Kaiyang2412 | main | merged | pengyaoyang111 Approve · 晚于合并 | 0 |
| #53 | docs(frontend): 补充本地启动与检查指南 | Borair | develop | merged | Lin-Kaiyang2412 Approve · 早于合并 | 0 |
| #54 | fix(docs): 修正认证冒烟、部署说明与评审账号 | pengyaoyang111 | develop | merged | Lin-Kaiyang2412 Approve · 早于合并 | 0 |
| #55 | docs(qa): 补 QA 质量门禁核对记录（2026-10-31） | zgabcd1 | develop | merged | Lin-Kaiyang2412 Approve · 早于合并 | 0 |
| #56 | docs(team): 补充组员B彭咸哲的技能矩阵与角色承诺书 | lemonripe | develop | merged | Lin-Kaiyang2412 Approve · 早于合并 | 0 |
| #57 | docs(p1-gap-fill): 补齐Lab3/Lab5/Lab6/La… | Lin-Kaiyang2412 | develop | merged | zgabcd1 Request changes→Approve · 早于合并 | 0 |
| #58 | docs(team): 补齐Lab1首次PR演练记录与Projects看板截图 | Lin-Kaiyang2412 | develop | merged | zgabcd1 Request changes→Approve · 早于合并 | 0 |
| #59 | docs(charter): 将帅博文学号由「待本人补充」对齐为本人确认的 … | Lin-Kaiyang2412 | develop | merged | zgabcd1 Approve · 早于合并 | 0 |
| #60 | docs(team): 新增朱淦首次 PR 演练记录 | zgabcd1 | develop | merged | pengyaoyang111 Approve · 早于合并 | 0 |
| #61 | docs(sm): 补全彭耀阳 hello、评审证据并纠正 Sprint 0… | pengyaoyang111 | develop | merged | Borair Approve · 早于合并 | 0 |
| #62 | chore(docs): 同步 develop 后续修复与交付文档到 main | Lin-Kaiyang2412 | main | merged | lemonripe Approve · 早于合并<br>zgabcd1 Approve · 早于合并 | 0 |
| #63 | chore(merge): 合并 main 到 develop 以更新合并基 | Lin-Kaiyang2412 | develop | merged | zgabcd1 Approve · 早于合并<br>lemonripe Approve · 早于合并 | 0 |
| #64 | docs(team): 补充组长的角色承诺与技能矩阵 | Lin-Kaiyang2412 | develop | merged | lemonripe Approve · 早于合并<br>zgabcd1 Approve · 早于合并 | zgabcd1×5 |
| #65 | docs(team): 补充帅博文的角色承诺与技能矩阵 | Borair | develop | merged | Lin-Kaiyang2412 Approve · 早于合并<br>pengyaoyang111 Approve · 晚于合并 | 0 |
| #66 | docs(sm): add meeting minutes template | pengyaoyang111 | develop | merged | Lin-Kaiyang2412 Approve · 早于合并 | 0 |
| #67 | fix(deploy): 后端镜像 COPY 的 jar 名错误导致空层，容… | Lin-Kaiyang2412 | develop | open | zgabcd1 Approve · 合并前 | zgabcd1×3 |
| #68 | chore(release): 同步 develop 到 main，作为 v… | Lin-Kaiyang2412 | main | open | zgabcd1 Approve · 合并前 | 0 |
| #69 | ci(quality): 新增 SonarQube 真实扫描工作流，补 La… | Lin-Kaiyang2412 | develop | open | zgabcd1 Approve · 合并前 | zgabcd1×5 |
| #70 | docs(qa): 归档组员D 的 Lab3 聚合清单与 Lab6/8 验收证据 | zgabcd1 | develop | open | — | 0 |

## 4. 结论与待补

1. **行级意见只有 1 人产出。** 13 条全部来自 QA。若 Lab 7 的验收口径是「每人至少一次深度评审」，其余 4 位需要在**未合并的 PR** 上补实质意见——#67、#68、#69 现在都开着，正好是机会；给已合并 PR 补评只能补记录，不能补过程。
2. **前 7 个 PR 是事后补评**（见 §2）。这不是造假，但确实不是「先审后合」的过程证据，建议主动披露并说明改进节点。
3. **#70（本文件所在 PR）尚无评审**，作者为 QA 本人，按分支保护规则需要 1 个非作者 Approve。
4. **评审记录此前只有 GitHub 页面**，没有可离线核对的汇总。本文件即为该汇总，后续每次合并 PR 后应更新一次快照。

## 5. 复核方法

任何人可以用下面的命令复核本文数据（需要仓库读权限）：

```bash
# 单个 PR 的评审
gh api repos/hbuas-se-2026fall/cs2412-team05-campus-overflow/pulls/64/reviews \
  --jq ".[] | [.user.login, .state, .submitted_at] | @tsv"

# 单个 PR 的行级意见
gh api repos/hbuas-se-2026fall/cs2412-team05-campus-overflow/pulls/64/comments \
  --jq ".[] | [.user.login, .path, .line] | @tsv"
```


## 6. 2026-12-09 复查快照（增量 #71–#110）

§0–§5 的快照停在 2026-11-12（25 个 PR）。此后仓库又合并了 37 个 PR，只看旧表会误以为「评审量只有 38 次」。本节只追加事实，不改写 §1–§4 的历史结论。

### 6.1 总量

| 口径 | 数值 | 说明 |
| --- | --- | --- |
| PR 总数 | **65** | #1–#4、#49–#70（25 个）＋ #71–#110（40 个）；#5–#48 是 Issue，不在此列 |
| 已合并 | **62** | |
| 关闭未合并 | **1** | #71（见 §6.4） |
| 仍开启 | **2** | 08:40 时点：#109（本文件整理者给了 Request changes）、#110；20:00 时点的实际状态见 §6.7 |

### 6.2 增量评审汇总（#71–#110）

| 成员 | 角色 | 提交次数 | Approve | Request changes | 仅行级评论 | 覆盖 PR 数 |
| --- | --- | --- | --- | --- | --- | --- |
| `Lin-Kaiyang2412` | A · PO / 仓库管理员 | 23 | 23 | 0 | 0 | 23 |
| `pengyaoyang111` | SM | 17（去重后 5） | 13（去重后 3） | 4 | 0 | 4 |
| `lemonripe` | B · Developer | 13 | 8 | 0 | 5 | 8 |
| `zgabcd1` | D · Developer + QA | 10 | 8 | 1 | 1 | 8 |
| **合计** | | **63** | **52** | **5** | **6** | **39** |

- 口径与 §1 一致：按「每一次 review 提交」计数；「仅行级评论」指 `COMMENTED`（留了行级意见但不表态）。
- `pengyaoyang111` 的 17 次里有 **12 次是 2026-12-03 01:03–01:40 的空正文 Approve**（#96 九条、#98 三条），属重复提交，剔除后为 5 次（#96/#98 的两次 Request changes、#102 的 Approve、#109 的两次 Request changes），逐条时间戳见 §6.4 第 1 条。
- 2026-12-09 收盘复核：这 17 次里 APPROVED 13 次、REQUEST_CHANGES 4 次（原表误记为 14/3，本版已订正；合计行随之由 53/4 改为 52/5）。复核命令见 §6.6，脚本为 `scripts/review_audit.py`。
- 39 个 PR 有评审记录；唯一没有评审的是 #110（12-09 00:24 新建）。

### 6.3 「先审后合」的严格复核

§2 的口径是「最早一次任何 review」。PO 在 #70 的评审里指出它偏松（先评论、后审批会被误判为早于合并），本节按更严口径重算：

> 取该 PR **首次由非作者提交的 APPROVED 或 CHANGES_REQUESTED** 的 `submitted_at`，与 `merged_at` 比较。

| 范围 | 结果 |
| --- | --- |
| #71–#110 已合并的 37 个 | **37/37 首次非作者批准早于合并，0 例外** |
| #70（旧快照标为「无评审」，补算） | PO 11-12 00:55:58 批准，00:56:20 合并 |
| 例外 | 无 |

结合 §2（#1–#51 中 7 个存在「评审晚于合并」，自 #53 起转为先审后合），可以下更强的结论：**#53 之后全部已合并 PR（2026-12-10 快照为 80 个），没有一个是「合并后才出现第一份非作者批准」**。早期 7 个例外集中在 S0–S2，且已在 §2 主动披露。

### 6.4 三处需要说明的数据现象

1. **#96 / #98 上的 12 条空正文 Approve（2026-12-03，`pengyaoyang111`）**
   #96 在 01:03:57 有 1 条、01:38:37–01:40:13 有 8 条，共 9 条；#98 在 01:05:10、01:40:40、01:40:45 各 1 条，共 3 条。12 条全部无正文且指向同一 commit。这不是评审，是重复提交（页面重试）。初版复核时按「01:38 之后」筛选，#96 的 01:03:57 与 #98 的 01:05:10 被漏掉，故旧稿记作 11 条，本版按 API 全量重算为 12 条。影响：按「提交次数」会把 SM 的评审量虚增 12 次。**建议不要用原始次数举证**，改用「覆盖 PR 数」或剔除重复后的 5 次；被问到时如实说明是操作重试即可，不需要删记录。

   逐条时间戳（UTC，可用 §6.6 的命令或 `scripts/review_audit.py` 复现）：

   | # | PR | 时间（UTC） | 状态 | 正文 |
   | --- | --- | --- | --- | --- |
   | 1 | #96 | 2026-12-03 01:03:57 | APPROVED | 空 |
   | 2 | #96 | 2026-12-03 01:38:37 | APPROVED | 空 |
   | 3 | #96 | 2026-12-03 01:38:48 | APPROVED | 空 |
   | 4 | #96 | 2026-12-03 01:39:29 | APPROVED | 空 |
   | 5 | #96 | 2026-12-03 01:39:48 | APPROVED | 空 |
   | 6 | #96 | 2026-12-03 01:39:52 | APPROVED | 空 |
   | 7 | #96 | 2026-12-03 01:39:58 | APPROVED | 空 |
   | 8 | #96 | 2026-12-03 01:40:07 | APPROVED | 空 |
   | 9 | #96 | 2026-12-03 01:40:13 | APPROVED | 空 |
   | 10 | #98 | 2026-12-03 01:05:10 | APPROVED | 空 |
   | 11 | #98 | 2026-12-03 01:40:40 | APPROVED | 空 |
   | 12 | #98 | 2026-12-03 01:40:45 | APPROVED | 空 |


2. **#71 是唯一「关闭未合并」的 PR，也是一个可讲的纠错案例**
   `lemonripe` 在 #71 留下 5 条行级意见并 Approve（11-12 01:38）；随后 PO 自行判定「这两个 Sonar Bug 不是 switch 缺 default」，关闭本 PR 并把标题改为指向 #79（11-12 01:57）。#79 由 `zgabcd1` 从扫描明细定位 `java:S5998`（ReDoS）与 `java:S2184`（int 溢出）后修复合并。
   价值：这是「评审结论被作者自己推翻、并给出更正确路径」的完整链条，比「全部顺利通过」更能说明团队在真评审。

3. **行级意见仍高度集中**
   全仓库 28 条行级意见分布：#64(5)、#67(3)、#69(5)、#70(4)、#71(5)、#78(4)、#81(2)；按人计 `zgabcd1` 19 条、`lemonripe` 5 条、`Lin-Kaiyang2412` 3 条、`Borair` 1 条。§4 第 1 条「行级意见只有 1 人产出」在 11-12 之后已不成立（PO 与 `lemonripe` 都补了），但 `Borair` 仍只有 1 条。

### 6.5 仍未闭合的两项

1. ~~3 个已合并 PR 的正文没有 AI 使用声明~~ → **已于 2026-12-10 清零**：`#53`（`Borair`）、`#96`、`#98`（`zgabcd1`）均由作者本人在正文补记，现 80 个已合并 PR 全部含 AI 陈述；`#56`（`lemonripe`）于 2026-12-09 补录。按宽口径（使用说明 / 使用情况 / 编程助手 / 参与 / 助手 / 辅助 / 协助 / Codex / Copilot / 人工智能 / 大模型 / GPT / Claude / LLM 任一命中，并剔除模板里未勾选的复选行）重算 62 个已合并 PR，只有这 4 个无任何陈述；作者均非本文件整理者，只能本人补。
2. **#109 处于 Request changes**：作者是 PO。本文件整理者（`pengyaoyang111`）12-09 00:29 提交 Request changes，要求把「仍缺 4 个」名单里的 #65 换成 #53（#65 有独立小节「## AI 使用情况」，属有效声明；#53 正文仍是未填模板）。改完即可转 Approve。

### 6.6 复核方式

```bash
# 单个 PR 的评审（含正文长度，便于识别空正文重复提交）
gh api repos/hbuas-se-2026fall/cs2412-team05-campus-overflow/pulls/96/reviews \
  --jq '.[] | [.user.login, .state, .submitted_at, (.body|length)] | @tsv'

# 全仓库行级意见，一次取全后按 PR 聚合
gh api "repos/hbuas-se-2026fall/cs2412-team05-campus-overflow/pulls/comments?per_page=100" \
  --jq '.[] | [.pull_request_url, .user.login] | @tsv' | sort | uniq -c

# 已合并 PR 清单（用于 AI 声明缺口核对）
gh api "repos/hbuas-se-2026fall/cs2412-team05-campus-overflow/pulls?state=closed&per_page=100" \
  --jq '.[] | select(.merged_at) | [.number, .user.login] | @tsv'

# 一键复核某账号的评审提交（含空正文重复提交），仓库内已提供脚本：
python3 scripts/review_audit.py --login pengyaoyang111 --prs 96,98,102,109
```

> 数据获取时间 2026-12-09 08:40（北京时间）。生成方式：逐 PR 抓 `reviews`、仓库级抓 `pulls/comments`，脚本汇总后再人工复核异常项（§6.4 第 1 条即由脚本比对时间戳发现）。

### 6.7 收盘复核（2026-12-09 20:00 北京时间）

§6.1–§6.6 的快照停在 12-09 08:40。此后 #111–#115 全部提交并推进，按同一口径补一次增量，只写可核对的事实：

| 项目 | 快照时（08:40） | 收盘时（20:00） |
| --- | --- | --- |
| 仍开启的 PR | #109、#110 | #109、#113、#114（#110/#111/#112/#115 已合并） |
| 快照后新增的评审提交 | 尚未产生 | 9 条，全部有正文（#110 两条、#111 一条、#112 两条、#113 两条、#114 一条、#115 一条；按人计 `zgabcd1` 4、`pengyaoyang111` 4、`Lin-Kaiyang2412` 1） |
| 新增空正文提交 | — | **0 条** |

复核方法同 §6.6。结论：空正文重复提交只在 12-03 01:03–01:40 那一批出现过（12 条，见 §6.4 第 1 条），此后未再发生；#112 的 Approve 与 #113/#114 的 Request changes 都带千字级正文。

---
*本文件随评审活动更新；数据快照时间见文首。*
