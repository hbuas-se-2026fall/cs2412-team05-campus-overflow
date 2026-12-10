#!/usr/bin/env python3
"""核对「前端调用 / 后端路由 / Postman 集合」三处的路径契约。

背景：三条链路各自都不报错，错配只在运行时暴露，且暴露成 404——最容易被读成
「这个功能还没做」，而不是「路径写错了」。

* 前端 `frontend/src/api.ts` 里的路径拼错或漏改前缀，页面点下去才 404；
* Postman 集合里的路径是评审/演示时手工点的入口，写错就是演示当场翻车；
* 后端改了 `@RequestMapping`，上面两处不会跟着改。

本脚本做四件事：
    1. 解析前端 `api.ts` 的 (方法, 路径) —— 只认 `request(...)` / `get(...)` 两种封装；
    2. 解析后端 `*Controller.java` 的类级 + 方法级映射，拼成完整路径；
    3. 解析 `docs/postman/*.postman_collection.json` 的 (方法, 路径)；
    4. 三方比对：前端/Postman 里出现、后端没有的路径判为错误；后端有、前端没调用的
       只做覆盖报告，不判失败（管理端接口本就不进 C 端页面）。

**关键边界**：有些路由不在 Controller 里。`POST /api/v1/auth/logout` 由 Spring
Security 过滤链处理（`SecurityConfig.logoutUrl(...)`），只扫 Controller 的朴素比对
会把它误判成「前端调了不存在的接口」。脚本因此额外识别过滤链声明的路由，并在报告
里单独列出——这也是本次核对最有价值的一条结论：*不能只看注解*。

用法（仓库根目录）：
    python3 scripts/check_api_contract.py            # 校验，失败退出码 1
    python3 scripts/check_api_contract.py --report    # 打印三方清单与覆盖缺口
    python3 scripts/check_api_contract.py --self-test
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
API_TS = "frontend/src/api.ts"
POSTMAN_GLOB = "docs/postman/*postman_collection.json"
CONTROLLER_GLOB = "backend/**/*Controller.java"
SECURITY_GLOB = "backend/**/SecurityConfig.java"

HTTP_METHODS = ("GET", "POST", "PUT", "DELETE", "PATCH")

# ---- 前端：request('POST', '/v1/x', body) / get<Page<X>>('/v1/x')
RE_CALL = re.compile(
    r"\b(request|get)\s*(?:<[^(]*>)?\s*\(\s*(?:['\"]([A-Z]+)['\"]\s*,\s*)?[`'\"]([^`'\"]+)[`'\"]"
)

# ---- 后端：类级与方法级映射
RE_CLASS_MAPPING = re.compile(r'@RequestMapping\(\s*(?:value\s*=\s*)?"([^"]*)"')
RE_METHOD_MAPPING = re.compile(
    r'@(Get|Post|Put|Delete|Patch)Mapping\s*(?:\(\s*(?:value\s*=\s*)?"([^"]*)"\s*\)|\(\s*\)|(?=\n))'
)
RE_PATH_VAR = re.compile(r"\$?\{[^}]*\}")

# ---- 过滤链里声明的路由（不在 Controller 中）
FILTER_CHAIN_ROUTES = (
    (".logoutUrl(", "POST"),
)


def normalize(path: str) -> str:
    """统一成 `/api/v1/...` + `{}` 占位：去查询串、去尾斜杠、参数名归一。"""
    path = path.split("?")[0].split("#")[0].strip()
    if not path:
        return path
    if not path.startswith("/"):
        path = "/" + path
    path = RE_PATH_VAR.sub("{}", path)
    path = re.sub(r"//+", "/", path)
    if len(path) > 1 and path.endswith("/"):
        path = path[:-1]
    return path


def line_of(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


# --------------------------------------------------------------------- 前端 api.ts


def parse_frontend(text: str) -> list[dict]:
    """返回 [{method, path, line, raw}]；`get(...)` 视为 GET。"""
    calls: list[dict] = []
    for m in RE_CALL.finditer(text):
        helper, method, raw = m.group(1), m.group(2), m.group(3)
        if helper == "get":
            method = "GET"
        elif helper == "request":
            if not method:  # request 的第一个参数不是方法名 ⇒ 不是我们认识的形态
                continue
        path = normalize("/api" + raw) if raw.startswith("/") else normalize(raw)
        calls.append({"method": method, "path": path, "line": line_of(text, m.start()), "raw": raw})
    return calls


# ------------------------------------------------------------------------ 后端


def parse_controllers(sources: dict[str, str]) -> list[dict]:
    routes: list[dict] = []
    for rel, text in sources.items():
        base_match = RE_CLASS_MAPPING.search(text)
        if not base_match:
            continue
        base = base_match.group(1)
        for m in RE_METHOD_MAPPING.finditer(text):
            method = m.group(1).upper()
            sub = m.group(2) or ""
            routes.append({
                "method": method,
                "path": normalize(base.rstrip("/") + "/" + sub.lstrip("/")),
                "file": rel,
                "line": line_of(text, m.start()),
            })
    return routes


def parse_filter_chain(sources: dict[str, str]) -> list[dict]:
    routes: list[dict] = []
    for rel, text in sources.items():
        for marker, method in FILTER_CHAIN_ROUTES:
            for m in re.finditer(re.escape(marker) + r'\s*"([^"]+)"', text):
                routes.append({
                    "method": method,
                    "path": normalize(m.group(1)),
                    "file": rel,
                    "line": line_of(text, m.start()),
                })
    return routes


# ---------------------------------------------------------------------- Postman


def parse_postman(text: str) -> list[dict]:
    data = json.loads(text)
    calls: list[dict] = []

    def walk(items):
        for item in items:
            if "item" in item:
                walk(item["item"])
                continue
            request = item.get("request", {})
            url = request.get("url", {})
            raw = url.get("raw") or ""
            if not raw:
                continue
            # {{baseUrl}} 是整个前缀，必须整体去掉；路径里的 {{questionId}} 是一个路径段，
            # 只能归一成 `{}`——按空串删掉会把 /questions/{{id}}/answers 压成 /questions/answers。
            raw = re.sub(r"^\s*\{\{[^}]+\}\}", "", raw)
            raw = re.sub(r"\{\{[^}]+\}\}", "{}", raw)
            method = (request.get("method") or "GET").upper()
            calls.append({"method": method, "path": normalize(raw), "name": item.get("name", "?")})

    walk(data.get("item", []))
    return calls


# ------------------------------------------------------------------------- 比对


def diff(calls: list[dict], known: set[tuple[str, str]], label: str) -> tuple[list[str], list[dict]]:
    problems: list[str] = []
    matched: list[dict] = []
    for call in calls:
        key = (call["method"], call["path"])
        if key in known:
            matched.append(call)
            continue
        where = f"第 {call['line']} 行" if "line" in call else f"「{call.get('name')}」"
        problems.append(f"[{label}] {call['method']} {call['path']}（{where}）在后端没有对应路由")
    return problems, matched


def duplicate_calls(calls: list[dict]) -> list[str]:
    seen: dict[tuple[str, str], dict] = {}
    problems: list[str] = []
    for call in calls:
        key = (call["method"], call["path"])
        if key in seen:
            first = seen[key]
            problems.append(
                f"[前端] {call['method']} {call['path']} 重复定义（第 {first.get('line')} 行与第 {call['line']} 行）"
            )
        else:
            seen[key] = call
    return problems


def check(frontend, controllers, filter_routes, postman) -> tuple[list[str], dict]:
    known = {(r["method"], r["path"]) for r in controllers}
    known |= {(r["method"], r["path"]) for r in filter_routes}

    problems: list[str] = []
    front_problems, front_matched = diff(frontend, known, "前端")
    post_problems, post_matched = diff(postman, known, "Postman")
    problems += front_problems + post_problems
    problems += duplicate_calls(frontend)

    used_by_front = {(c["method"], c["path"]) for c in front_matched}
    used_by_post = {(c["method"], c["path"]) for c in post_matched}
    backend_only = [
        r for r in controllers if (r["method"], r["path"]) not in used_by_front
    ]
    report = {
        "backend_routes": len(known),
        "controller_routes": len(controllers),
        "filter_chain_routes": filter_routes,
        "frontend_calls": len(frontend),
        "frontend_matched": len(front_matched),
        "postman_entries": len(postman),
        "postman_matched": len(post_matched),
        "backend_only": sorted(backend_only, key=lambda r: (r["path"], r["method"])),
        "postman_misses_backend": sorted(
            {(r["method"], r["path"]) for r in controllers} - used_by_post
        ),
    }
    return problems, report


# --------------------------------------------------------------------- 装配


def load(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def collect_sources(pattern: str) -> dict[str, str]:
    return {
        p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8")
        for p in sorted(ROOT.glob(pattern))
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", action="store_true", help="打印三方清单与覆盖缺口")
    ap.add_argument("--self-test", action="store_true", help="用内置反例证明比对有效")
    args = ap.parse_args()

    if args.self_test:
        return self_test()

    frontend = parse_frontend(load(API_TS))
    controllers = parse_controllers(collect_sources(CONTROLLER_GLOB))
    filter_routes = parse_filter_chain(collect_sources(SECURITY_GLOB))
    postman_files = collect_sources(POSTMAN_GLOB)
    postman: list[dict] = []
    for rel, text in postman_files.items():
        for call in parse_postman(text):
            postman.append({**call, "file": rel})

    problems, report = check(frontend, controllers, filter_routes, postman)

    if args.report:
        print(f"后端路由 {report['backend_routes']} 条"
              f"（Controller {report['controller_routes']} + 过滤链 {len(report['filter_chain_routes'])}）")
        for route in report["filter_chain_routes"]:
            print(f"  · 过滤链 {route['method']} {route['path']}  ({route['file']}:{route['line']})")
        print(f"前端调用 {report['frontend_calls']} 条，命中后端 {report['frontend_matched']} 条")
        print(f"Postman 条目 {report['postman_entries']} 条，命中后端 {report['postman_matched']} 条")
        print(f"后端有、前端未调用：{len(report['backend_only'])} 条")
        for route in report["backend_only"]:
            print(f"  · {route['method']} {route['path']}  ({route['file']}:{route['line']})")
        print(f"后端有、Postman 未收录：{len(report['postman_misses_backend'])} 条")

    if problems:
        print(f"FAIL: {len(problems)} 处路径契约不一致", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        return 1
    print(f"OK: 前端 {report['frontend_calls']} 条调用 / Postman {report['postman_entries']} 条 "
          f"均能在后端 {report['backend_routes']} 条路由中找到")
    return 0


# --------------------------------------------------------------------- 自检


GOOD_CONTROLLER = """\
@RestController
@RequestMapping("/api/v1/questions")
public class QuestionController {
    @GetMapping
    public Page list() { return null; }

    @GetMapping("/{questionId}")
    public Object detail() { return null; }

    @PostMapping("/{questionId}/answers")
    public Object answer() { return null; }
}
"""

GOOD_SECURITY = """\
.logout(logout -> logout
        .logoutUrl("/api/v1/auth/logout")
        .logoutSuccessHandler(null))
"""

GOOD_API_TS = """\
export const api = {
  question: (id: number) => get<QuestionDetail>(`/v1/questions/${id}`),
  questions: (page = 1) => get<Page<QuestionSummary>>(`/v1/questions?page=${page}`),
  answer: (qid: number, body: string) => request<{ id: number }>('POST', `/v1/questions/${qid}/answers`, { body }),
  logout: () => request<void>('POST', '/v1/auth/logout'),
};
"""


def self_test() -> int:
    failures: list[str] = []

    def expect(case: str, problems: list[str], needle: str) -> None:
        if not any(needle in p for p in problems):
            failures.append(f"{case}: 期望报出「{needle}」，实际 {problems}")

    def expect_clean(case: str, problems: list[str]) -> None:
        if problems:
            failures.append(f"{case}: 期望无问题，实际 {problems}")

    controllers = parse_controllers({"QuestionController.java": GOOD_CONTROLLER})
    filter_routes = parse_filter_chain({"SecurityConfig.java": GOOD_SECURITY})
    frontend = parse_frontend(GOOD_API_TS)

    # 0) 解析本身要正确：类级前缀 + 方法级子路径、泛型嵌套、查询串剥离
    paths = {(r["method"], r["path"]) for r in controllers}
    for expected in (("GET", "/api/v1/questions"), ("GET", "/api/v1/questions/{}"),
                     ("POST", "/api/v1/questions/{}/answers")):
        if expected not in paths:
            failures.append(f"解析后端路由: 缺少 {expected}，实际 {paths}")
    front_paths = {(c["method"], c["path"]) for c in frontend}
    if ("GET", "/api/v1/questions") not in front_paths:
        failures.append(f"解析前端调用: 查询串未剥离，实际 {front_paths}")
    if ("GET", "/api/v1/questions/{}") not in front_paths:
        failures.append(f"解析前端调用: 模板参数未归一，实际 {front_paths}")

    # 1) 好样本必须全绿（含过滤链上的 logout，不能被误判）
    problems, _ = check(frontend, controllers, filter_routes, [])
    expect_clean("好样本", problems)

    # 2) 朴素比对（不认过滤链）应把 logout 判成错——说明为什么必须识别过滤链
    naive, _ = check(frontend, controllers, [], [])
    expect("过滤链路由", naive, "/api/v1/auth/logout")

    # 3) 前端路径拼错
    broken_ts = GOOD_API_TS.replace("/v1/questions/${id}", "/v1/question/${id}")
    problems, _ = check(parse_frontend(broken_ts), controllers, filter_routes, [])
    expect("前端路径拼错", problems, "在后端没有对应路由")

    # 4) 方法不匹配（PUT 写成 POST）
    broken_ts = GOOD_API_TS.replace("request<{ id: number }>('POST', `/v1/questions/${qid}/answers`",
                                    "request<{ id: number }>('PUT', `/v1/questions/${qid}/answers`")
    problems, _ = check(parse_frontend(broken_ts), controllers, filter_routes, [])
    expect("方法不匹配", problems, "PUT /api/v1/questions/{}/answers")

    # 5) Postman 集合路径写错
    postman = [{"method": "GET", "path": "/api/v1/questions", "name": "问题列表"},
               {"method": "GET", "path": "/api/v1/questons", "name": "列表（拼错）"}]
    problems, report = check(frontend, controllers, filter_routes, postman)
    expect("Postman 路径拼错", problems, "Postman")
    if report["postman_matched"] != 1:
        failures.append(f"Postman 命中数应为 1，实际 {report['postman_matched']}")

    # 6) 前端重复定义
    duplicated = GOOD_API_TS + "  again: () => get<QuestionDetail>(`/v1/questions/${1}`),\n"
    problems, _ = check(parse_frontend(duplicated), controllers, filter_routes, [])
    expect("前端重复定义", problems, "重复定义")

    # 7) 冒号误写（把 /api 前缀漏掉）也必须被抓到
    no_prefix = GOOD_API_TS.replace("get<QuestionDetail>(`/v1/questions/${id}`)",
                                    "get<QuestionDetail>(`questions/${id}`)")
    problems, _ = check(parse_frontend(no_prefix), controllers, filter_routes, [])
    expect("漏 /api 前缀", problems, "questions/{}")

    # 8) Postman 的 {{baseUrl}} 与路径变量必须分别处理（整段删除 vs 归一成 {}）
    mini = json.dumps({"item": [{"name": "回答", "request": {
        "method": "POST", "url": {"raw": "{{baseUrl}}/api/v1/questions/{{questionId}}/answers"}}}]})
    parsed = parse_postman(mini)
    if parsed[0]["path"] != "/api/v1/questions/{}/answers":
        failures.append(f"Postman 变量归一: 期望 /api/v1/questions/{{}}/answers，实际 {parsed[0]['path']}")
    problems, _ = check([], controllers, filter_routes, parsed)
    expect_clean("Postman 变量归一", problems)

    if failures:
        for failure in failures:
            print(f"SELFTEST FAIL: {failure}", file=sys.stderr)
        return 1
    print("自检通过：解析正确、好样本全绿、7 类错配均能报出。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
