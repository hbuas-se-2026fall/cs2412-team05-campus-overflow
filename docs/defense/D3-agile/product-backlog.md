# D3-C1　产品待办列表（Product Backlog）

> 来源：`docs/backlog/product-backlog-v1.md`（Lab 2 需求建模产出，逐条保留原始优先级与故事点）
> 估算刻度：Story Point ∈ {1, 2, 3, 5}（Fibonacci 子集），定义见 backlog 原文第 5 行
> 状态口径：Issues 关闭即完成；`US-024` / `US-025` 于 2026-12-11 按「一次性演练口径」验收关闭（#47 / #48），未计入完成点
> 优先级：P0 > P1 > P2（MoSCoW 的简化实现，P0=Must）

**合计 25 条用户故事、75 故事点；计入完成点 23 条 / 67 点（89.3%）；US-024 / US-025（8 点）已按演练口径关闭、不计入。**

## 按 Sprint 归并

| Sprint | 用户故事数 | 计划点 | 完成条数 | 完成点 | 完成率 |
| --- | --- | --- | --- | --- | --- |
| Sprint 0 | 2 | 5 | 2 | 5 | 100% |
| Sprint 4 | 4 | 14 | 2 | 6 | 43% |
| Sprint 1 | 9 | 23 | 9 | 23 | 100% |
| Sprint 2 | 6 | 20 | 6 | 20 | 100% |
| Sprint 3 | 4 | 13 | 4 | 13 | 100% |

> 说明：上表按每条用户故事在 backlog 中登记的“计划 Sprint”归并，与 GitHub Milestone `#6`~`#10` 的归属一致；
> 未采用逐日燃尽数据（仓库无此记录），D3-C2 各 Sprint 记录中不补画不存在的日粒度曲线。
> Sprint 4 的 `US-024` / `US-025` 已于 2026-12-11 关闭，但为与 D2 总结报告「完成点 67 / 75」口径一致，本表不计入完成条数（依据见文末注）。

## 完整待办列表

| ID | 用户故事 | 验收标准 | 优先级 | 故事点 | Sprint | 状态 | 负责人 | Issue |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| US-001 | 作为访客，我想注册并登录 CampusOverflow，以便使用问答功能 | 见 `docs/requirements/gherkin/` 对应场景 | P0 | 3 | Sprint 0 | 完成 | 彭咸哲 / 林恺洋 | #1 |
| US-002 | 作为学生，我想加入课程，以便在我的课程上下文中提问与浏览 | 见 `docs/requirements/gherkin/` 对应场景 | P0 | 2 | Sprint 0 | 完成 | 彭咸哲 / 林恺洋 | #1 |
| US-003 | 作为学生，我想提交选课申请并完善个人资料，以便管理课程身份 | 见 `docs/requirements/gherkin/` 对应场景 | P2 | 3 | Sprint 4（可选） | 完成 | 彭咸哲 / 林恺洋 | #2 |
| US-004 | 作为学生，我想发布问题（标题 10–150 字符、Markdown 正文、1–5 个标签），以便获得同学解答 | 见 `docs/requirements/gherkin/` 对应场景 | P0 | 5 | Sprint 1 | 完成 | 彭咸哲 / 帅博文 | #4 / #6 |
| US-005 | 作为学生，我想浏览问题列表并按标签/关键词筛选，以便找到感兴趣的问题 | 见 `docs/requirements/gherkin/` 对应场景 | P0 | 3 | Sprint 1 | 完成 | 彭咸哲 / 帅博文 | #6 |
| US-006 | 作为学生，我想查看问题详情与全部回答，以便了解最佳解答 | 见 `docs/requirements/gherkin/` 对应场景 | P0 | 2 | Sprint 1 | 完成 | 彭咸哲 / 帅博文 | #6 |
| US-007 | 作为学生，我想回答问题，以便帮助提问者 | 见 `docs/requirements/gherkin/` 对应场景 | P0 | 3 | Sprint 1 | 完成 | 彭咸哲 / 帅博文 | #4 / #6 |
| US-008 | 作为提问者，我想采纳一个回答为最佳答案（每题一次且不可更改），以便标记问题已解决 | 见 `docs/requirements/gherkin/` 对应场景 | P0 | 2 | Sprint 1 | 完成 | 彭咸哲 / 帅博文 | #4 / #6 |
| US-009 | 作为用户，我想对问题/回答投票（+1/−1，每人每内容一票，可改投），以便体现内容质量 | 见 `docs/requirements/gherkin/` 对应场景 | P0 | 2 | Sprint 1 | 完成 | 彭咸哲 / 帅博文 | #4 / #6 |
| US-010 | 作为用户，我想发表评论（最多一层回复），以便补充说明 | 见 `docs/requirements/gherkin/` 对应场景 | P0 | 1 | Sprint 1 | 完成 | 彭咸哲 / 帅博文 | #4 / #6 |
| US-011 | 作为用户，我想查看热门标签，以便发现热点话题 | 见 `docs/requirements/gherkin/` 对应场景 | P0 | 2 | Sprint 1 | 完成 | 彭咸哲 / 帅博文 | #6 |
| US-012 | 作为其他上下文服务，QaQueryApi 提供问题/答案只读查询，以便跨上下文协作（OHS/PL） | 见 `docs/requirements/gherkin/` 对应场景 | P0 | 3 | Sprint 1 | 完成 | 彭咸哲 / 帅博文 | #6 |
| US-013 | 作为用户，我的问答行为会自动结算声誉（采纳 +15、被赞 +10、被踩 −2，每日上限 200），以便激励高质量贡献 | 见 `docs/requirements/gherkin/` 对应场景 | P1 | 5 | Sprint 2 | 完成 | 彭咸哲 | #10 |
| US-014 | 作为用户，我会按采纳数与声誉获得徽章，以便获得社区认可 | 见 `docs/requirements/gherkin/` 对应场景 | P1 | 3 | Sprint 2 | 完成 | 彭咸哲 | #10 |
| US-015 | 作为提问者，我可以为问题发起悬赏（OPEN→AWARDED/EXPIRED），以便吸引高质量回答 | 见 `docs/requirements/gherkin/` 对应场景 | P1 | 3 | Sprint 2 | 完成 | 彭咸哲 | #10 |
| US-016 | 作为用户，我可以查看周/月/学期排行榜，以便了解社区活跃度 | 见 `docs/requirements/gherkin/` 对应场景 | P1 | 3 | Sprint 2 | 完成 | 彭咸哲 | #10 |
| US-017 | 作为用户，我可以查看声誉档案与流水明细，以便核对积分来源 | 见 `docs/requirements/gherkin/` 对应场景 | P1 | 3 | Sprint 2 | 完成 | 彭咸哲 | #10 |
| US-018 | 作为管理员，我可以执行声誉对账，以便保证账户余额=流水之和（FF-8） | 见 `docs/requirements/gherkin/` 对应场景 | P1 | 3 | Sprint 2 | 完成 | 彭咸哲 | #10 |
| US-019 | 作为用户，我可以按关键词（含中文）搜索问题，以便快速找到相关内容 | 见 `docs/requirements/gherkin/` 对应场景 | P1 | 5 | Sprint 3 | 完成 | 彭咸哲 / 帅博文 | #9 |
| US-020 | 作为用户，我可以在问题详情页看到相关问题推荐，以便扩展阅读 | 见 `docs/requirements/gherkin/` 对应场景 | P1 | 3 | Sprint 3 | 完成 | 彭咸哲 / 帅博文 | #9 |
| US-021 | 作为用户，我会收到站内通知（回答被采纳、@提及等），以便及时跟进 | 见 `docs/requirements/gherkin/` 对应场景 | P1 | 3 | Sprint 3 | 完成 | 彭咸哲 / 帅博文 | #9 |
| US-022 | 作为用户，我可以查看通知中心并标记已读，以便管理消息 | 见 `docs/requirements/gherkin/` 对应场景 | P1 | 2 | Sprint 3 | 完成 | 彭咸哲 / 帅博文 | #9 |
| US-023 | 作为团队，CI 按 Sprint 渐进开启单元测试/覆盖率/集成测试门禁，以便保持主分支绿色 | 见 `docs/requirements/gherkin/` 对应场景 | P1 | 3 | Sprint 4 | 完成 | 见角色承诺书 | #46 |
| US-024 | 作为运维者，我可以查看 Grafana 监控指标并处理告警，以便系统可观测 | 见 `docs/requirements/gherkin/` 对应场景 | P1 | 3 | Sprint 4 | 完成（演练口径） | 见角色承诺书 | #47 |
| US-025 | 作为管理员，我可以一键部署线上系统并依据运维手册运维，以便完成 v1.0 发布 | 见 `docs/requirements/gherkin/` 对应场景 | P1 | 5 | Sprint 4 | 完成（演练口径） | 见角色承诺书 | #48 |

## 说明

- 每条用户故事的验收标准以 `docs/requirements/gherkin/us-*.feature` 为准（8 个 feature 文件，覆盖 US-004/007/008/009/010/019 等核心链路）；
- 表格中“验收标准”一列不重复抄写场景，避免正文与 Gherkin 文件出现两份不一致的副本；
- 状态以 GitHub Issue 的 open/closed 为准，可用 `gh issue list --state all --limit 200` 复核；
- `US-024` / `US-025` 的关闭依据：run 48680034969（9 条告警规则全加载、BackendDown 90s 进入 firing / 30s resolved）与 run 48680422530（部署演练十步全绿、公网三条路径均 200），属**一次性公网实例演练**；常驻部署与 SLA 不在本次交付范围，故记「完成（演练口径）」、不计入完成点。
