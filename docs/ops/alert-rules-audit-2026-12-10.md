# 告警链路一致性核对（2026-12-10）

> 范围：`deploy/alert-rules.yml`（规则）、`deploy/prometheus*.yml` + `deploy/docker-compose*.yml`（配置与挂载）、`docs/ops/运维手册.md` §7.2 / §7.4（人读的口径）。
> 对应 Issue：US-024（#47）「查看 Grafana 监控指标并处理告警」的文档与配置侧。
> 结论：**发现 1 处「告警静默失效」缺陷 + 2 处手册与规则口径不一致，均已修复**；新增 `scripts/check_alert_rules.py` 与独立 status check 防复发。

## 1. 为什么单看一份文件发现不了

同一套告警被写成三种表述：PromQL 在 `alert-rules.yml`，抓取与装载在 `prometheus*.yml` + compose 挂载，阈值与级别在运维手册的两张表里。三种表述各自都能「看起来正确」，但组合起来的失效是静默的：

- 规则写对了，`rule_files` 没声明 ⇒ 规则文件躺在容器里，一条都不加载，`/alerts` 永远为空；
- `rule_files` 声明了，compose 没挂载 ⇒ Prometheus 启动即 `error loading rules`；
- 手册写「持续 10 分钟」、规则写 `for: 1m` ⇒ 故障时按手册等 10 分钟才动手，或者反过来以为「已经过阈值了怎么没告警」；
- 指标在代码里改名 ⇒ 规则表达式指向不存在的时序，`expr` 恒为空集，告警永不触发，面板同样空白。

这四种症状在 Grafana 上都表现为「很安静」，与「系统确实没问题」不可区分。

## 2. 发现的问题

### 2.1 本地监控 profile 不加载任何告警规则（静默失效）

`deploy/docker-compose.local-monitoring.yml` 的用途是把 Prometheus 的抓取目标改成 `host.docker.internal:8080`，供本机调后端时看指标。核对时发现：

| 文件 | 现状（修复前） | 后果 |
|---|---|---|
| `deploy/prometheus.local.yml` | 只有 `global` 与 `scrape_configs`，**没有 `rule_files`** | 该 profile 下规则一条都不加载 |
| `deploy/docker-compose.local-monitoring.yml` | 只挂载 `prometheus.local.yml` | `alert-rules.yml` 不在容器里，即使声明了也读不到 |

运维手册 §7.4 给的验证命令正是 `curl -s localhost:9090/api/v1/rules | grep -c '"name"'`，在本地 profile 下会输出 `0`——按手册排查的人只会以为「规则没配」，不会想到是配置就少了一段。

**未启动容器实测**：本结论来自配置语义（`rule_files` 未声明 = 不加载规则；挂载缺失 = 文件不在容器内）与手册自带验证命令的预期输出，不是运行态取证。这一点在 §5 边界里再次声明。

### 2.2 手册与规则的持续时长口径不一致（2 处）

| 告警 | 规则实际 | 手册原文 | 处理 |
|---|---|---|---|
| `ReputationLedgerMismatch` | `for: 5m` | 表里只写「`> 0`（FF-8）」，无时长 | 补「持续 5m」 |
| `co_reputation_mismatches`（§7.2 行） | 同上 | 「恒应为 0，非 0 即数据损坏」 | 改为「恒应为 0；> 0 持续 5 分钟即数据损坏」 |
| `co_outbox_dead_letters`（§7.2 行） | `for: 1m` | 「> 0 立即人工介入」 | 改为「> 0 持续 1 分钟即人工介入」 |

「立即」与 `for: 1m` 不是笔误级别的差异：前者承诺的是「出现即响」，后者会被一个求值周期（30s）和 1 分钟 `for` 共同推迟。值班按「立即」判断，就会在告警没响的头一分钟里怀疑监控坏了。

## 3. 修复

1. `deploy/prometheus.local.yml`：补 `rule_files: /etc/prometheus/alert-rules.yml`，并在文件内注明「本地也要加载规则，否则面板正常、告警从来不响」。
2. `deploy/docker-compose.local-monitoring.yml`：补 `./alert-rules.yml:/etc/prometheus/alert-rules.yml:ro`，让覆盖层自身是自足的（不依赖主 compose 的同名挂载恰好还在）。
3. `docs/ops/运维手册.md`：§7.2 两行阈值、§7.4 一行触发条件按规则实际改写（见 2.2 表）。

**本地 profile 有意不写 `alerting:`**：手册给的启动命令是 `--no-deps prometheus`，Alertmanager 并不启动；声明一个指向 `alertmanager:9093` 的投递目标只会让每次告警都记一条投递失败日志。本地看 `/alerts` 状态即可，投递验证属于完整栈的事。

## 4. 新增校验：`scripts/check_alert_rules.py`

纯标准库（不依赖 PyYAML、不连 Prometheus），解析范围是有意收窄的 YAML 子集（映射 / `- ` 列表 / `|` 块标量 / 引号标量 / 注释），遇到无法识别的结构直接报错而不是猜。8 类断言：

| # | 断言 | 防的故障 |
|---|---|---|
| 1 | 告警名唯一；`severity ∈ {critical,warning,info}`；有 `component`、`summary`、`description`；`for` 是求值周期整数倍且非 0 | 告警卡片空白、按 severity 抑制失效、单次抖动即告警 |
| 2 | 规则 `expr` 里每个 `job="x"` 都必须是某个 `scrape_configs.job_name` | 改了 job 名，规则恒空 |
| 3 | `co_*` 自定义指标必须在 backend 源码里有同名带引号字面量 | 指标重命名后规则静默失效 |
| 4 | 每份 `deploy/prometheus*.yml` 都必须声明非空 `rule_files` | 2.1 的原始缺陷 |
| 5 | `rule_files` 的容器内路径必须被某份 compose 挂载，且挂载源文件存在 | 容器启动即失败 |
| 6 | 每份 Prometheus 配置都必须被某份 compose 挂载 | 死配置留在仓库里冒充「已配置」 |
| 7 | §7.4 告警表的名称集合、级别、持续时长与规则逐条一致；正文「N 条规则」与实际条数一致；每个规则组在手册里有说明 | 手册与规则漂移 |
| 8 | §7.2 列出的每个指标都必须被某条规则或某条面板查询引用 | 手册让看的指标，实际没人盯 |

另外校验 `annotations.runbook` 指向的文件与 `§N` 章节真实存在（目前只有 `BackendDown` 写了 runbook，指向 §8）。

`--self-test` 用 12 个反例（含好样本全绿、重复告警名、severity 非法、job 不存在、指标未登记、缺 `rule_files`、规则文件未挂载、手册缺行/级别不符/缺时长/条数过期、指标无人观测、runbook 悬空）证明断言不是摆设：

```bash
$ python3 scripts/check_alert_rules.py --self-test
自检通过：12 类反例均能报出，好样本保持全绿。

$ python3 scripts/check_alert_rules.py            # 修复前（首次实现）
FAIL: 4 处告警链路不一致
  - [配置] deploy/prometheus.local.yml 没有 rule_files：该 profile 下告警规则一条都不会加载（面板照常，告警是哑的）
  - [手册] `HighLatencyP95` 持续时长不一致：文档写 500ms，规则是 for=5m
  - [手册] `QuestionDetailP95Slow` 持续时长不一致：文档写 300ms，规则是 for=10m
  - [手册] `ReputationLedgerMismatch` 文档条件里没写持续时长，规则是 for=5m

$ python3 scripts/check_alert_rules.py            # 修复后
OK: 9 条告警规则 / 2 份 Prometheus 配置 / 9 行手册表格三方一致
```

中间两条是脚本自己把「阈值 500ms / 300ms」当成了持续时长读出来的假阳性，不是文档写错：表格单元格里同时有阈值与时长（`P95 > 500ms 持续 5m`），实现改为只认「持续 X」前缀。这个假阳性也写进了自检样本，防止逻辑回退。

## 5. 边界

- **静态校验，不替代运行态验证**：不启动 Prometheus、不跑 `promtool`、不验证规则是否真的触发。规则能加载 ≠ 阈值选得对；阈值合理性属评审范畴。
- 不验证 Alertmanager 的抑制/分组是否按预期生效，也不验证 Grafana 数据源可达——这两项由 `stack-smoke` 与线上告警演练覆盖。
- YAML 子集解析器不实现锚点/别名/流式集合；本仓库这三份配置不使用这些语法，未来若引入，脚本会明确报错而非静默漏解析。
- §7.2 与 §7.4 之间的阈值文字没有做交叉断言（两表表述形式差异太大），只断言了「§7.2 的指标确实有人在看」与「§7.4 与规则逐条一致」。

## 6. 复发防护

新增 `.github/workflows/ops-alert-rules.yml`：纯标准库、秒级，PR 上单独显示为一个 status check（与 `ci.yml` 的 JDK/Node 主链路解耦）。今后改规则、改抓取、改手册任一处，另一处没跟上就会红，报错里直接指出「哪条规则的哪一处不一致」。
