# CampusOverflow 发布说明（Release Notes）

> 版本：v1.0-final（2026-12-11，答辩交付基线）· 含 v1.0.1（2026-11-19）与 v1.0.0（2026-10-30，Lab8 / Sprint 4 最终交付）首发说明
> 项目仓库：https://github.com/hbuas-se-2026fall/cs2412-team05-campus-overflow
> 文档版本：`docs/final/release-notes.md`
> 本说明面向最终答辩评审、部署运维与后续维护人员。

---

## v1.0-final（2026-12-11）· 答辩交付基线

> 在 v1.0.1 之上只做「运维闭环」与「交付复验」，**不改业务代码**：`2643bca` → `e41fa7e` 共 9 个提交、5 个文件，全部落在 CI 工作流、监控校验脚本与文档上。

### 交付增量

| 项 | 内容 |
| --- | --- |
| 监控告警闭环 | `scripts/check_monitoring_stack.py` 由「可选」改为硬断言，9 条告警规则全量加载校验；BackendDown 规则在 run 48680034969 实测 90s 进入 firing、30s 恢复（#131） |
| 部署演练 | `deploy-rehearsal.yml` 在真实主机跑完整交付十步，公网三条路径均 200（run 48680422530），属一次性实例演练，常驻部署与 SLA 不在范围（#132） |
| 合入主线 | develop 的 #131 / #132 经 #133 并入 `main`，标签 `v1.0-final` 打在合并提交 `e41fa7e` 上 |

### 交付物

- 测试基线：53 个单元测试类 / 297 条用例、1 个集成测试类 / 3 条、4 条 E2E、16 条接口级越权取证，全绿（详见 D4 测试报告）。
- 运维手册 v1.0 含故障处置共 402 行（`76301ee`）、一键部署流水线（`a6bc72c`）、9 条告警规则与 Alertmanager 配置（`3de9475`）。

---

## v1.0.1（2026-11-19）· 补丁版

> v1.0.0 已于 2026-10-30 发布并保留不动。v1.0.1 是其后两周的质量与交付修复，**不改变任何业务行为**。
> 不打 v1.0.0 的重标签：已发布的引用不动，符合「不重写已推送历史」的约定。

### 修复

| 问题 | 影响 | 修复 |
| --- | --- | --- |
| 后端镜像里没有 jar | `deploy/backend.Dockerfile` 的 `COPY` 用 `co-bootstrap-*.jar`，而实际产物是 `campus-overflow.jar`；BuildKit 对空 glob 不报错，构建「成功」但容器启动即 `Unable to access jarfile` | 改为确定文件名 + 在 build/runtime 两阶段加 `test -s` 断言（#67） |
| 两个 SonarQube Bug | ① `User` 邮箱正则嵌套量词（`java:S5998`，可被构造输入触发 ReDoS）；② `RedisQuestionListCache` 的 `60 + nextInt(15)` 整数溢出（`java:S2184`） | 正则拆成语义等价的两段并补对抗输入时序断言；常量改 `60L`（#79） |
| 悬赏并发可重复发布 | 应用层「先查后写」存在窗口，两个请求可同时通过检查 | 恢复数据库唯一约束 `uk_bounty_question_open`，冲突翻译为 `REP-2001`；迁移脚本先退款再关闭重复单（#76） |

### 工程质量

- **SonarQube 真实扫描落地**：在 runner 上现场起实例，扫完即销毁，不依赖外部账号（#69）。首次扫描 `coverage 33.8% / Bugs 2 / Smell 44`，可靠性 C。
- **复扫归零**：修复后复扫 `coverage 40.0% / Bugs 0 / Smell 43`，可靠性评级 **C → A**（#87 记录）。
- **领域层覆盖率补到 100%**：`co-qa-domain` / `co-identity-domain` / `co-discovery-domain` / `co-reputation-domain` / `co-shared-kernel` 全部 100%（#83~#86、#77、#80、#82）。
- **编排冒烟搬进本仓库**：`stack-smoke.yml` 在 runner 上真起四容器 + 监控三件套，证据自动回写 `docs/verification/`（#75）。

### 交付物

- `docs/adr/ADR-002-package-structure.md`：包结构与模块分层决策（指导书 Lab 4 指定）（#72）。
- `docs/ops/部署配置清单.md`：4 vars / 3 secrets 清单、一键配置命令、验收 5 步、6 类故障排查（#78）。
- `docs/final/final-delivery-checklist.md` §6 学术红线自查改为可核对写法（#73）。
- `docs/requirements/interviews/`：访谈提纲与记录模板（#74）。
- `docs/team/coverage-baseline.md` 按实测刷新（#88）。

### 已知未变

- **覆盖率口径**：全层 40.0% 仍低于 `sonar-project.properties` 声明的 `> 70`；领域层 100%。这是口径问题，处理方式见 `docs/verification/sonarqube-2026-11-11.md` §5。
- **部署**：`deploy` job 仍未执行过（缺服务器与 secrets），`stack-smoke` 证明的是「编排可运行」而非「已上线」。

---

## v1.0.0（2026-10-30）· 首发版

### 1. 版本摘要

CampusOverflow v1.0.0 是《软件工程》贯穿项目（Sprint 0–4，8 周）的**最终发布版本**。系统覆盖四个限界上下文（Identity / Q&A / Reputation / Discovery），实现了从注册登录、提问回答、投票评论、采纳结题到声誉结算、中文全文检索、站内通知、排行榜与悬赏的完整问答社区主链路，并通过 Docker Compose 一键部署与 GitHub Actions 全自动 CI/CD 交付。

| 项 | 值 |
|---|---|
| 发布时基线 | `develop` @ `a0fe901`（含 Lab1 文档补齐，PR #4）；此后已多次推进，最新以仓库 `develop` 为准 |
| 发布标签 | `v1.0.0` @ `026f2e5`（2026-10-30，final 文档同步提交 #51） |
| 默认分支 | `develop`（受保护） |
| 部署方式 | Docker Compose（本地）/ GitHub Actions `deploy` job（服务器，`DEPLOY_ENABLED` 控制） |

---

### 2. 版本标签链

| 标签 | 提交 | 日期 | 说明 |
|---|---|---|---|
| `v0.1.0` | `587e692` | 2026-10-25 | Sprint 0 基线：学生初始框架 + 团队章程/Backlog/架构文档就绪 |
| `v0.2.0` | `7a974d4` | 2026-10-27 | Sprint 1/2 增量：Q&A 回答与投票工作流实现 |
| `v0.3.0` | `ca38d40` | 2026-10-27 | Sprint 2 合入（PR #20）：QA 核心链路 + 悬赏 + 前端增强 |
| `v0.9.0` | `502bbd6` | 2026-10-27 | 发布候选：统一错误码（PR #3）、代码评审债务清理 |
| `v1.0.0` | `026f2e5` | 2026-10-30 | 正式发布：CODEOWNERS 强制评审 + final 文档同步（#51） |
| `v1.0.1` | `3d5faed` | 2026-12-03 | 补丁版发布：develop 合入 main 作为发布基线（#68），内容成文于 2026-11-19、标签实际打于 2026-12-03（Release 发布 03:38Z） |
| `v1.0-final` | `e41fa7e` | 2026-12-11 | 答辩交付基线：`main` 上的合并提交（#133），把 develop 的 #131（监控栈校验由「可选」改为硬断言）与 #132（部署演练：真实主机跑完整交付、公网可达）并入；测试数字取自同一代码的测试快照 `2643bca`，D4 测试报告与 D8 个人贡献声明均以此为准 |

> 前 5 个标签（`v0.1.0`~`v1.0.0`）均落在 `develop` 与 `main` 的共同历史上（`git tag --contains <sha>` 可核），于 2026-10-28 统一推送并建 GitHub Release。
> `v1.0.1` 单独说明：该标签指向 `main` 上的发布基线合并提交 `3d5faed`，与 `develop` 为分叉关系（合并前 `git compare` 实测 ahead 2 / behind 35），**不属于上述"共同历史"的 5 个标签**。按「不重写已推送历史」约定不打回 v1.0.0、也不移动已有标签。
> `v1.0-final` 说明：答辩交付用的最新标签，是 `main` 上的合并提交 `e41fa7e`（#133），两个父提交为 `main` 侧与 `develop` 的 `e170186`（#132）——即 develop 的 #131 / #132 由此并入 `main`，v1.0.1 与 develop 的分叉到此收敛。代码与 `develop` 同源，测试数字对应测试快照 `2643bca`。
> 上表提交号以 `git for-each-ref refs/tags --format='%(refname:short) %(objectname:short)'` 的输出为准——本表曾误记 `v0.1.0`/`v1.0.0` 的提交号，2026-11-26 按实际标签订正；`v1.0.1` 行于 2026-12-08 按同一方式补记，`v1.0-final` 行于 2026-12-11 补记（同标签同名的 Release 已发布，09:59Z）。

---

### 3. 变更摘要（按 Sprint）

#### Sprint 0（基线与环境）
- 导入学生初始框架（27 个 Maven 模块、107 个 TODO、38 个失败测试作为需求说明书）
- 团队章程 v1.0、产品 Backlog v1（25 条 US）、Story Map、Gherkin 验收场景（8 个 feature 文件）
- ADR 001–009 架构决策记录；DDD 上下文地图/领域模型/通用语言

#### Sprint 1（Q&A 核心）
- US-004~012：提问（标题 10–150 字符、Markdown 正文、1–5 标签）、列表浏览与筛选、详情与回答、采纳（每题一次不可更改）、投票（+1/−1 可改投）、评论、热门标签、`QaQueryApi` 只读查询（OHS/PL）
- 悬赏流程（OPEN→AWARDED/EXPIRED）与前端悬赏弹窗

#### Sprint 2（Reputation 声誉）
- US-013~018：声誉自动结算（采纳 +15、被赞 +10、被踩 −2、每日上限 200）、徽章、排行榜、声誉档案与流水、管理员对账（FF-8：账户余额=流水之和）
- 声誉只追加账本 + 对账机制（ADR-004）；事务性发件箱（ADR-002）保障跨上下文事件一致

#### Sprint 3（Discovery 发现）
- US-019~022：中文全文检索（MySQL ngram，`ngram-token-size=2`，ADR-005）、相关问题推荐、站内通知与通知中心（已读管理）
- 前端全链路联调（注册/提问/回答/采纳/通知/搜索/投票/评论/悬赏分页）

#### Sprint 4（打磨与发布）
- 工程质量：JaCoCo 覆盖率门禁（0.70 / 核心聚合 0.80，PR #24）、Checkstyle（PR #2）、ESLint `--max-warnings=0`（PR #22）、Testcontainers 端到端测试为 CI 硬门禁
- 可观测性：Prometheus 指标、9 条告警规则、Alertmanager、Grafana 面板（PR #26）
- CI/CD：镜像推送 GHCR + SSH 自动部署 + 部署后冒烟测试（PR #27）、堆叠 PR 全 base 触发修复（PR #28）
- 过程治理：CODEOWNERS 强制评审（main 合并需 SM/PO）、选课审批与个人资料（PR #31）、本地联调支持（PR #32）
- 文档交付：Postman Collection、前端交接文档、运维手册 v1.0、Lab1 交付补齐（PR #4）、最终交付文档（`docs/final/`）

---

### 4. 新特性速览（对照 Backlog US）

| 能力 | 用户故事 |
|---|---|
| 注册/登录/课程 | US-001 / US-002 / US-003（选课审批） |
| 提问/浏览/筛选 | US-004 / US-005 / US-006 |
| 回答/采纳/投票/评论 | US-007 / US-008 / US-009 / US-010 |
| 热门标签 | US-011 |
| 声誉/徽章/排行榜/对账 | US-013 / US-014 / US-016 / US-017 / US-018 |
| 悬赏 | US-015 |
| 搜索/相关推荐/通知 | US-019 / US-020 / US-021 / US-022 |
| 质量门禁/可观测性/部署 | US-023 / US-024 / US-025 |

---

### 5. 已知问题与限制

| # | 问题 | 影响 | 缓解/计划 |
|---|---|---|---|
| K1 | `deploy/docker-compose.yml` 中 `CO_FIELD_KEY` 带仓库内硬编码默认值 | 加密字段可被仓库读者解密 | 生产用 `deploy/.env` 覆盖；后续从 compose 移除默认值 |
| K2 | `SPRING_PROFILES_ACTIVE` 默认含 `demo` | 正式环境会写入演示数据 | 生产部署显式置 `prod`（见 runbook 4.4） |
| K3 | 单机 `docker compose` 部署，无多副本 | 无高可用，容器挂即不可用 | 课程场景可接受；**已为 7 个服务配置 `restart: unless-stopped`**（异常退出/宿主重启自动拉起，手动 `docker stop` 不触发），单机无多副本这一点不变 |
| K4 | 告警规则已配置但未接外部通知渠道 | 告警仅在 UI 可见 | `alertmanager.yml` 预留 webhook，接群机器人即可 |
| K5 | 悬赏边界场景未完全验证 | 积分不足、重复发布、到期结算 | QA 专用环境复测（见前端联调记录"待联合验收"） |
| K6 | 教师/学生越权接口未完全验证 | 悬赏发布、教师认证等受限 API 的越权拒绝 | QA 复测后关闭 Issue #11 |
| K7 | MySQL 密码仅首次初始化数据卷时生效 | 改密码易踩坑 | 见运维手册第 8 节 |
| K8 | 演示账号（教师 T2001 / 学生 2023001）仅本地使用 | 若误入正式环境会造成数据污染 | 正式部署使用 `prod` profile 与独立账号 |

---

### 6. 安装与升级

#### 6.1 全新安装

```bash
git clone https://github.com/hbuas-se-2026fall/cs2412-team05-campus-overflow.git
cd campus-overflow
# 本地应用栈
docker compose -f deploy/docker-compose.yml up -d --build
# 含监控栈
docker compose -f deploy/docker-compose.yml --profile observability up -d --build
```

详细步骤、环境要求与健康检查见 `docs/final/deployment-runbook.md`。

#### 6.2 从 v0.x 升级到 v1.0.0

1. 备份数据库（`mysqldump`，方法见 `docs/ops/运维手册.md` 5.3）
2. 拉取新版本代码/镜像，`docker compose up -d --remove-orphans`
3. Flyway 自动执行增量迁移（迁移默认不可逆，升级前必须备份）
4. 执行 runbook 第 5 节健康检查 7 项验证

---

### 7. 相关链接

- 演示脚本：`docs/final/demo-script.md`
- 验收清单：`docs/final/final-delivery-checklist.md`
- 部署运维：`docs/final/deployment-runbook.md`、`docs/ops/运维手册.md`
- 架构决策：`docs/adr/README.md`（ADR-001~010）
- 需求资产：`docs/backlog/product-backlog-v1.md`、`docs/requirements/gherkin/`
