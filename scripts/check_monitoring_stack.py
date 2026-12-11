#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""监控栈验收检查：指标抓取 / 面板 provision / 告警加载与闭环（US-024 / Issue #47）

为什么需要：
    `.github/workflows/stack-smoke.yml` 里原先的「校验监控栈（可选）」只 curl 三个
    /-/ready 把状态码写进 evidence，且带 `continue-on-error: true` —— 即使全红也不阻断。
    于是「grafana_health=200」能证明容器起来了，却不能证明三件事：

      1. Prometheus 真的抓到了后端的指标（up==1 只是抓取成功，不等于有业务样本）
      2. deploy/alert-rules.yml 里的规则真的被加载（挂载路径写错时 Prometheus 照常 ready）
      3. 告警真的能触发、真的能恢复（「处理告警」不是看一张面板截图）

    US-024「查看 Grafana 监控指标并处理告警」缺的正是这三件事。本脚本把它们变成可断言
    的检查项，任一不满足即以非 0 退出，让这个 step 真正具备阻断能力。

`--induce` 会停掉 backend 容器、等 BackendDown 进入 firing、再拉起等它回到 resolved：
「处理告警」因此走的是 pending → firing → resolved 的完整状态机，而不是一张截图。

用法（在 `docker compose --profile observability` 已起来的环境里执行）：

    python3 scripts/check_monitoring_stack.py
    python3 scripts/check_monitoring_stack.py --induce --compose deploy/docker-compose.yml

退出码：0 全部通过；1 存在失败项；2 环境不可达（连不上 Prometheus）。
"""

from __future__ import annotations

import argparse
import base64
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

DEFAULT_PROM = "http://localhost:9090"
DEFAULT_GRAFANA = "http://localhost:3000"
DEFAULT_ALERTMANAGER = "http://localhost:9093"
DASHBOARD_UID = "campus-overflow"
# 至少要有这么多块面板，才算「面板真的 provision 进来了」而不是空壳 dashboard
MIN_PANELS = 8
# 告警闭环的等待上限：BackendDown 的 for 是 1m，求值周期 30s，留足两轮余量
FIRING_TIMEOUT = 180
RESOLVED_TIMEOUT = 180


class Unreachable(Exception):
    """目标服务连不上（区别于「连上了但断言不通过」）。"""


# --------------------------------------------------------------------------- HTTP

def _get(url: str, auth: tuple[str, str] | None = None, timeout: int = 15) -> dict:
    req = urllib.request.Request(url)
    if auth:
        raw = f"{auth[0]}:{auth[1]}".encode()
        req.add_header("Authorization", "Basic " + base64.b64encode(raw).decode())
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode() or "{}")


def _text(url: str, timeout: int = 15) -> str:
    """读纯文本响应。Prometheus 的 /-/ready 是 `Prometheus Server is Ready.`，
    不是 JSON —— 按 JSON 解析会得到 `Expecting value: line 1 column 1`，
    把一个「服务其实是好的」环境误报成不可达（#131 第一次运行就是这么红的）。
    """
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return r.read().decode()


def prom_query(base: str, expr: str) -> list[dict]:
    data = _get(f"{base}/api/v1/query?query={urllib.parse.quote(expr)}")
    if data.get("status") != "success":
        raise Unreachable(f"Prometheus 查询失败：{data}")
    return data["data"]["result"]


def norm_alert(a: dict) -> dict:
    """把一条 /api/v1/alerts 条目归一成带 `name` 的形状（纯函数，便于自检）。"""
    item = dict(a)
    item["name"] = a.get("name") or (a.get("labels") or {}).get("alertname") or "?"
    return item


def prom_alerts(base: str) -> list[dict]:
    """读 /api/v1/alerts，并把告警名归一成 `name`。

    `/api/v1/alerts` 的条目**没有 `name` 字段**，告警名在 `labels.alertname`；
    `name` 只出现在 `/api/v1/rules` 里。按 `a.get("name")` 判定会恒得到 None，
    于是「有没有 BackendDown firing」永远为假、「已恢复」永远为真 ——
    #131 的第三次运行就是这么红的：日志里明明写着 `alerts=['None=firing']`，
    告警已经 firing 了，只是名字没读出来。
    """
    data = _get(f"{base}/api/v1/alerts")
    return [norm_alert(a) for a in data.get("data", {}).get("alerts", [])]


def prom_rules(base: str) -> list[str]:
    """返回 Prometheus 已加载的全部 alertname。"""
    data = _get(f"{base}/api/v1/rules?type=alert")
    names: list[str] = []
    for group in data.get("data", {}).get("groups", []):
        for rule in group.get("rules", []):
            if rule.get("type") == "alerting" and rule.get("name"):
                names.append(rule["name"])
    return names


def am_alerts(base: str) -> list[dict]:
    return _get(f"{base}/api/v2/alerts")


def grafana_health(base: str) -> dict:
    return _get(f"{base}/api/health")


def grafana_dashboard(base: str, uid: str, password: str) -> dict:
    return _get(f"{base}/api/dashboards/uid/{uid}", auth=("admin", password))


# ------------------------------------------------------------------ 规则文件解析

ALERT_RE = re.compile(r"^\s*-\s*alert:\s*([A-Za-z0-9_]+)\s*$", re.MULTILINE)


def expected_alerts(rule_file: str) -> list[str]:
    """从 deploy/alert-rules.yml 读出应加载的 alertname。

    不写死清单：规则增删时脚本跟着走，避免「脚本说 8 条、文件里 9 条」这种只在一处
    对得上的口径分裂。
    """
    with open(rule_file, encoding="utf-8") as f:
        return ALERT_RE.findall(f.read())


# --------------------------------------------------------------------- 断言收集

def check(name: str, ok: bool, detail: str) -> dict:
    return {"name": name, "ok": bool(ok), "detail": detail}


def collect(prom: str, grafana: str, alertmanager: str,
            rule_file: str, gf_password: str) -> list[dict]:
    items: list[dict] = []

    # 1. Prometheus 就绪（/-/ready 是纯文本，不能按 JSON 读）
    try:
        body = _text(f"{prom}/-/ready").strip()
        items.append(check("Prometheus 就绪", "Ready" in body, f"/-/ready 返回「{body[:48]}」"))
    except Exception as e:  # noqa: BLE001
        raise Unreachable(f"Prometheus 不可达：{e}") from e

    # 2. 抓取成功：up{job="campus-overflow"} == 1
    up = prom_query(prom, 'up{job="campus-overflow"}')
    up_ok = len(up) == 1 and up[0]["value"][1] == "1"
    items.append(check(
        "抓取目标 up==1", up_ok,
        f"样本 {len(up)} 条，值 {[s['value'][1] for s in up]}" if up else "无样本：target 未注册"))

    # 3. 业务指标有样本：HTTP 请求计数 > 0（只 ready 不代表抓到了业务数据）
    reqs = prom_query(prom, 'sum(http_server_requests_seconds_count{job="campus-overflow"})')
    req_val = float(reqs[0]["value"][1]) if reqs else 0.0
    items.append(check(
        "业务指标有样本", req_val > 0,
        f"http_server_requests_seconds_count 累计 {req_val:.0f}"))

    # 4. 告警规则已加载：文件里的 alertname 必须全部出现在 /api/v1/rules
    want = expected_alerts(rule_file)
    got = prom_rules(prom)
    missing = [a for a in want if a not in got]
    items.append(check(
        "告警规则已加载", not missing and len(want) > 0,
        f"文件 {len(want)} 条 / 已加载 {len([a for a in want if a in got])} 条"
        + (f"；缺失 {missing}" if missing else "")))

    # 5. Grafana 健康
    try:
        h = grafana_health(grafana)
        items.append(check("Grafana 就绪", h.get("database") == "ok", f"database={h.get('database')}"))
    except Exception as e:  # noqa: BLE001
        items.append(check("Grafana 就绪", False, f"不可达：{e}"))

    # 6. 面板真的 provision 进来：uid 可读且面板数达标
    try:
        d = grafana_dashboard(grafana, DASHBOARD_UID, gf_password).get("dashboard", {})
        panels = d.get("panels", [])
        items.append(check(
            "Grafana 面板已 provision", len(panels) >= MIN_PANELS,
            f"uid={DASHBOARD_UID} 标题「{d.get('title')}」面板 {len(panels)} 块"
            f"（阈值 ≥{MIN_PANELS}）"))
    except Exception as e:  # noqa: BLE001
        items.append(check("Grafana 面板已 provision", False, f"读取失败：{e}"))

    # 7. Alertmanager 可达（投递通道本身在）
    try:
        n = len(am_alerts(alertmanager))
        items.append(check("Alertmanager 可达", True, f"当前告警 {n} 条"))
    except Exception as e:  # noqa: BLE001
        items.append(check("Alertmanager 可达", False, f"不可达：{e}"))

    return items


# ---------------------------------------------------------------- 告警闭环（停机）

def _compose(args: list[str]) -> None:
    subprocess.run(["docker", "compose", "-f", args[0]] + args[1:], check=True)


def _wait_for(pred, timeout: int, interval: int = 10) -> tuple[bool, float]:
    start = time.time()
    while time.time() - start < timeout:
        if pred():
            return True, time.time() - start
        time.sleep(interval)
    return False, time.time() - start


def _trace(prom: str, tag: str) -> None:
    """把 up 与 BackendDown 的状态打到日志里。

    第一次实现这里只有「等 240s 后失败」一句结论，看不出是「容器没停」「up 没变 0」
    还是「规则没求值」。故障注入是一次性动作，失败时必须留下中间状态。
    """
    try:
        up = prom_query(prom, 'up{job="campus-overflow"}')
        val = up[0]["value"][1] if up else "无样本"
        alerts = [f"{a.get('name')}={a.get('state')}" for a in prom_alerts(prom)]
        print(f"  [{tag}] up={val} alerts={alerts or '[]'}", flush=True)
    except Exception as e:  # noqa: BLE001
        print(f"  [{tag}] 采集失败：{e}", flush=True)


def induce_alert(prom: str, alertmanager: str, compose_file: str) -> list[dict]:
    """停 backend → 等 BackendDown firing → 拉起 → 等 resolved。"""
    items: list[dict] = []

    def firing() -> bool:
        return any(a.get("name") == "BackendDown" and a.get("state") == "firing"
                   for a in prom_alerts(prom))

    def delivered() -> bool:
        return any(a.get("labels", {}).get("alertname") == "BackendDown" for a in am_alerts(alertmanager))

    def resolved() -> bool:
        # 必须先真的 firing 过，才谈「已恢复」。否则告警从未触发时，这一项会因为
        # 「没有 firing」而立刻判绿——那是最糟的假通过：看起来验过了，其实什么都没发生。
        if not saw_firing:
            return False
        return not any(a.get("name") == "BackendDown" and a.get("state") == "firing"
                       for a in prom_alerts(prom))

    _trace(prom, "注入前")
    _compose([compose_file, "stop", "backend"])

    # 先确认「停容器」被 Prometheus 看见了（up 变 0），再等规则 firing。
    # 两步分开，失败时才分得清是注入没生效、还是规则没求值。
    def up_zero() -> bool:
        up = prom_query(prom, 'up{job="campus-overflow"}')
        return len(up) == 1 and up[0]["value"][1] == "0"

    saw_zero, sec_zero = _wait_for(up_zero, 90, interval=10)
    _trace(prom, "停止后")
    items.append(check(
        "故障被 Prometheus 感知（up==0）", saw_zero,
        f"用时 {sec_zero:.0f}s（上限 90s）"
        + ("" if saw_zero else "；up 未变 0 —— 停容器没有反映到抓取")))

    ok, sec = _wait_for(firing, FIRING_TIMEOUT, interval=10)
    saw_firing = ok
    _trace(prom, "等待 firing 结束")
    items.append(check(
        "故障触发告警 firing", ok,
        f"BackendDown 进入 firing 用时 {sec:.0f}s（上限 {FIRING_TIMEOUT}s）"))

    ok2, sec2 = _wait_for(delivered, 60) if ok else (False, 0)
    items.append(check(
        "告警投递到 Alertmanager", ok2,
        f"/api/v2/alerts 收到 BackendDown，用时 {sec2:.0f}s"))

    _compose([compose_file, "start", "backend"])
    ok3, sec3 = _wait_for(resolved, RESOLVED_TIMEOUT)
    items.append(check(
        "恢复后告警 resolved", ok3,
        f"BackendDown 退出 firing 用时 {sec3:.0f}s（上限 {RESOLVED_TIMEOUT}s）"))

    return items


# ------------------------------------------------------------------------ 输出

def render(items: list[dict]) -> str:
    lines = ["# 监控栈验收检查", "",
             "> 由 `scripts/check_monitoring_stack.py` 生成，对应 US-024 / Issue #47。", "",
             "| 检查项 | 结果 | 明细 |", "| --- | --- | --- |"]
    for it in items:
        lines.append(f"| {it['name']} | {'✅' if it['ok'] else '❌'} | {it['detail']} |")
    failed = [i for i in items if not i["ok"]]
    lines += ["", f"**{len(items) - len(failed)}/{len(items)} 通过"
                  + (f"；失败：{', '.join(i['name'] for i in failed)}" if failed else "") + "**"]
    return "\n".join(lines) + "\n"


def self_test() -> int:
    """纯逻辑自检：确认断言判定在坏输入下真的会红。"""
    cases = []

    # 1) 规则文件解析：缩进/空行/注释都不该影响
    sample = "groups:\n  - name: a\n    rules:\n      - alert: BackendDown\n        expr: up == 0\n\n      - alert: JvmHeapHigh\n"
    got = ALERT_RE.findall(sample)
    cases.append(("解析告警名", got == ["BackendDown", "JvmHeapHigh"], str(got)))

    # 2) 缺一条规则必须判失败
    want = ["BackendDown", "JvmHeapHigh"]
    items = [check("告警规则已加载", not [a for a in want if a not in ["BackendDown"]], "missing")]
    cases.append(("缺规则判红", items[0]["ok"] is False, items[0]["detail"]))

    # 3) 面板不足必须判失败
    items = [check("面板", 7 >= MIN_PANELS, "panels=7")]
    cases.append(("面板不足判红", items[0]["ok"] is False, items[0]["detail"]))

    # 4) /-/ready 的纯文本必须被判为就绪（JSON 解析会抛异常，这正是 #131 首跑的错）
    items = [check("Prometheus 就绪", "Ready" in "Prometheus Server is Ready.", "text")]
    cases.append(("纯文本就绪判绿", items[0]["ok"] is True, items[0]["detail"]))

    # 5) /api/v1/alerts 的真实结构必须能读出告警名（第三次运行的错：恒为 None）
    real = {"labels": {"alertname": "BackendDown", "severity": "critical"},
            "annotations": {}, "state": "firing", "activeAt": "2026-12-10T15:58:00Z"}
    got_name = norm_alert(real).get("name")
    cases.append(("alerts 条目读得出告警名", got_name == "BackendDown", "name=%r" % got_name))

    # 6) 告警从未 firing 时「已恢复」不许判绿（旧实现的假通过）
    saw_firing = False
    resolved_ok = saw_firing and not any(
        norm_alert(a).get("name") == "BackendDown" and a.get("state") == "firing" for a in [])
    cases.append(("未 firing 不算已恢复", resolved_ok is False, "saw_firing=False → %r" % resolved_ok))

    bad = [c for c in cases if not c[1]]
    for name, ok, detail in cases:
        print(("  OK   " if ok else "  FAIL ") + name + " — " + detail)
    return 0 if not bad else 1


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="监控栈验收检查（US-024 / Issue #47）")
    ap.add_argument("--prom", default=DEFAULT_PROM)
    ap.add_argument("--grafana", default=DEFAULT_GRAFANA)
    ap.add_argument("--alertmanager", default=DEFAULT_ALERTMANAGER)
    ap.add_argument("--rules", default="deploy/alert-rules.yml")
    ap.add_argument("--grafana-password", default="admin")
    ap.add_argument("--induce", action="store_true",
                    help="停/启 backend 容器，验证告警 firing → resolved（仅限一次性环境）")
    ap.add_argument("--compose", default="deploy/docker-compose.yml")
    ap.add_argument("--out", default="evidence/08-observability.md")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)

    if a.self_test:
        return self_test()

    try:
        items = collect(a.prom, a.grafana, a.alertmanager, a.rules, a.grafana_password)
    except Unreachable as e:
        print(f"::error::环境不可达：{e}")
        return 2

    if a.induce:
        try:
            items += induce_alert(a.prom, a.alertmanager, a.compose)
        except subprocess.CalledProcessError as e:
            items.append(check("告警闭环", False, f"docker compose 调用失败：{e}"))

    report = render(items)
    print(report)
    if a.out:
        import os
        os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(report)

    failed = [i for i in items if not i["ok"]]
    for i in failed:
        print(f"::error::监控栈检查未通过：{i['name']} — {i['detail']}")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
