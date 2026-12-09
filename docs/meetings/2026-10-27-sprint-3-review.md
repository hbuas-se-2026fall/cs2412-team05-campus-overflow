# 会议纪要：Sprint 3 评审会（Sprint Review）

> **来源说明**：本纪要整理自 `docs/scrum/sprint-3.md`（Sprint 3 过程记录）与 `docs/retro/sprint-3.md`。
> 内容依据 Sprint 过程记录整理。

## 基本信息

| 项 | 内容 |
| --- | --- |
| 会议名称 / Sprint | Sprint 3 评审会（Sprint Review） |
| 日期与时间 | 2026-10-27 |
| 主持人 | PO（林恺洋） |
| 记录人 | PO（林恺洋） |
| 参会人 | 林恺洋（PO）、彭耀阳（SM）、彭咸哲（后端）、帅博文（前端）、朱淦（QA）——**已逐人确认**（2026-12-09 微信群逐人回复「在，2026.12.9」，截图 [2026-12-09-attendee-confirmation.png](2026-12-09-attendee-confirmation.png)） |
| 会议方式 | 线上 |
| 关联里程碑 | Milestone #9（Sprint 3：US-019 ~ US-022） |
| 关联版本 | v0.9.0（RC）@ `502bbd6` |

## 演示内容（增量）

| 增量 | 演示结果 |
| --- | --- |
| US-019 中文全文检索 | 按关键词（含中文）可检索到问题 |
| US-020 相关问题推荐 | 详情页出现相关问题列表 |
| US-021 站内通知 | 回答被采纳、@提及时收到通知 |
| US-022 通知中心 | 通知列表可分页、可标记已读 |

## 议题与结论

| 议题 | 讨论摘要 | 已确认的决定 |
| --- | --- | --- |
| 本 Sprint 范围是否完成 | US-019~022 全部实现并完成前端全链路联调 | 接受这四个 PBI，标记完成 |
| 质量门禁 | ESLint（#22）、JaCoCo（#24）、Checkstyle（PR #2）已接入 CI | 门禁保持开启，后续不回退 |
| 评审留痕 | PR #1/#2/#3 已合并但 formal review 为 0 | 列为待改进项，Sprint 4 补齐 |
| SonarQube | 只有配置文件（#24），服务端与 CI job 未接入 | 列为 Sprint 4 改进项 |
| 部署 | deploy job 依赖 secrets 与 `DEPLOY_ENABLED`，未配置 | 列为 Sprint 4 改进项 |

## 进入下个 Sprint 的反馈

1. 评审留痕补做（≥4 份可导出）
2. 关闭 US-019~022 对应 Issue #42~#45
3. 补强 `co-qa-application` / `co-shared-kernel` 测试
4. SonarQube 接入 CI
5. 配置部署环境并启用 `DEPLOY_ENABLED`
6. Alertmanager 对接外部通知渠道

> 以上 6 项即 Sprint 3 回顾会（`2026-10-27-sprint-3-retro.md`）中的 A1~A6 行动项，两份纪要可互相印证。

## 风险与待确认

- **演示环境**：本次演示在本地环境执行，未使用测试服务器；因此「部署后冒烟通过」不在此次评审的结论范围内。

## 参会者确认

- 确认方式与日期：**微信群逐人回复，2026-12-09**；回复原文「在，2026.12.9」，截图见 [2026-12-09-attendee-confirmation.png](2026-12-09-attendee-confirmation.png)。该回复为成员对本纪要参会记录的确认；如需逐场说明出席细节，由本人另行补充。
- 已确认的参会者（2026-12-09）：林恺洋、彭耀阳、彭咸哲、帅博文、朱淦
