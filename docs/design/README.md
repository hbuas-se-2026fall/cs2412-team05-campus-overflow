# 设计文档索引（docs/design/）

《答辩资料模板》表 3 要求 `docs/design/` 存放架构图、ER 图、ADR 与接口文档。本仓库的设计材料实际分散在三个目录里，本页作为**统一入口**，不复制内容（避免两份变体互相打架）。

## 架构

| 内容 | 位置 |
| --- | --- |
| 四限界上下文与上下文映射 | [`../ddd/context-map.md`](../ddd/context-map.md) |
| 领域模型（聚合 / 实体 / 值对象 / 领域事件） | [`../ddd/domain-model.md`](../ddd/domain-model.md) |
| 统一语言术语表 | [`../ddd/ubiquitous-language.md`](../ddd/ubiquitous-language.md) |
| 事件风暴工作坊记录（2026-10-25） | [`../scrum/sprint-0.md`](../scrum/sprint-0.md) §7 |
| 架构理解笔记 | [`../notes/architecture.md`](../notes/architecture.md) |
| 模块分层与包结构 | [`../adr/ADR-002-package-structure.md`](../adr/ADR-002-package-structure.md) |

## 架构决策记录（ADR）

`docs/adr/` 共 12 份：ADR-001 模块化单体、002 事务性发件箱、003 服务端会话、004 声誉账本、005 中文全文检索、006 软删除、007 契约优先、008 领域与持久化分离、009 回答编辑不重建搜索索引、010 渐进式质量门禁、011 覆盖率门禁口径，另加 ADR-002 包结构补充件。

索引表见 [`../adr/README.md`](../adr/README.md)。

## 数据库设计

- 表结构以 Flyway 迁移脚本为准：[`../../backend/co-bootstrap/src/main/resources/db/migration/`](../../backend/co-bootstrap/src/main/resources/db/migration/) 与各上下文 `db/migration/` 目录；
- 关键表与索引的说明见 D2 报告 §4.3；
- **不另绘 ER 图**：报告与答辩材料引用迁移脚本，避免手绘图与真实 DDL 产生偏差；若评审要求图示，用迁移脚本生成，不手画。

## 接口文档

| 内容 | 位置 |
| --- | --- |
| Swagger UI（运行时） | `http://localhost:8080/swagger-ui.html` |
| Postman Collection | [`../postman/`](../postman/) |
| 错误码表 | [`../错误码.md`](../错误码.md) |
| 冒烟脚本 | [`../../http/auth.http`](../../http/auth.http) |
