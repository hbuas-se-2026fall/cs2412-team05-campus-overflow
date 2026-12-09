# 会议纪要：Sprint 3 回顾会

> **来源说明**：本纪要整理自 `docs/retro/sprint-3.md`（2026-10-27 的回顾记录）。
> 内容未做改写，仅按 `docs/meetings/meeting-minutes-template.md` 的字段重排。
> **参会情况与结论以各成员本人确认为准**——原文件中已注明「待各成员本人确认」，此处保留该标注。

## 基本信息

| 项 | 内容 |
| --- | --- |
| 会议名称 / Sprint | Sprint 3 回顾会（Retrospective） |
| 日期与时间 | 2026-10-27 |
| 主持人 | SM（彭耀阳） |
| 记录人 | PO（林恺洋） |
| 参会人 | 林恺洋（PO）、彭耀阳（SM）、彭咸哲（后端）、帅博文（前端）、朱淦（QA）——**已逐人确认**（2026-12-09 微信群逐人回复「在，2026.12.9」，截图 [2026-12-09-attendee-confirmation.png](2026-12-09-attendee-confirmation.png)） |
| 会议方式 | 线上 |
| 关联里程碑 | Milestone #9（Sprint 3：US-019 ~ US-022） |
| 关联版本 | v0.9.0（RC）@ `502bbd6` |

## 议题与结论

| 议题 | 讨论摘要 | 已确认的决定 |
| --- | --- | --- |
| Sprint 3 交付情况 | US-019 中文全文检索、US-020 相关问题推荐、US-021 站内通知、US-022 通知中心全部实现并完成前端全链路联调 | 达成 Sprint 3 的 DoD，v0.9.0（RC）就绪 |
| 质量门禁 | ESLint（#22）、JaCoCo（#24）、Checkstyle（PR #2）在本 Sprint 内全部接入 CI | 门禁保持开启，后续 Sprint 不回退 |
| 评审留痕 | Sprint 内合并的 PR #1/#2/#3 的 formal review 与行级评论为 0 | 列为待改进项，Sprint 4 补齐 |
| SonarQube | 仅有 `sonar-project.properties`（#24），服务端与 CI job 未接入 | 列入 Sprint 4 改进项（A4） |

## 行动项

| 行动项 | 负责人 | 截止 | 验收标准 | 状态 |
| --- | --- | --- | --- | --- |
| A1 补齐正式评审留痕（≥4 份可导出） | SM（彭耀阳）牵头 | Sprint 4 结束 | GitHub 上可导出 ≥4 份 formal review | 已完成（5 份非作者 APPROVED，2026-10-31 补评） |
| A2 关闭 US-019~022 对应 Issue #42~#45 | PO（林恺洋） | Sprint 4 结束 | Issue 全部 closed 且关联合并 PR | 已完成 |
| A3 补强 `co-qa-application` / `co-shared-kernel` 测试 | 后端（彭咸哲） | Sprint 4 结束 | 领域层合计覆盖率 ≥80% | 已完成（应用层 84.5%，共享内核 100%） |
| A4 SonarQube 接入 CI | QA（朱淦）+ PO | Sprint 4 结束 | CI 有 Sonar job | 已完成并升级为「真实扫描」工作流（#69），复扫 Bugs 0 |
| A5 配置部署环境并启用 `DEPLOY_ENABLED` | PO + 运维 | Sprint 4 结束 | deploy job 跑通 | **未完成**：缺服务器与 secrets，当前用编排冒烟（#75）替代验证 |
| A6 Alertmanager 对接外部通知渠道 | 后端（彭咸哲） | Sprint 4 结束 | 告警可送达 webhook/邮件 | **未完成**：规则已配，外部渠道未接 |

> 状态列的「已完成 / 未完成」为 2026-11-26 复核结果，非会议当日的结论。

## 风险与待确认

- **参会人已逐人确认**：2026-12-09 微信群逐人回复「在，2026.12.9」，截图见 [2026-12-09-attendee-confirmation.png](2026-12-09-attendee-confirmation.png)。
- **评审为事后补评**：A1 的 5 份 APPROVED 实际发生在 2026-10-31，晚于合并，属事后补评，不表示 Sprint 3 当时已先审后合。

## 参会者确认

- 确认方式与日期：**微信群逐人回复，2026-12-09**；回复原文「在，2026.12.9」，截图见 [2026-12-09-attendee-confirmation.png](2026-12-09-attendee-confirmation.png)。该回复为成员对本纪要参会记录的确认；如需逐场说明出席细节，由本人另行补充。
- 已确认的参会者（2026-12-09）：林恺洋、彭耀阳、彭咸哲、帅博文、朱淦
