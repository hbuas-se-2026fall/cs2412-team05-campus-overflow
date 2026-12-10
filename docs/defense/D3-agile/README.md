# D3　敏捷过程证据包 · 目录说明

> 对应模板 C。编制：SM 彭耀阳　复核：2026-12-10
> 本目录只放可回查的材料；缺什么、为什么缺，写在下面的「缺口」一节，不用补造的内容填满。

## 文件清单

| 文件 | 对应模板 | 内容 |
| --- | --- | --- |
| [`product-backlog.md`](product-backlog.md) | C1 产品待办列表 | 25 条用户故事、75 故事点，含验收标准出处、MoSCoW 优先级、Sprint 归属、负责人、Issue |
| [`sprint-1.md`](sprint-1.md) | C2 Sprint 记录 | 基本信息、计划会、待办、燃尽图、评审/回顾、出勤 |
| [`sprint-2.md`](sprint-2.md) | C2 | 同上；本 Sprint 无会议纪要，缺口如实标注 |
| [`sprint-3.md`](sprint-3.md) | C2 | 同上；评审会与回顾会有正式纪要，留痕最完整 |
| [`sprint-4.md`](sprint-4.md) | C2 | 同上；唯一未全额完成的 Sprint，缺口与原因写在评审结论 |
| [`standup.md`](standup.md) | C3 站会记录 | 实际执行方式（群内异步）、11 个可查证节点、与模板要求的差距 |
| [`timeline.md`](timeline.md) | C2/C3 索引 | Sprint 记录与群内同步的索引入口 |
| [`burndown/sprint-burndown.svg`](burndown/sprint-burndown.svg) | C2 燃尽图 | 按 Sprint 边界汇总的累计图，非日粒度 |
| [`burndown/sprint-burndown.png`](burndown/sprint-burndown.png) | — | 同上，供导出 PDF 时使用 |

## 数据口径

- **故事点**：刻度 {1,2,3,5}，25 条逐行相加 75 点，完成 67 点（89.3%）。出处 `docs/backlog/product-backlog-v1.md`。
- **Sprint 归属**：S0 5 点、S1 23 点、S2 20 点、S3 13 点、S4 14 点，合计 75。
  D2 报告表 2-2 把 S0 并入 S1 展示（S1 行写 28 点），四个 Sprint 合计仍为 75——两处是同一批故事的两种切分，不是矛盾。
- **燃尽图**：仓库没有逐日「剩余故事点」记录，因此只画 Sprint 边界的累计曲线，图内已注明。不补画日粒度曲线。
- **完成状态**：以 GitHub Issue 的 open/closed 为准（43/45 关闭）。

## 缺口（如实记录）

| 缺口 | 现状 | 处理 |
| --- | --- | --- |
| S1/S2/S4 的评审会纪要 | 参考草稿已备，会议日期与参会人未确认 | 待团队确认后按模板归档，**不倒签日期** |
| S1/S2/S4 的回顾会纪要 | 无草稿 | 若有真实记录可补；没有则维持「未留档」 |
| 看板截图 | 只有建板时一张 `docs/scrum/projects-board.png` | 无法补拍历史状态，不拿现状冒充 |
| 日粒度燃尽数据 | 未逐日记录 | 已用 Sprint 边界累计图替代并注明 |

## 复核入口

```bash
# 故事点与 Sprint 归属
grep -c "^| US-" docs/defense/D3-agile/product-backlog.md

# Issue 关闭情况
gh issue list --state all --limit 100 --json state | jq 'group_by(.state)|map({state:.[0].state,n:length})'

# 各 Sprint 的完成证据（提交是否存在）
git cat-file -e 7a974d4^{commit} && echo ok
```
