# Scrum Master 过程状态记录 · 2026-12-08

> 整理人：彭耀阳（`pengyaoyang111` / SM）。时间均为北京时间。
> 本记录依据 GitHub PR、正式评审、CI 运行结果与仓库文件核对得出，不替代真实会议纪要；文中所列"绿"仅指 CI 检查结论，不表示评审已通过或已合并。
> 系列前序：[2026-10-27](sm-process-status-2026-10-27.md)（旧个人仓库）、[2026-11-02](sm-process-status-2026-11-02.md)（组织仓库）。本文件为第三份，只记录**时点状态**，不追溯改写前两份的表述。

## 1. 核对基线

| 项目 | 本次核对结果 |
| --- | --- |
| 仓库 | `hbuas-se-2026fall/cs2412-team05-campus-overflow` |
| develop | `d94b4e23b`（2026-12-03 03:28Z，PR #98 合并后） |
| main | `3d5faed09`（v1.0.1 发布基线，2026-12-03 03:37Z） |
| 版本标签 | 6 个：`v0.1.0` `v0.2.0` `v0.3.0` `v0.9.0` `v1.0.0` `v1.0.1` |
| 最新发布 | `v1.0.1`，Release 发布于 2026-12-03T03:38:55Z |

`v1.0.1` 指向的 `3d5faed` 位于 **main 发布基线**，与当前 develop 为分叉关系（`git compare` 实测 ahead 2 / behind 35），不属于 `v0.1.0`~`v1.0.0` 那 5 个"develop 与 main 共同历史"上的标签。这一点在交付文档里的表述由 PR #106 同步。

## 2. 仓库活动量（截至本快照）

| 指标 | 数值 |
| --- | --- |
| PR 总数 | 61（编号 #1–#4、#49–#106；#5–#48 号段为 Issue） |
| 已合并 | 54 |
| 打开中 | 6 |
| 已关闭未合并 | 1（#71，作者自述判断有误并已由 #79 替代） |

已合并 PR 按作者分布：

| 作者 | 合并数 |
| --- | --- |
| `Lin-Kaiyang2412`（PO / 仓库管理员） | 27 |
| `zgabcd1`（Developer + QA） | 19 |
| `pengyaoyang111`（SM） | 5 |
| `Borair`（Developer） | 2 |
| `lemonripe`（Developer） | 1 |

**相对 2026-11-02 快照的增量**：新增合并 38 个（11-04 ×1、11-05 ×3、11-11 ×1、11-12 ×5、11-19 ×14、11-26 ×10、12-03 ×4）。其中 11-19 一批集中补齐各模块单元测试（#82–#88），11-26 一批集中补齐访谈、ADR-011、会议纪要与 AI 声明清单（#89–#95、#97、#99），12-03 一批为 develop→main 的 v1.0.1 发布基线同步与 T5 取证（#68、#96、#98、#100）。

## 3. 打开中的 6 个 PR（评审台账）

| PR | 标题 | 作者 | CI（容器构建/部署按预期 skipped） | 正式评审 |
| --- | --- | --- | --- | --- |
| [#101](https://github.com/hbuas-se-2026fall/cs2412-team05-campus-overflow/pull/101) | 新增 SM 过程核对记录（T2 贡献 + T3 纪要） | `pengyaoyang111` | 全绿（Backend / Frontend / SonarQube success） | 0 |
| [#102](https://github.com/hbuas-se-2026fall/cs2412-team05-campus-overflow/pull/102) | 答辩 PPT 补上 v1.0.1 标签与发布信息 | `Lin-Kaiyang2412` | 全绿 | 0 |
| [#103](https://github.com/hbuas-se-2026fall/cs2412-team05-campus-overflow/pull/103) | 修复角色承诺书断链并补链接完整性核对 | `pengyaoyang111` | 全绿 | 0 |
| [#104](https://github.com/hbuas-se-2026fall/cs2412-team05-campus-overflow/pull/104) | 补全 ADR 索引表漏记的 ADR-011 | `pengyaoyang111` | 全绿 | 0 |
| [#105](https://github.com/hbuas-se-2026fall/cs2412-team05-campus-overflow/pull/105) | 核对并订正本人 AI 使用声明缺口 | `pengyaoyang111` | 全绿 | 0 |
| [#106](https://github.com/hbuas-se-2026fall/cs2412-team05-campus-overflow/pull/106) | 同步 v1.0.1 发布标签到交付文档 | `pengyaoyang111` | 全绿 | 0 |

**这是当前唯一的结构性瓶颈**：6 个 PR 的 CI 全部通过，但正式评审数全部为 0。分支保护要求「≥1 名非作者 Approve」才能合并，而作者又不能自审，因此这 6 单的推进完全取决于评审人。SM 名下 5 单需 PO（`Lin-Kaiyang2412`）评审；PO 名下 #102 需 SM 或 QA 评审——**这一单 SM 可以评、也应该评**，避免出现"PO 评 SM、SM 不评 PO"的单向卡死。

## 4. 过程证据归档现状

| 类别 | 现状 |
| --- | --- |
| 会议纪要 | `docs/meetings/` 共 5 个文件：4 份实际纪要（Sprint 1 计划会、Sprint 3 评审会、Sprint 3 回顾会、Sprint 4 计划会）+ 1 份模板。相较 11-02 快照的"无 `docs/meetings/`"，已从 0 补齐到 4 份。 |
| 复盘 | `docs/retro/` 1 份（Sprint 3 回顾）；Sprint 0/1/2/4 的回顾内容并入 `docs/scrum/sprint-*.md` 的过程记录，未单独成文。 |
| 架构决策 | `docs/adr/` 共 13 个文件：编号 ADR `001`–`011` 共 11 份、指导书指定的 `ADR-002-package-structure.md` 1 份、`README.md` 索引。索引曾漏记 011，由 PR #104 修正。 |
| 验证证据 | `docs/verification/` 15 项：SonarQube 复扫（3）、编排冒烟（2）、QA 门禁与 T5 越权取证（3）、前端联调（1）、演示截图（5）、目录说明（1）。 |
| 测试与覆盖率 | `docs/reports/` 含 JaCoCo 各模块 HTML 报告与覆盖率汇总说明。 |

## 5. AI 使用声明核对（复算口径）

按关键词（`AI 使用说明` / `AI 编程助手` / `AI 辅助` / `Codex` / `Copilot` 等）比对 54 个已合并 PR 的正文，结果：

- **51 个**可检出 AI 参与表述；
- **3 个**未检出：`#96`、`#98`（作者 `zgabcd1`）、`#56`（作者 `lemonripe`）。

处理边界：AI 声明属**作者本人**对自身使用情况的陈述，SM 不代写、不代填。本人（SM）名下 5 个已合并 PR 中，`#54`、`#61`、`#99` 原本即有 AI 参与表述（措辞非"AI 使用说明"，被关键词检索漏判），`#66`、`#81` 已于 2026-12-08 在 PR 正文补录独立小节，核对过程见 PR #105。

## 6. 未闭合事项

| # | 事项 | 所需输入 | 完成条件 |
| --- | --- | --- | --- |
| 1 | 6 个 open PR 待评审 | PO 评 SM 名下 5 单；SM/QA 评 #102 | 各获得 ≥1 名非作者 Approve 并由有权限者合并 |
| 2 | 每日站会无记录 | 全体实际参会人 | 有日期、参会人、结论、行动项的可核实记录，或明确说明本项目未采用日站会并给出替代同步机制 |
| 3 | 纪要参会人逐人确认 | 各纪要参会人本人 | 确认方式与日期落库后，把"待确认"标注转为已确认 |
| 4 | 评审记录快照过期 | QA（`review-records.md` 维护人） | 刷新至当前 PR 总数；现文件仍为 2026-11-12 / 25 个 PR 的快照 |
| 5 | AI 声明缺口 3 例 | `zgabcd1`（#96 #98）、`lemonripe`（#56）本人 | 由作者本人在 PR 正文补声明；SM 不代填 |
| 6 | 交付文档 v1.0.1 标签链 | PR #106 评审与合并 | 合并后本项关闭 |

## 7. 复核方法（可复现）

以下脚本只读公开 API，任何人可独立复算本文第 2、3、5 节的数据：

```python
import json, urllib.request, collections

REPO = "hbuas-se-2026fall/cs2412-team05-campus-overflow"
H = {"User-Agent": "sm-status-audit", "Accept": "application/vnd.github+json"}

def api(path):
    req = urllib.request.Request("https://api.github.com/repos/" + REPO + path, headers=H)
    return json.load(urllib.request.urlopen(req))

prs = []
page = 1
while True:
    batch = api(f"/pulls?state=all&per_page=100&page={page}")
    if not batch:
        break
    prs += batch
    page += 1

merged = [p for p in prs if p.get("merged_at")]
openp  = [p for p in prs if p["state"] == "open"]
print("总数", len(prs), "| 已合并", len(merged), "| 打开中", len(openp))
print("合并按作者:", collections.Counter(p["user"]["login"] for p in merged).most_common())

for p in sorted(openp, key=lambda x: x["number"]):
    print(f"#{p['number']}", p["user"]["login"],
          "reviews=", len(api(f"/pulls/{p['number']}/reviews")))

KW = ("ai 使用说明", "ai 编程助手", "ai 辅助", "ai 参与声明", "codex", "copilot")
missing = [p["number"] for p in merged
           if not any(k in (p.get("body") or "").lower() for k in KW)]
print("未检出 AI 表述的已合并 PR:", sorted(missing))
```

预期输出：总数 61、已合并 54、打开中 6；6 个 open PR 的 `reviews` 均为 0；未检出 AI 表述为 `[56, 96, 98]`。

> 说明：CI 结论取自 `GET /commits/{head_sha}/check-runs`，本次 6 个 open PR 的 head 提交分别为 `97893a5`(#101)、`8f97856`(#102)、`0ef6597`(#103)、`74c536a`(#104)、`4215c0b`(#105)、`cf2ebe7`(#106)。

## 8. 本次改动的性质

- 仅新增本文件 1 个 Markdown，未修改任何既有文档、代码或配置，因此不改变前两份快照与 Sprint 记录的既有表述。
- 本 PR 的 CI 以其自身运行结果为准，不借用文中所引旧运行的结论。

## 9. AI 使用说明（按指导书 §9.3）

本记录的 PR/评审数据拉取、统计脚本与文字整理使用了 **AI 编程助手** 辅助，特此声明：

- **AI 参与**：复核脚本编写、GitHub API 数据拉取与汇总、表格排版与措辞整理；
- **本人决定**：核对口径（时点快照、不追溯改写历史）、纳入哪些指标、未闭合事项如何列示与定责、是否提交；
- **复核责任**：文中每一个数字（PR 总数、合并数、作者分布、CI 结论、标签数与提交号）均来自 GitHub 一手 API 输出，可现场运行 §7 脚本复现；答辩中可逐条说明来源。

如对任一表述有疑问，请在行级评论里追问。
