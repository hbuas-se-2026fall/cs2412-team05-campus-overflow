#!/usr/bin/env python3
"""从后端源码提取业务错误码，生成/校验 `docs/错误码.md` 的「完整清单」区块。

用法（在仓库根目录执行）：
    python scripts/error_codes.py --check    # 校验文档与代码一致（CI 用，不一致返回 1）
    python scripts/error_codes.py --write    # 用代码现状重写文档中的生成区块

覆盖三种错误码定义形态（均只扫 `src/main`，不扫测试）：
    1. new XxxException("QA-1015", "不能给自己的内容投票")
    2. problem(HttpStatus.X, "AUTH-403", "无权访问该资源") / writeProblem(...)
    3. Guard.requireText(value, 2, 50, "ID-1011", "课程名称")

注意：消息模板中由代码拼接的部分（如 `"通知不存在，id=" + id`）在这里被截断为固定前缀，
生成表以「代码中的字面量」为准，不做运行时求值。
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "错误码.md"
BACKEND = ROOT / "backend"

BEGIN = "<!-- BEGIN GENERATED:error-codes -->"
END = "<!-- END GENERATED:error-codes -->"

CODE_RE = r"(?:ID|QA|REP|DIS|AUTH|SYS)-[0-9][0-9A-Z-]*"

RE_EXC = re.compile(r"new\s+(\w+Exception)\(\s*\"(" + CODE_RE + r")\"\s*,\s*\"([^\"]*)\"")
RE_PROBLEM = re.compile(
    r"(?:problem|writeProblem)\(\s*(?:res\s*,\s*)?HttpStatus\.(\w+)\s*,\s*\"(" + CODE_RE + r")\"\s*,\s*\"([^\"]*)\""
)
RE_PROBLEM_VAR = re.compile(
    r"(?:problem|writeProblem)\(\s*(?:res\s*,\s*)?HttpStatus\.(\w+)\s*,\s*\"(" + CODE_RE + r")\"\s*,\s*[a-zA-Z_][\w.]*\("
)
RE_GUARD = re.compile(
    r"Guard\.(\w+)\(\s*[^,]+,\s*(\d+)\s*,\s*(\d+)\s*,\s*\"(" + CODE_RE + r")\"\s*,\s*\"([^\"]*)\""
)
RE_GUARD2 = re.compile(r"Guard\.(\w+)\(\s*[^,]+,\s*\"(" + CODE_RE + r")\"\s*,\s*\"([^\"]*)\"")
RE_PROP = re.compile(
    r"setProperty\(\s*\"code\"\s*,\s*\"(" + CODE_RE + r")\"\s*\)"
)

# 领域异常 → RFC 9457 状态码（与 GlobalExceptionHandler 走 DomainException.suggestedStatus 一致）
STATUS = {
    "BusinessRuleException": "422",
    "ConflictException": "409",
    "ForbiddenException": "403",
    "NotFoundException": "404",
    "Guard": "422",
}

# Spring HttpStatus 枚举名 → 状态码，用于 problem()/writeProblem() 形态
HTTP_STATUS = {
    "BAD_REQUEST": "400",
    "UNAUTHORIZED": "401",
    "FORBIDDEN": "403",
    "NOT_FOUND": "404",
    "CONFLICT": "409",
    "TOO_MANY_REQUESTS": "429",
    "INTERNAL_SERVER_ERROR": "500",
}

# 消息字面量在这些字符处被代码拼接截断，生成表里补省略号，避免出现「每个问题需要 1–」这类半句
TRUNCATED_TAIL = ("=", "–", "（", "，", "：", "：")

GROUPS = [
    ("AUTH-", "AUTH · 认证与 CSRF"),
    ("ID-", "ID · Identity（账号、课程、选课申请）"),
    ("QA-", "QA · Q&A（提问、回答、投票、采纳、评论）"),
    ("REP-", "REP · Reputation（声誉与悬赏）"),
    ("DIS-", "DIS · Discovery（搜索与通知）"),
    ("SYS-", "SYS · 平台级（校验、并发、未知异常）"),
]


def iter_sources():
    for path in sorted(BACKEND.glob("**/src/main/**/*.java")):
        yield path, path.read_text(encoding="utf-8", errors="ignore")


def collect():
    """返回 {code: [(status, kind, message, location)]}，按源码出现顺序去重。"""
    found: dict[str, list[tuple[str, str, str, str]]] = {}
    for path, text in iter_sources():
        rel = path.relative_to(ROOT).as_posix()
        hits: list[tuple[int, str, str, str, str]] = []
        for m in RE_EXC.finditer(text):
            kind = m.group(1)
            hits.append((m.start(), m.group(2), STATUS.get(kind, "—"), kind, m.group(3)))
        for m in RE_PROBLEM.finditer(text):
            hits.append((m.start(), m.group(2), HTTP_STATUS.get(m.group(1), "—"), "Problem", m.group(3)))
        for m in RE_PROBLEM_VAR.finditer(text):
            hits.append((m.start(), m.group(2), HTTP_STATUS.get(m.group(1), "—"), "Problem", "（透传异常消息）"))
        for m in RE_GUARD.finditer(text):
            msg = f"{m.group(5)}长度应在 {m.group(2)}–{m.group(3)} 个字符之间"
            hits.append((m.start(), m.group(4), "422", "Guard", msg))
        for m in RE_GUARD2.finditer(text):
            hits.append((m.start(), m.group(2), "422", "Guard", m.group(3) + "不能为空"))
        for m in RE_PROP.finditer(text):
            hits.append((m.start(), m.group(1), "400", "Problem", "请求参数校验失败（字段级错误在 errors 数组）"))
        hits.sort(key=lambda h: h[0])
        for offset, code, status, kind, msg in hits:
            line = text.count("\n", 0, offset) + 1
            msg = msg.strip().replace("|", "\\|")
            if msg.endswith(TRUNCATED_TAIL):
                msg += "…"
            entry = (status, kind, msg, f"{rel}:{line}")
            bucket = found.setdefault(code, [])
            if entry not in bucket:
                bucket.append(entry)
    # 同一个码可能在多处定义：把领域层（含 -domain/）的那条排到最前，表里展示它作为「代表定义」
    for code, items in found.items():
        items.sort(key=lambda e: 0 if "/domain/" in e[3] else 1)
    return found


def render(found) -> str:
    total = len(found)
    lines = [
        BEGIN,
        f"<!-- 本区块由 scripts/error_codes.py 生成，共 {total} 个错误码；请勿手工编辑。 -->",
        "| 错误码 | HTTP | 触发条件（代码中的消息字面量） | 定义位置 |",
        "| --- | --- | --- | --- |",
    ]
    for prefix, title in GROUPS:
        group = sorted(k for k in found if k.startswith(prefix))
        if not group:
            continue
        lines.append(f"| **{title}** | | | |")
        for code in group:
            status, kind, msg, loc = found[code][0]
            extra = ""
            if len(found[code]) > 1:
                extra = f"（另见 {len(found[code]) - 1} 处）"
            lines.append(f"| `{code}` | {status} | {msg}{extra} | `{loc}` |")
    lines.append(END)
    return "\n".join(lines)


def splice(original: str, block: str) -> str:
    if BEGIN in original and END in original:
        head, rest = original.split(BEGIN, 1)
        _, tail = rest.split(END, 1)
        return head + block + tail
    return original.rstrip("\n") + "\n\n" + block + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="校验文档区块与代码一致")
    ap.add_argument("--write", action="store_true", help="按代码现状重写文档区块")
    args = ap.parse_args()
    if not (args.check or args.write):
        ap.print_help()
        return 2

    found = collect()
    block = render(found)
    original = DOC.read_text(encoding="utf-8")

    if args.write:
        DOC.write_text(splice(original, block), encoding="utf-8", newline="\n")
        print(f"written: {DOC.relative_to(ROOT)} ({len(found)} codes)")
        return 0

    if BEGIN not in original:
        print("FAIL: docs/错误码.md 缺少生成区块标记", file=sys.stderr)
        return 1
    current = original.split(BEGIN, 1)[1].split(END, 1)[0]
    expected = block.split(BEGIN, 1)[1].split(END, 1)[0]
    if current.strip() != expected.strip():
        print("FAIL: docs/错误码.md 的完整清单与代码不一致，请运行 --write 后提交", file=sys.stderr)
        return 1
    print(f"OK: {len(found)} error codes in sync")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
