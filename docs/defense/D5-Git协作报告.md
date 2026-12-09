# D5　Git / GitHub 协作报告

> 编制：2026-12-09　数据口径：GitHub REST API 与 `git` 实测，全部可复算
> 仓库：`hbuas-se-2026fall/cs2412-team05-campus-overflow`

## 一、仓库基本信息

| 项 | 值 |
| --- | --- |
| 仓库地址 | `github.com/hbuas-se-2026fall/cs2412-team05-campus-overflow` |
| 最终标签 | `v1.0-final`（答辩基线）；此前 `v1.0.0`、`v1.0.1` 已发布 |
| 默认分支 | `develop`；`main` 为发布分支 |
| `main` 保护规则 | 需要 **2 个** approve、**必须 CODEOWNERS 批准**、管理员也受限；无必过状态检查 |
| `develop` 保护规则 | 旧式分支保护（legacy protection）：需要 **1 个** approve、`enforce_admins=true`、允许 dismiss 过期评审 = false；CODEOWNERS 仅提示。注意本仓库**没有配置 rulesets**（`/rulesets` 与 `/rules/branches/develop` 均返回空数组），保护来自旧式设置，复核命令：`gh api repos/{owner}/{repo}/branches/develop/protection` |
| 提交总数（`develop`，含合并提交） | 报告编制时 **93**（合并提交 6、非合并 87）；最新值以 `git rev-list --count develop` 为准 |
| 合并的 PR 数 | **65**（截至 2026-12-09 11:30 实测；另有 2 个 PR 在审） |
| 关闭的 Issue 数 | **43 / 45**（95.6%） |

> 复核命令：`git rev-list --count develop`、`gh pr list --state merged --limit 500 --json number | jq length`、`gh issue list --state all --limit 500 --json state | jq 'group_by(.state) | map({state:.[0].state, n:length})'`

## 二、分支策略

GitHub Flow：`main` + 短生命周期的功能分支，全部改动经 PR 合入 `develop`，`develop` 再整体合入 `main` 作为发布基线。

命名规则（实际使用）：

| 前缀 | 用途 | 实例 |
| --- | --- | --- |
| `docs/` | 文档与交付材料 | `docs/checklist-refresh-1126`、`docs/defense-*` |
| `ci/` | 工作流与门禁 | `ci/t5-authz-evidence`、`ci/stack-smoke` |
| `fix/` | 缺陷修复 | `fix/sonar-real-bugs`、`fix/backend-image-jar-name` |
| `test/` | 补测试 | `test/reputation-domain-coverage` 等 8 个 |
| `feat/` | 功能 | `feat/e2e-playwright` |

## 三、提交规范

采用约定式提交（Conventional Commits），提交信息关联 Issue 或 PR 编号。典型示例：

```
fix(deploy): 后端镜像 COPY 的 jar 名错误导致空层，容器无法启动 (#67)
test(shared-kernel): 补共享内核单元测试，覆盖率 9.2% -> 100% (#83)
ci(verification): T5 接口级越权取证，逐项断言期望码 (#98)
docs(final): 答辩 PPT 补上 v1.0.1 标签与发布信息（#102）
```

## 四、成员贡献统计

统计口径：提交数取 `develop` 非合并提交（`git log --no-merges`）；PR 数为该账号作为作者的已合并 PR；Review 数为该账号在已合并 PR 上提交的评审事件（不含纯评论）。

| 成员 | 本人在册提交 | 合并 PR | 参与评审次数 | 主要负责模块 |
| --- | --- | --- | --- | --- |
| 林恺洋 `Lin-Kaiyang2412` | 34 | 30 | **30** | 需求与架构、交付文档、CI 与发布 |
| 朱淦 `zgabcd1` | 26 | 19 | **26** | 领域层补测、越权验收、证据归档 |
| 彭耀阳 `pengyaoyang111` | 14 | 13 | **27**（有效 13） | 过程证据、会议纪要、交付文档订正 |
| 彭咸哲 `lemonripe` | 10 | 1 | **14** | 后端四上下文实现 |
| 帅博文 `Borair` | 5 | 2 | **4** | 前端页面与交互 |

> 提交数与 PR 数均由 2026-12-09 的 GitHub API 实测：`/commits?sha=develop&author=<账号>`（逐页计数、只计非合并提交）与 `/pulls?state=closed`（按 `merged_at` 过滤）。与 12-03 的 SM 审计快照（33/26/11/7/6）存在差异，原因是此后又合并了若干 PR 与提交，**以本表为准**。
> PR 作者分布由 API 统计：67 个 PR 中林恺洋 32、朱淦 19、彭耀阳 13、帅博文 2、彭咸哲 1。
> **代码行数不作依据**（受格式化与自动生成代码影响大）。

### 一个必须说明的现象

彭咸哲与帅博文的**合并 PR 数明显偏低**（1 与 2），但他们在 `develop` 上有 11 与 7 次署名提交——

原因是前期代码以「直接提交到 develop」的方式进入，而非每人各自开 PR；S3 起才统一走「一事一分支 + PR + 评审」。这既是事实，也是本队评审规范执行偏晚的证据，第 8 节复盘里会写。

## 五、Code Review 情况

| 指标 | 数值 |
| --- | --- |
| 评审事件总数（剔除纯 `COMMENTED`） | **101** |
| 按评审人分布 | 林恺洋 30、彭耀阳 27（其中 **14 次正文为空**，有效 13）、朱淦 26、彭咸哲 14、帅博文 4 |
| 每个 PR 的评审人数分布 | 1 人评审 **53** 个、2 人 **8** 个、3 人 **1** 个 |
| 按月合并分布 | 10 月 11 个、11 月 39 个、12 月 12 个 |

### 有实质修改的评审示例（2 个）

| PR | 作者 | 评审人 | 评审意见摘要 | 作者的修改 |
| --- | --- | --- | --- | --- |
| #67 `fix(deploy)` | 林恺洋 | 朱淦 | 镜像 `COPY` 用固定 jar 名，而 Maven 产物名带版本号，BuildKit 对空 glob 不报错，导致镜像里没有 jar、容器启动即退出 | 改为确定文件名 + build/runtime 两阶段加 `test -s` 断言；补启动冒烟 |
| #96 `docs(final)` | 朱淦 | 彭耀阳 | 清单访谈状态仍只引用 #90 三份，而 #97 已新增 T-01；L-01 三句话已澄清为提问而非回答（#99 已更正） | 改为「4 份含原话 + L-01 待核实」，并保留 T3 逐人确认待补的说明 |

### 短板（如实记录）

- **多数 PR 只有 1 人评审**（12-09 快照：53/62 个），仅 1 个 PR 拿到 3 人评审；
- 彭耀阳的 27 次评审里有 **14 次是空正文重复提交**（同一 PR 连点到多个，已知现象，见 `docs/team/review-records.md`），按有效评审计为 13 次——这也是本表同时给两个数的原因；
- 评审集中在 PO 与 QA 两人（30 + 21 = 51 次），前端与后端开发者参与偏少；
- **7 个 PR 是合并后才补的评审**（S0–S2 期间），记录见 `docs/team/review-records.md`；#53 起改为先审后合。

## 六、提交时间分布

- 10 月：11 个 PR 合并（S0–S3 密集完成，10-22 ~ 10-30）；
- 11 月：39 个（补测试、修 Sonar、CI 门禁、证据归档）；
- 12 月：12 个（发布收尾、证据订正、E2E 落地）。

结论：**不是期末突击**——10 月完成主体功能，11 月补质量，12 月收口。但也说明质量工作在后期才被摆到前面（见复盘）。

## 七、协作问题复盘

**事故**：S0–S2 期间多个 PR 在合并后才补评审记录，导致 GitHub 上「正式 review 记录为 0」的 PR 有 7 个。

**原因**：分支保护到 S3 才真正生效；前期为了赶交付，采取了「先合后评」。合并后补评只能证明「事后有人看过」，证明不了「合并前经过评审」。

**处理**：建立 `docs/team/review-records.md` 逐条登记，并把 #53 之后全部改为先审后合；同时在 D2 报告与答辩材料中如实披露，不粉饰。

**预防**：把「至少 1 个非作者 Approve」写进团队约定与 `develop` 的旧式分支保护（已配置，见 §一 复核命令），**`main` 侧另要求 2 个 approve 且必须 CODEOWNERS 批准**；本仓库未使用 rulesets，年度复审时需注意这一差别。

## 八、复核方法

```bash
# 提交分布（按人）
git shortlog -sne --no-merges develop

# 已合并 PR 按作者统计
gh pr list --state merged --limit 500 --json author --jq '.[].author.login' | sort | uniq -c

# 每人评审次数
gh pr list --state merged --limit 500 --json number --jq '.[].number' \
  | xargs -I % gh api repos/{owner}/{repo}/pulls/%/reviews --jq '.[].user.login' | sort | uniq -c

# 提交时间分布
git log --no-merges --date=short --pretty=format:'%ad' develop | sort | uniq -c
```

> 本报告全部数字由 2026-12-09 的 API 实测生成，任何人可用上述命令复算；与仓库记录不符之处以命令输出为准。
