#!/usr/bin/env python3
"""校验「告警规则 / Prometheus 配置 / 运维手册」三处说法是否一致。

背景：`deploy/alert-rules.yml` 的每条规则、`deploy/prometheus*.yml` 的抓取与挂载、
`docs/ops/运维手册.md` §7.2 阈值表与 §7.4 告警表，是同一套告警的三种表述。任何一处
改动漏了另一处，症状都是「静默失效」——规则还在、面板还在，但永远不触发：

* 改了指标名（代码里重命名 `co_outbox_backlog`），规则表达式指向一个不存在的时序；
* 改了 `job_name`，规则里的 `job="campus-overflow"` 匹配不到任何目标；
* 某份 Prometheus 配置没写 `rule_files`，那个 profile 下一条规则都不加载；
* `rule_files` 指向的路径没被 compose 挂进容器，Prometheus 启动即报错退出；
* 手册表里写「持续 10 分钟」、规则里是 `for: 1m`，排查时按手册找问题找错方向。

本脚本用纯标准库（不依赖 PyYAML、不连 Prometheus）做 8 类静态断言，并为每类断言
配了反例自检——没有自检时，一次「全部通过」区分不了「真的没问题」和「校验逻辑写废了」。

只在仓库根目录执行：
    python3 scripts/check_alert_rules.py            # 校验，失败退出码 1
    python3 scripts/check_alert_rules.py --list     # 打印解析结果，便于人工核对
    python3 scripts/check_alert_rules.py --self-test

YAML 解析范围（有意为之的子集，够用即止）：映射、以 `- ` 开头的列表项、`|` 块标量、
单/双引号标量、行首注释与「空格+#」行内注释。本仓库这几份配置不含含 `#` 的字面量，
也不含锚点/别名/流式集合，因此不实现这些语法；遇到无法识别的结构会直接报错，而不是猜。
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

RULES_FILE = "deploy/alert-rules.yml"
MANUAL_FILE = "docs/ops/运维手册.md"
BACKEND = ROOT / "backend"

# 本仓库自定义指标的登记方式：代码里出现带引号的指标名（Micrometer 注册时的字符串）
CUSTOM_METRIC_RE = re.compile(r"\bco_[a-z0-9_]+")
QUOTED_RE = re.compile(r"\"(?:[^\"\\]|\\.)*\"")

SEVERITIES = ("critical", "warning", "info")

# 运维手册 §7.2 阈值表里允许出现、但不必被告警规则引用的指标（只做面板观测）
PANEL_ONLY = set()

DURATION_RE = re.compile(r"(\d+)(ms|s|m|h|d)")
# 表格里的条件既含阈值（`P95 > 500ms`）又含持续时长（`持续 10m`），只认后者
HOLD_RE = re.compile(r"持续\s*(\d+(?:\.\d+)?)(ms|s|m|h|d)")
UNIT_SECONDS = {"ms": 0.001, "s": 1, "m": 60, "h": 3600, "d": 86400}


# --------------------------------------------------------------------------- 通用解析


def strip_comment(line: str) -> str:
    """去掉行首注释与「空格 + #」行内注释；引号内的 # 保留。"""
    if line.lstrip().startswith("#"):
        return ""
    out, quote = [], None
    prev = ""
    for ch in line:
        if quote:
            out.append(ch)
            if ch == quote and prev != "\\":
                quote = None
        else:
            if ch in "\"'":
                quote = ch
                out.append(ch)
            elif ch == "#" and prev == " ":
                break
            else:
                out.append(ch)
        prev = ch
    return "".join(out).rstrip()


def unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1].replace('\\"', '"')
    return value


def parse_duration(text: str) -> float | None:
    """把 `1m` / `30s` / `1h30m` 解析成秒；解析不了返回 None。"""
    text = text.strip()
    if not text:
        return None
    total, pos = 0.0, 0
    for m in re.finditer(r"(\d+(?:\.\d+)?)(ms|s|m|h|d)", text):
        if m.start() != pos:
            return None
        total += float(m.group(1)) * UNIT_SECONDS[m.group(2)]
        pos = m.end()
    return total if pos == len(text) else None


def iter_lines(text: str):
    for number, raw in enumerate(text.splitlines(), 1):
        line = strip_comment(raw)
        if not line.strip():
            continue
        yield number, len(line) - len(line.lstrip(" ")), line.strip()


# ------------------------------------------------------------------ Prometheus 配置


def parse_prometheus(text: str) -> dict:
    """抽出 rule_files 列表与 scrape_configs 的 job_name 列表。"""
    section = None
    rule_files: list[str] = []
    jobs: list[str] = []
    for _, indent, body in iter_lines(text):
        if indent == 0 and not body.startswith("- "):
            section = body[:-1].strip() if body.endswith(":") else None
            continue
        if body.startswith("- "):
            item = body[2:].strip()
            if section == "rule_files":
                rule_files.append(unquote(item))
            elif section == "scrape_configs" and item.startswith("job_name:"):
                jobs.append(unquote(item.split(":", 1)[1]))
            continue
        if section == "scrape_configs" and body.startswith("job_name:"):
            jobs.append(unquote(body.split(":", 1)[1]))
    return {"rule_files": rule_files, "jobs": jobs}


def parse_mounts(compose_text: str) -> list[tuple[str, str]]:
    """抽出 compose 的 (宿主文件, 容器内目标路径) 挂载对；兼容列表写法与行内数组写法。"""
    pairs: list[tuple[str, str]] = []
    for raw in compose_text.splitlines():
        line = strip_comment(raw)
        if not line.strip():
            continue
        for token in re.findall(r"[\"']?([^\s\"',\[\]]+:[^\s\"',\[\]]+)[\"']?", line):
            parts = token.split(":")
            if len(parts) < 2:
                continue
            host, target = parts[0], parts[1]
            if not host.startswith("./") and not host.startswith("../"):
                continue
            if "/" not in target and not target.startswith("/"):
                continue
            pairs.append((host, target))
    return pairs


# ----------------------------------------------------------------------- 告警规则


FIELD_KEYS = ("severity", "component", "summary", "description", "runbook")


def parse_rules(text: str) -> list[dict]:
    """按本仓库固定缩进层级（2/4/6/8/10）解析 alert-rules.yml。

    返回的是「规则扁平列表」，每条带上所属 group 与 interval——后续断言只关心
    「这条规则说了什么」，不需要还原整棵 YAML 树。
    """
    rules: list[dict] = []
    current: dict | None = None
    rule: dict | None = None
    block_key: str | None = None
    block_indent = 0
    block_buf: list[str] = []

    def flush_block() -> None:
        nonlocal block_key, block_buf
        if block_key and rule is not None:
            rule[block_key] = " ".join(part.strip() for part in block_buf if part.strip())
        block_key, block_buf = None, []

    for number, indent, body in iter_lines(text):
        if block_key is not None and indent > block_indent:
            block_buf.append(body)
            continue
        if block_key is not None:
            flush_block()

        if indent == 2 and body.startswith("- name:"):
            current = {"name": unquote(body.split(":", 1)[1]), "interval": "1m"}
            rule = None
            continue
        if current is None:
            continue
        if indent == 4 and body.startswith("interval:"):
            current["interval"] = unquote(body.split(":", 1)[1])
            continue
        if indent == 4 and body == "rules:":
            continue
        if indent == 6 and body.startswith("- alert:"):
            rule = {
                "alert": unquote(body.split(":", 1)[1]),
                "group": current["name"],
                "interval": current["interval"],
                "line": number,
                "labels": {},
                "annotations": {},
            }
            rules.append(rule)
            continue
        if rule is None:
            continue
        if indent == 8:
            key, _, value = body.partition(":")
            key, value = key.strip(), value.strip()
            if key == "expr":
                if value in ("|", ">", "|-", ">-"):
                    block_key, block_indent = "expr", indent
                    block_buf = []
                else:
                    rule["expr"] = unquote(value)
            elif key == "for":
                rule["for"] = unquote(value)
            elif key in ("labels", "annotations"):
                rule["_section"] = key
            continue
        if indent == 10 and rule.get("_section") in ("labels", "annotations"):
            key, _, value = body.partition(":")
            rule[rule["_section"]][key.strip()] = unquote(value)
            continue
    flush_block()
    for item in rules:
        item.pop("_section", None)
    return rules


# --------------------------------------------------------------------- 手册文档


def parse_manual_table(manual: str) -> list[dict]:
    """解析 §7.4 的告警表：| `AlertName` | 触发条件 | 级别 |。"""
    rows: list[dict] = []
    in_section = False
    for raw in manual.splitlines():
        line = raw.strip()
        if line.startswith("### 7.4"):
            in_section = True
            continue
        if in_section and line.startswith("### "):
            break
        if not in_section or not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 3 or set(cells[0]) <= {"-", " "} or cells[0] in ("告警名",):
            continue
        name_match = re.fullmatch(r"`([A-Za-z0-9_]+)`", cells[0])
        if not name_match:
            continue
        rows.append({"alert": name_match.group(1), "condition": cells[1], "severity": cells[2].strip("` ")})
    return rows


def parse_metric_table(manual: str) -> list[str]:
    """解析 §7.2 阈值表的指标名（去掉标签选择器与函数包装）。"""
    metrics: list[str] = []
    in_section = False
    for raw in manual.splitlines():
        line = raw.strip()
        if line.startswith("### 7.2"):
            in_section = True
            continue
        if in_section and line.startswith("### "):
            break
        if not in_section or not line.startswith("| `"):
            continue
        cell = line.strip("|").split("|")[0].strip()
        m = re.match(r"`([a-z_][a-z0-9_]*)(?:\{[^`]*\})?`", cell)
        if m:
            metrics.append(m.group(1))
    return metrics


# ------------------------------------------------------------------------- 断言


def check_rules(rules: list[dict]) -> list[str]:
    problems: list[str] = []
    seen: dict[str, int] = {}
    for rule in rules:
        name = rule.get("alert", "<未命名>")
        if name in seen:
            problems.append(f"[规则] 告警名重复：`{name}`（第 {seen[name]} 行与第 {rule['line']} 行）")
        seen.setdefault(name, rule["line"])
        if not rule.get("expr"):
            problems.append(f"[规则] `{name}` 缺少 expr")
        severity = rule.get("labels", {}).get("severity")
        if severity not in SEVERITIES:
            problems.append(f"[规则] `{name}` 的 severity 为 `{severity}`，不在 {SEVERITIES} 中")
        if not rule.get("labels", {}).get("component"):
            problems.append(f"[规则] `{name}` 缺少 labels.component（告警分组与抑制规则依赖它）")
        annotations = rule.get("annotations", {})
        for key in ("summary", "description"):
            if not annotations.get(key):
                problems.append(f"[规则] `{name}` 缺少 annotations.{key}：告警卡片上会显示空白")
        period = parse_duration(rule.get("interval", "1m"))
        hold = parse_duration(rule.get("for", "0s"))
        if hold is None:
            problems.append(f"[规则] `{name}` 的 for 无法解析：`{rule.get('for')}`")
        elif period and hold % period != 0:
            problems.append(
                f"[规则] `{name}` 的 for={rule.get('for')} 不是求值周期 {rule.get('interval')} 的整数倍，"
                "实际生效时长会被取整到下一个周期"
            )
        elif hold == 0:
            problems.append(f"[规则] `{name}` 未写 for：单次抖动即告警")
    return problems


def check_job_labels(rules: list[dict], prom_jobs: set[str]) -> list[str]:
    problems: list[str] = []
    for rule in rules:
        for job in re.findall(r'job\s*=\s*"([^"]+)"', rule.get("expr", "")):
            if job not in prom_jobs:
                problems.append(
                    f"[规则] `{rule['alert']}` 引用 job=\"{job}\"，但没有任何 scrape_config 的 job_name 叫这个名字"
                )
    return problems


def check_custom_metrics(exprs: dict[str, str], backend_literals: str) -> list[str]:
    problems: list[str] = []
    for source, expr in exprs.items():
        for metric in sorted(set(CUSTOM_METRIC_RE.findall(expr))):
            if metric not in backend_literals:
                problems.append(f"[指标] {source} 引用 `{metric}`，但 backend 源码里没有同名登记（重命名后规则会静默失效）")
    return problems


def check_prometheus_configs(configs: dict[str, dict], mounts: dict[str, list[tuple[str, str]]]) -> list[str]:
    problems: list[str] = []
    mounted_targets = {target for pairs in mounts.values() for _, target in pairs}
    mounted_hosts = {host for pairs in mounts.values() for host, _ in pairs}
    for name, conf in configs.items():
        if not conf["rule_files"]:
            problems.append(f"[配置] {name} 没有 rule_files：该 profile 下告警规则一条都不会加载（面板照常，告警是哑的）")
        if not conf["jobs"]:
            problems.append(f"[配置] {name} 没有 scrape_configs.job_name：规则里的 job 选择器一个也匹配不到")
        for target in conf["rule_files"]:
            if target not in mounted_targets:
                problems.append(f"[配置] {name} 的 rule_files 指向 `{target}`，但没有任何 compose 把这个路径挂进容器")
        host = f"./{name.split('/')[-1]}"
        if host not in mounted_hosts:
            problems.append(f"[配置] {name} 没有被任何 compose 挂载：它可能是已经失效的配置")
    return problems


def check_rule_file_hosts(configs: dict[str, dict], mounts: dict[str, list[tuple[str, str]]]) -> list[str]:
    """rule_files 指向的宿主文件必须真实存在（拼错路径 ⇒ 容器启动失败）。"""
    problems: list[str] = []
    pairs = [pair for pairs in mounts.values() for pair in pairs]
    for name, conf in configs.items():
        for target in conf["rule_files"]:
            hosts = [host for host, tgt in pairs if tgt == target]
            for host in hosts:
                candidate = (ROOT / "deploy" / host).resolve()
                if not candidate.is_file():
                    problems.append(f"[配置] {name} 的 rule_files 挂载源 `{host}` 不存在")
    return problems


def check_manual(rules: list[dict], manual: str) -> list[str]:
    problems: list[str] = []
    rows = parse_manual_table(manual)
    doc_by_name = {row["alert"]: row for row in rows}
    rule_by_name = {rule["alert"]: rule for rule in rules}

    for name in rule_by_name:
        if name not in doc_by_name:
            problems.append(f"[手册] 规则 `{name}` 未出现在 §7.4 告警表：值班的人不知道它存在")
    for name in doc_by_name:
        if name not in rule_by_name:
            problems.append(f"[手册] §7.4 表里的 `{name}` 在 alert-rules.yml 中不存在（规则被删/改名后文档没跟）")
    for name in sorted(set(doc_by_name) & set(rule_by_name)):
        row, rule = doc_by_name[name], rule_by_name[name]
        severity = rule.get("labels", {}).get("severity", "")
        if row["severity"] != severity:
            problems.append(f"[手册] `{name}` 级别不一致：文档写 `{row['severity']}`，规则是 `{severity}`")
        hold = parse_duration(rule.get("for", "0s"))
        documented = HOLD_RE.search(row["condition"])
        if hold and not documented:
            problems.append(f"[手册] `{name}` 文档条件里没写持续时长，规则是 for={rule.get('for')}")
        elif hold and documented:
            doc_seconds = float(documented.group(1)) * UNIT_SECONDS[documented.group(2)]
            if abs(doc_seconds - hold) > 0.5:
                problems.append(
                    f"[手册] `{name}` 持续时长不一致：文档写 {documented.group(0)}，规则是 for={rule.get('for')}"
                )
        elif not hold and documented:
            problems.append(f"[手册] `{name}` 文档写了「持续 {documented.group(0)}」，规则里没有 for")

    # 条数断言：§7.4 有两处「N 条规则」的说法，都要和实际条数对齐
    for pattern in (r"共\s*(\d+)\s*条规则", r"(\d+)\s*条规则，分"):
        for m in re.finditer(pattern, manual):
            if int(m.group(1)) != len(rules):
                problems.append(f"[手册] 正文写「{m.group(0)}」，实际 alert-rules.yml 有 {len(rules)} 条")
    # 分组名：规则组名的短名必须在手册里出现过（弱断言，只防「整组被删没更新」）
    for group in sorted({rule["group"] for rule in rules}):
        short = group.replace("campus-overflow-", "")
        if short not in manual:
            problems.append(f"[手册] 规则组 `{group}` 在手册里没有任何说明")
    return problems


def check_metric_table(rules: list[dict], manual: str, panel_exprs: dict[str, str]) -> list[str]:
    problems: list[str] = []
    watched = " ".join(r.get("expr", "") for r in rules) + " " + " ".join(panel_exprs.values())
    for metric in parse_metric_table(manual):
        if metric in PANEL_ONLY:
            continue
        if metric not in watched:
            problems.append(f"[手册] §7.2 把 `{metric}` 列为需关注指标，但没有任何告警规则或面板在看它")
    return problems


def check_runbook_refs(rules: list[dict], manual: str) -> list[str]:
    problems: list[str] = []
    for rule in rules:
        ref = rule.get("annotations", {}).get("runbook")
        if not ref:
            continue
        path_part, _, section = ref.partition("§")
        target = (ROOT / path_part.strip()).resolve()
        if not target.is_file():
            problems.append(f"[规则] `{rule['alert']}` 的 runbook 指向不存在的文件：{path_part.strip()}")
            continue
        if section:
            number = re.match(r"(\d+)", section.strip())
            if number and not re.search(rf"^##\s*{number.group(1)}\.", target.read_text(encoding="utf-8"), re.M):
                problems.append(f"[规则] `{rule['alert']}` 的 runbook 指向 {path_part.strip()} §{number.group(1)}，该章节不存在")
    return problems


# --------------------------------------------------------------------- 装配


def load(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def load_prometheus_configs() -> dict[str, dict]:
    configs: dict[str, dict] = {}
    for path in sorted((ROOT / "deploy").glob("prometheus*.yml")):
        rel = path.relative_to(ROOT).as_posix()
        configs[rel] = parse_prometheus(path.read_text(encoding="utf-8"))
    return configs


def load_mounts() -> dict[str, list[tuple[str, str]]]:
    mounts: dict[str, list[tuple[str, str]]] = {}
    for path in sorted((ROOT / "deploy").glob("docker-compose*.yml")):
        rel = path.relative_to(ROOT).as_posix()
        mounts[rel] = parse_mounts(path.read_text(encoding="utf-8"))
    return mounts


def backend_metric_literals() -> str:
    chunks: list[str] = []
    for path in sorted(BACKEND.glob("**/src/main/**/*.java")):
        text = path.read_text(encoding="utf-8", errors="ignore")
        chunks.extend(QUOTED_RE.findall(text))
    return "\n".join(chunks)


def dashboard_exprs() -> dict[str, str]:
    exprs: dict[str, str] = {}
    for path in sorted((ROOT / "deploy" / "grafana" / "dashboards").glob("*.json")):
        text = path.read_text(encoding="utf-8")
        for index, m in enumerate(re.finditer(r'"expr"\s*:\s*"((?:[^"\\]|\\.)*)"', text), 1):
            exprs[f"面板 {path.name} 第 {index} 条查询"] = m.group(1).replace('\\"', '"')
    return exprs


def run_checks(configs, mounts, rules, manual, literals, panels) -> list[str]:
    problems: list[str] = []
    problems += check_rules(rules)
    problems += check_job_labels(rules, {job for conf in configs.values() for job in conf["jobs"]})
    problems += check_prometheus_configs(configs, mounts)
    problems += check_rule_file_hosts(configs, mounts)
    problems += check_manual(rules, manual)
    problems += check_metric_table(rules, manual, panels)
    problems += check_runbook_refs(rules, manual)
    exprs = {f"规则 `{rule['alert']}`": rule.get("expr", "") for rule in rules}
    exprs.update(panels)
    problems += check_custom_metrics(exprs, literals)
    return problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true", help="用内置反例证明断言有效")
    ap.add_argument("--list", action="store_true", help="打印解析结果")
    args = ap.parse_args()

    if args.self_test:
        return self_test()

    configs = load_prometheus_configs()
    mounts = load_mounts()
    rules = parse_rules(load(RULES_FILE))
    manual = load(MANUAL_FILE)
    literals = backend_metric_literals()
    panels = dashboard_exprs()

    if args.list:
        for rel, conf in configs.items():
            print(f"{rel}: jobs={conf['jobs']} rule_files={conf['rule_files']}")
        for rule in rules:
            print(f"  [{rule['group']}] {rule['alert']} for={rule.get('for', '—')} "
                  f"severity={rule['labels'].get('severity')}")
        print(f"手册 §7.2 指标：{parse_metric_table(manual)}")
        print(f"手册 §7.4 告警行数：{len(parse_manual_table(manual))}")
        print(f"Grafana 面板查询：{len(panels)} 条")

    problems = run_checks(configs, mounts, rules, manual, literals, panels)
    if problems:
        print(f"FAIL: {len(problems)} 处告警链路不一致", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        return 1
    print(f"OK: {len(rules)} 条告警规则 / {len(configs)} 份 Prometheus 配置 / "
          f"{len(parse_manual_table(manual))} 行手册表格三方一致")
    return 0


# --------------------------------------------------------------------- 自检


GOOD_PROM = """\
global:
  scrape_interval: 15s
rule_files:
  - /etc/prometheus/alert-rules.yml
scrape_configs:
  - job_name: campus-overflow
    static_configs:
      - targets: ["backend:8080"]
"""

GOOD_RULES = """\
groups:
  - name: campus-overflow-availability
    interval: 30s
    rules:
      - alert: BackendDown
        expr: up{job="campus-overflow"} == 0
        for: 1m
        labels:
          severity: critical
          component: backend
        annotations:
          summary: "后端不可达"
          description: "连续 1 分钟抓取失败"
"""

GOOD_MANUAL = """\
### 7.2 核心指标与阈值

| 指标 | 含义 | 正常 | 告警阈值 |
|---|---|---|---|
| `co_outbox_backlog` | 积压 | < 20 | **> 100 持续 5 分钟** |

### 7.4 告警规则

告警已落地，共 1 条规则，属于 availability 组。

| 告警名 | 触发条件 | 级别 |
|---|---|---|
| `BackendDown` | `up{job="campus-overflow"} == 0` 持续 1m | critical |
"""

GOOD_COMPOSE = """\
services:
  prometheus:
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml:ro
      - ./alert-rules.yml:/etc/prometheus/alert-rules.yml:ro
"""


def self_test() -> int:
    """每条断言都要在「故意的坏样本」上报出来，在「好样本」上保持沉默。"""
    failures: list[str] = []

    def expect(case: str, problems: list[str], needle: str) -> None:
        if not any(needle in p for p in problems):
            failures.append(f"{case}: 期望报出「{needle}」，实际 {problems}")

    def expect_clean(case: str, problems: list[str]) -> None:
        if problems:
            failures.append(f"{case}: 期望无问题，实际 {problems}")

    base_rules = parse_rules(GOOD_RULES)
    base_prom = {"deploy/prometheus.yml": parse_prometheus(GOOD_PROM)}
    base_mounts = {"deploy/docker-compose.yml": parse_mounts(GOOD_COMPOSE)}

    # 0) 好样本必须全绿，否则后面所有断言都可能是靠噪音通过的
    clean = run_checks(base_prom, base_mounts, base_rules, GOOD_MANUAL, '"co_outbox_backlog"',
                       {"面板 第 1 条": "co_outbox_backlog > 100"})
    expect_clean("好样本", clean)

    # 1) 告警名重复
    expect("重复告警名", check_rules(base_rules + [dict(base_rules[0])]), "告警名重复")

    # 2) 级别写错
    broken = parse_rules(GOOD_RULES.replace("severity: critical", "severity: severe"))
    expect("severity 非法", check_rules(broken), "severity 为 `severe`")

    # 3) job 选择器指向不存在的抓取目标
    broken = parse_rules(GOOD_RULES.replace('job="campus-overflow"', 'job="ghost"'))
    expect("job 名不存在", check_job_labels(broken, {"campus-overflow"}), "没有任何 scrape_config")

    # 4) 自定义指标在源码里没有登记（模拟重命名后的漏改）
    expect("指标未登记", check_custom_metrics({"规则 `X`": 'co_gone_metric > 0'}, '"co_outbox_backlog"'), "co_gone_metric")

    # 5) Prometheus 配置漏了 rule_files —— 本地 profile 的原始缺陷
    no_rules = {"deploy/prometheus.local.yml": parse_prometheus(GOOD_PROM.split("rule_files:")[0] + "scrape_configs:\n  - job_name: campus-overflow\n")}
    expect("缺少 rule_files", check_prometheus_configs(no_rules, base_mounts), "没有 rule_files")

    # 6) rule_files 指向的路径没被任何 compose 挂载
    bare_mounts = {"deploy/docker-compose.yml": parse_mounts(GOOD_COMPOSE.replace(
        "      - ./alert-rules.yml:/etc/prometheus/alert-rules.yml:ro\n", ""))}
    expect("规则文件未挂载", check_prometheus_configs(base_prom, bare_mounts), "没有任何 compose")

    # 7) 手册漏了一行告警
    expect("手册缺告警", check_manual(base_rules, GOOD_MANUAL.replace("| `BackendDown` |", "| `Gone` |")), "未出现在 §7.4")

    # 8) 手册级别不一致
    expect("手册级别不一致", check_manual(base_rules, GOOD_MANUAL.replace("| critical |", "| warning |")), "级别不一致")

    # 9) 手册漏写持续时长（ReputationLedgerMismatch 的原始缺陷）
    expect("手册缺持续时长",
           check_manual(base_rules, GOOD_MANUAL.replace("== 0` 持续 1m", "== 0`")),
           "没写持续时长")

    # 10) 手册条数说法过期
    expect("手册条数过期", check_manual(base_rules, GOOD_MANUAL.replace("共 1 条规则", "共 9 条规则")), "实际 alert-rules.yml 有 1 条")

    # 11) §7.2 列了没人看的指标
    expect("指标无人观测", check_metric_table(base_rules, GOOD_MANUAL, {}), "没有任何告警规则或面板在看它")

    # 12) runbook 指向不存在的文件
    with_runbook = parse_rules(GOOD_RULES.replace(
        '          description: "连续 1 分钟抓取失败"',
        '          description: "连续 1 分钟抓取失败"\n          runbook: "docs/ops/不存在的文件.md §8"'))
    expect("runbook 悬空", check_runbook_refs(with_runbook, GOOD_MANUAL), "不存在")

    if failures:
        for failure in failures:
            print(f"SELFTEST FAIL: {failure}", file=sys.stderr)
        return 1
    print("自检通过：12 类反例均能报出，好样本保持全绿。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
