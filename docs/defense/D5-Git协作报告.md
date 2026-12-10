# D5　Git / GitHub 协作报告

> 编制：SM 彭耀阳　数据口径：GitHub REST API 与 `git` 实测，2026-12-10 复核，全部可复算
> 仓库：`hbuas-se-2026fall/cs2412-team05-campus-overflow`

## 一、仓库基本信息

| 项 | 值 |
| --- | --- |
| 仓库地址 | `github.com/hbuas-se-2026fall/cs2412-team05-campus-overflow` |
| 最终标签 | **`v1.0-final` 尚未打**（模板 D7 要求，由 PO 在功能冻结后打）；当前最新为 `v1.0.1` @ `3d5faed`（2026-12-03） |
| 已有标签链 | `v0.1.0` → `v0.2.0` → `v0.3.0` → `v0.9.0` → `v1.0.0` → `v1.0.1`，均可在 `git for-each-ref refs/tags` 复核 |
| 默认分支 | `develop`（`main` 同时存在，作为发布分支） |
| 分支保护 | `develop` 与 `main` 均为 protected（`GET /branches` 的 `protected` 字段为 true） |
| 保护规则详情 | **当前账号读不到**：成员权限为 `push`（`admin=false`），`GET /branches/develop/protection` 返回 404。具体审批人数由管理员在网页端配置，需管理员截图佐证；可观测的间接证据是 PR 的 `mergeable_state=blocked`，说明至少需要 1 个非作者 approve |
| 提交总数（`develop`） | **101**（合并提交 6、非合并 95） |
| 合并的 PR 数 | **70**（另有 9 个 open、1 个 closed 未合并） |
| 关闭的 Issue 数 | **43 / 45**（95.6%） |

> 复核命令：`git rev-list --count develop`、`git rev-list --merges --count develop`、`gh pr list --state merged --limit 500 --json number | jq length`、`gh issue list --state all --limit 500 --json state | jq 'group_by(.state)|map({state:.[0].state,n:length})'`。
> **关于保护规则的说明**：上一版报告写的「main 需 2 个 approve、必须 CODEOWNERS」无法用成员账号复算，本版不再写死数值，改为标注「需管理员截图」。评委若用 `gh api` 复核会得到 404，那是权限所致，不是没有保护——`protected=true` 可以直接看到。

## 二、分支策略

GitHub Flow：`develop` 为集成分支，短生命周期分支经 PR 合入；`main` 作为发布基线。

命名规则（实际使用，共 80 个分支）：

| 前缀 | 用途 | 实例 |
| --- | --- | --- |
| `docs/` | 文档与交付材料 | `docs/defense-package`、`docs/review-records-recount` |
| `ci/` | 工作流与门禁 | `ci/stack-smoke`、`ci/t5-authz-evidence` |
| `fix/` | 缺陷修复 | `fix/sonar-real-bugs`、`fix/backend-image-jar-name` |
| `test/` | 补测试 | `test/reputation-domain-coverage` 等 8 个 |
| `feat/` | 功能 | `feat/e2e-playwright`、`feat/answer-moderation-ui` |

## 三、提交规范

采用约定式提交（Conventional Commits），提交信息关联 Issue 或 PR 编号：

```
fix(deploy): 后端镜像 COPY 的 jar 名错误导致空层，容器无法启动 (#67)
test(shared-kernel): 补共享内核单元测试，覆盖率 9.2% -> 100% (#83)
ci(verification): T5 接口级越权取证，逐项断言期望码 (#98)
fix(ci): 冒烟证据回写从未成功过，修浅克隆导致的推送拒绝 (#125)
```

## 四、成员贡献统计

统计口径：

- **提交数**取 `develop` 非合并提交，按邮箱归并同一人的多种署名（`EricShuai` 的 `+Borair@users.noreply.github.com` 与 `zgabcd1` 的第二个署名都计入本人）；
- **合并 PR** 为该账号作为作者且 `merged_at` 非空的 PR；
- **评审事件**为该账号在已合并 PR 上提交的 review 次数（含重复提交）；
- **有效评审**按 PR 去重：同一 PR 上多次 review 只算 1 次，且要求正文非空或状态为 APPROVED / CHANGES_REQUESTED。

| 成员 | 提交数（不含合并） | 合并 PR | 评审事件 | 有效评审（按 PR） | 主要负责模块 |
| --- | --- | --- | --- | --- | --- |
| 林恺洋 `Lin-Kaiyang2412` | **36** | **31** | **34** | 34 | 需求与架构、交付文档、CI 与发布 |
| 朱淦 `zgabcd1` | **26** | **19** | **31** | 22 | 领域层补测、越权验收、证据归档 |
| 彭耀阳 `pengyaoyang111` | **18** | **17** | **28** | 11 | 过程证据、会议纪要、交付文档订正 |
| 彭咸哲 `lemonripe` | **10** | 1 | 13 | 13 | 后端四上下文实现 |
| 帅博文 `Borair` | **5** | 2 | 5 | 3 | 前端页面与交互 |
| 合计 | **95** | **70** | **111** | 83 | — |

> 与 2026-12-09 版本（93 提交 / 65 PR）的差异来自此后合并的 PR 与提交，**以本表为准**。
> 代码行数不作依据（受格式化与自动生成代码影响大）。

### 一个必须说明的现象

彭咸哲与帅博文的**合并 PR 数明显偏低**（1 与 2），但他们在 `develop` 上有 10 与 5 次署名提交。

原因是前期代码以「直接提交到 develop」的方式进入，而非每人各自开 PR；S3 起才统一走「一事一分支 + PR + 评审」。这既是事实，也是本队评审规范执行偏晚的证据，第 7 节复盘里会写。

反过来，彭咸哲的 13 次评审全部有效（13/13），说明他虽少开 PR，但在评审环节并不缺席。

## 五、Code Review 情况

| 指标 | 数值 |
| --- | --- |
| 评审事件总数 | **111** |
| 有效评审（按 PR 去重） | **83** |
| 按评审人分布（事件 / 有效） | 林恺洋 34/34、朱淦 31/22、彭耀阳 28/11、彭咸哲 13/13、帅博文 5/3 |
| 每个 PR 的评审人数分布 | 1 人 **57** 个、2 人 **12** 个、3 人 **1** 个 |
| 按月合并分布 | 10 月 11 个、11 月 39 个、12 月 20 个 |

### 有实质修改的评审示例（2 个）

| PR | 作者 | 评审人 | 评审意见摘要 | 作者的修改 |
| --- | --- | --- | --- | --- |
| #67 `fix(deploy)` | 林恺洋 | 朱淦 | 镜像 `COPY` 用固定 jar 名，而 Maven 产物名带版本号，BuildKit 对空 glob 不报错，导致镜像里没有 jar、容器启动即退出 | 改为确定文件名 + build/runtime 两阶段加 `test -s` 断言；补启动冒烟 |
| #96 `docs(final)` | 朱淦 | 彭耀阳 | 清单访谈状态仍只引用 #90 三份，而 #97 已新增 T-01；L-01 三句话已澄清为提问而非回答（#99 已更正） | 改为「4 份含原话 + L-01 待核实」，并保留 T3 逐人确认待补的说明 |

### 短板（如实记录）

- **多数 PR 只有 1 人评审**（70 个已合并 PR 中 57 个），仅 1 个 PR 拿到 3 人评审；
- 彭耀阳的 28 次评审事件里只有 11 个 PR 留下实质意见，其余是重复提交或空正文——同一 PR 连点多次的已知现象，见 `docs/team/review-records.md`；
- 评审集中在 PO 与 QA（34 + 31 = 65 次事件），前端与后端开发者参与偏少；
- **7 个 PR 是合并后才补的评审**（S0–S2 期间），记录见 `docs/team/review-records.md`；#53 起改为先审后合。

## 六、提交时间分布

提交（非合并，按作者日期）与 PR 合并（按 `merged_at`）分开看：

| 月份 | 提交数 | 合并 PR 数 | 主要工作 |
| --- | --- | --- | --- |
| 2026-10 | 39 | 11 | S0–S3 功能主体（提问/回答/投票/采纳/声誉/检索/通知） |
| 2026-11 | 37 | 39 | 补测试、修 Sonar、CI 门禁、证据归档 |
| 2026-12 | 19 | 20 | 发布收尾、证据订正、E2E、文档与契约核对 |

结论：**不是期末突击**——10 月完成主体功能，11 月补质量，12 月收口。但也说明质量工作在后期才被摆到前面（见复盘）。

> 模板要求附 GitHub Insights 的 Contributors / Commit activity 截图。仓库为 public，截图可由评委直接打开 Insights 复核；本报告不贴截图，避免截图与数据表两处不一致时无法判断以谁为准。

## 七、协作问题复盘

### 案例一：同一文件被两个 PR 大改，产生无法自动合并的冲突（#109）

**现象**：PR #109 对 `docs/final/final-delivery-checklist.md` 做了整文件重排（`b6aaff78`），此后另一个 PR 又改了同一文件；#109 长期未合并，最终 `mergeable_state=dirty`，GitHub 无法自动合并。

**原因**：大范围重排与后续的小修改落在同一文件、同一区段；重排 PR 的生命周期过长（超过两周），期间基线一直在动。

**处理**：在 PR 评论里定位冲突文件与区段，给出「以 `develop` 当前版本为基线，重新套用 #109 的重排」的方案，而不是强行 rebase——强行 rebase 会把后续修改覆盖掉。合并动作留给 PO。

**预防**：① 整文件重排类 PR 当天开、当天合，不跨 Sprint；② 同一文件同一时间只允许一个 PR 改，冲突时后来者等前者；③ 大改前先在 Issue 里说明范围，避免两人同时动同一段。

### 案例二：先合后评，评审记录无法证明「合并前看过」

**现象**：S0–S2 期间 7 个 PR 在合并后才补评审记录，GitHub 上「正式 review 为 0」的已合并 PR 有 7 个。

**原因**：分支保护到 S3 才真正生效；前期为赶交付采取「先合后评」。

**处理**：建立 `docs/team/review-records.md` 逐条登记，并把 #53 之后全部改为先审后合；在 D2 与答辩材料中如实披露。

**预防**：「至少 1 个非作者 Approve」写进团队约定与 `develop` 保护规则；`main` 侧由管理员另配更严格规则（具体数值需管理员截图，见 §一）。

## 八、复核方法

```bash
# 提交分布（按人，邮箱归并前）
git shortlog -sne --no-merges develop

# 已合并 PR 按作者统计
gh pr list --state merged --limit 500 --json author --jq '.[].author.login' | sort | uniq -c

# 每人评审次数
gh pr list --state merged --limit 500 --json number --jq '.[].number' \
  | xargs -I % gh api repos/{owner}/{repo}/pulls/%/reviews --jq '.[].user.login' | sort | uniq -c

# 提交时间分布
git log --no-merges --date=format:'%Y-%m' --pretty=format:'%ad' develop | sort | uniq -c

# 标签链
git for-each-ref refs/tags --format='%(refname:short) %(objectname:short) %(creatordate:short)'
```

> 本报告数字由 2026-12-10 的 API 与 git 实测生成；与仓库记录不符之处以命令输出为准。
