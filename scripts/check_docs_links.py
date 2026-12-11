#!/usr/bin/env python3
"""校验 docs/ 与 README.md 里的相对链接和锚点是否真实可达。

背景：`docs/` + 根 `README.md` 目前共 101 个 Markdown、99 条仓库内相对链接，正文里
互相引用的 `[xxx](其他文档.md#小节)` 全靠手写，没有任何自动校验。历史故障见
`docs/team/docs-link-integrity-audit-2026-12-03.md`：2026-12-03 全量扫描在 80 个
Markdown / 52 条相对链接里查出 2 条 404（`role-commitment-zhugan.md` 指向已不存在的
`roster.md` / `charter-v1.0.md`）。当时是人工跑一次性脚本 + 手工修复，报告自己就写明
「这是一次快照核对，后续新增文档需重新扫描」——也就是说，下一次改文件名照样会坏掉。

除了这种直接的路径写错，还有一类本地测不出来的隐患：**目标路径大小写**。Windows
与 macOS 的文件系统默认不区分大小写，`docs/ADR/x.md` 在本地照样能打开，但 Git
索引、GitHub 渲染与 Linux CI 都是大小写敏感的，同一行链接到了评审页就是 404。
本脚本因此不复用 `os.path.exists`，而是比对仓库真实目录项。

本脚本做五件事（纯标准库）：

1. 扫描 `docs/**/*.md` 与根 `README.md`，抽出 markdown 链接、图片、引用式链接与
   少量内嵌 HTML 的 `href` / `src`；
2. 跳过外链（http/mailto 等），只校验仓库内的相对路径；
3. **区分大小写**校验目标文件是否存在。Windows 文件系统不区分大小写，本地永远
   "看起来没问题"，只有比对目录项才能抓出 `ADR` / `adr` 这类错；
4. 目标带 `#锚点` 且目标是 markdown 时，按 GitHub 的 slug 规则反算标题锚点，
   校验锚点确实存在（同时接受 `<a id>`/`<a name>` 手写锚点）；
5. `--self-test` 用内置样本先证明"该报的能报、代码块里的示例不误报"，再扫全仓。
   没有自检时，"全部通过"无法区分"文档真的没问题"与"校验逻辑写废了"。

用法：
    python3 scripts/check_docs_links.py              # 校验，有问题退出码 1
    python3 scripts/check_docs_links.py --self-test  # 先自检再校验（CI 用这个）
    python3 scripts/check_docs_links.py --list       # 只打印扫描规模与每条链接，人工核对用
    python3 scripts/check_docs_links.py --max-report 40

CI 里由 `.github/workflows/docs-links.yml` 调用（`python3 scripts/check_docs_links.py --self-test`）。
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import unicodedata
from urllib.parse import unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCAN_DIRS = ("docs",)
EXTRA_FILES = ("README.md",)

# [文字](目标 "可选标题")  /  ![替代文字](目标)
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(\s*(<[^>]*>|[^)\s]+)(?:\s+[\"'][^\"']*[\"'])?\s*\)")
# 引用式链接定义：[id]: 目标
REF_DEF_RE = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*(\S+)", re.MULTILINE)
# 内嵌 HTML：href="..." / src="..."
HTML_ATTR_RE = re.compile(r"""(?:href|src)\s*=\s*["']([^"']+)["']""")
HEADING_RE = re.compile(r"^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$", re.MULTILINE)
HTML_ANCHOR_RE = re.compile(r"""<a\s+[^>]*(?:id|name)\s*=\s*["']([^"']+)["']""", re.IGNORECASE)
FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`]*`")

SKIP_PREFIX = ("http://", "https://", "mailto:", "tel:", "ftp://", "//", "data:", "javascript:")


def rel(path: str) -> str:
    return os.path.relpath(path, ROOT).replace(os.sep, "/")


def iter_markdown() -> list[str]:
    files: list[str] = []
    for d in SCAN_DIRS:
        for base, dirs, names in os.walk(os.path.join(ROOT, d)):
            dirs[:] = sorted(x for x in dirs if x not in {"node_modules", ".git"})
            for name in sorted(names):
                if name.lower().endswith(".md"):
                    files.append(os.path.join(base, name))
    for extra in EXTRA_FILES:
        p = os.path.join(ROOT, extra)
        if os.path.isfile(p):
            files.append(p)
    return files


def build_index() -> tuple[dict[str, str], set[str]]:
    """返回 (相对路径 -> 真实大小写路径, 目录集合)。用于大小写敏感比对。"""
    files: dict[str, str] = {}
    dirs: set[str] = set()
    for base, dirnames, names in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in {".git", "node_modules", "target", "dist"}]
        for d in dirnames:
            dirs.add(rel(os.path.join(base, d)))
        for name in names:
            files[rel(os.path.join(base, name))] = name
    return files, dirs


def slugify(text: str) -> str:
    """按 GitHub 的标题锚点规则生成 slug。"""
    text = re.sub(r"<[^>]+>", "", text)
    text = INLINE_CODE_RE.sub(lambda m: m.group(0).strip("`"), text)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = text.replace("*", "").replace("~~", "")
    text = unicodedata.normalize("NFKC", text).strip().lower()
    out = []
    for ch in text:
        if ch.isalnum() or ch in "-_" or ("\u4e00" <= ch <= "\u9fff"):
            out.append(ch)
        elif ch in " \t":
            out.append("-")
    return "".join(out)


def anchors_of(path: str) -> set[str]:
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        return set()
    text = FENCE_RE.sub("", text)
    seen: dict[str, int] = {}
    result: set[str] = set()
    for m in HEADING_RE.finditer(text):
        base = slugify(m.group(2))
        if not base:
            continue
        n = seen.get(base, 0)
        seen[base] = n + 1
        result.add(base if n == 0 else f"{base}-{n}")
    for m in HTML_ANCHOR_RE.finditer(text):
        result.add(m.group(1))
    return result


def strip_noise(text: str) -> str:
    """去掉代码围栏与行内代码，保留行号。

    文档里经常用行内代码"引用"一段坏链接（例如断链审计文档把 `[roster.md](roster.md)`
    作为历史缺陷贴出来），这些不是真链接，扫描时若当作链接会得到假阳性。
    """
    text = FENCE_RE.sub(lambda m: "\n" * m.group(0).count("\n"), text)
    return INLINE_CODE_RE.sub(lambda m: " " * len(m.group(0)), text)


def extract_targets(text: str) -> list[tuple[int, str]]:
    text = strip_noise(text)
    found: list[tuple[int, str]] = []
    for regex in (MD_LINK_RE, REF_DEF_RE, HTML_ATTR_RE):
        for m in regex.finditer(text):
            line = text.count("\n", 0, m.start()) + 1
            found.append((line, m.group(1).strip()))
    found.sort()
    return found


def check_link(
    source: str,
    target: str,
    files: dict[str, str],
    dirs: set[str],
    root: str = ROOT,
) -> str | None:
    if not target or target.startswith(SKIP_PREFIX):
        return None
    if target.startswith("#"):
        anchor = target[1:]
        if anchor and anchor not in anchors_of(source):
            return f"同文件锚点 #{anchor} 不存在"
        return None
    if "{{" in target or "{%" in target or target.startswith("<"):
        return None

    path_part, _, anchor = target.partition("#")
    path_part = unquote(path_part.split("?")[0]).strip()
    if not path_part:
        return None

    resolved = os.path.normpath(os.path.join(os.path.dirname(source), path_part)).replace(os.sep, "/")
    resolved = os.path.relpath(os.path.abspath(os.path.join(root, resolved)), root).replace(os.sep, "/")

    if resolved in files:
        real = os.path.join(root, resolved)
    elif resolved in dirs or os.path.isdir(os.path.join(root, resolved)):
        return None  # 指向目录：GitHub 会列目录，算合法
    else:
        lowered = {k.lower(): k for k in list(files) + list(dirs)}
        hint = lowered.get(resolved.lower())
        if hint and hint != resolved:
            return f"路径大小写不匹配：仓库里实际是 `{hint}`"
        return "目标文件不存在"

    if anchor and resolved.lower().endswith(".md"):
        if anchor not in anchors_of(real):
            return f"锚点 #{anchor} 在 `{resolved}` 里不存在"
    return None


SELF_TEST_DOC = """# 自检样本

见 [正常文件](b.md)、[坏锚点](b.md#不存在的锚点)、[大小写](ADR/b.md)、
[不存在](missing.md)、[正常锚点](b.md#部署配置)。
另外这段行内代码 `[示例](missing2.md)` 不算链接。

```markdown
[围栏里也不算](missing3.md)
```
"""

SELF_TEST_CASES = {
    "docs/a.md": SELF_TEST_DOC,
    "docs/b.md": "# B\n\n## 部署配置\n\n内容。\n",
    "docs/adr/b.md": "# 小写目录里的 b\n",
}


def run_self_test() -> int:
    """用内置样本证明校验器"该报的能报、不该报的不报"。

    没有自检时，"全部通过"只说明脚本没崩，无法区分"文档真的没问题"与"校验逻辑写废了"。
    """
    import tempfile

    failures: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        for name, body in SELF_TEST_CASES.items():
            path = os.path.join(tmp, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(body)
        files = {name: os.path.basename(name) for name in SELF_TEST_CASES}
        dirs = {"docs", "docs/adr"}
        source = os.path.join(tmp, "docs/a.md")
        got = {}
        for _line, target in extract_targets(SELF_TEST_DOC):
            reason = check_link(source, target, files, dirs, root=tmp)
            got[target] = reason

        expect_ok = ("b.md", "b.md#部署配置")
        expect_bad = {
            "b.md#不存在的锚点": "锚点",
            "ADR/b.md": "大小写",
            "missing.md": "不存在",
        }
        for target in expect_ok:
            if got.get(target) is not None:
                failures.append(f"{target} 应通过，实际报：{got[target]}")
        for target, keyword in expect_bad.items():
            reason = got.get(target)
            if reason is None or keyword not in reason:
                failures.append(f"{target} 应报含「{keyword}」的问题，实际：{reason}")
        for target in ("missing2.md", "missing3.md"):
            if target in got:
                failures.append(f"行内代码/围栏里的 {target} 不应被当成链接")

        slugs = {
            "## 部署配置": "部署配置",
            "# Hello, World!": "hello-world",
            "## `code` 与 中文": "code-与-中文",
            "### A/B 测试": "ab-测试",
        }
        for heading, want in slugs.items():
            actual = slugify(heading.lstrip("# "))
            if actual != want:
                failures.append(f"slugify({heading!r}) = {actual!r}，期望 {want!r}")

    if failures:
        print(f"自检失败 {len(failures)} 项：")
        for f in failures:
            print("  - " + f)
        return 1
    print("自检通过：能报出缺文件/大小写/坏锚点，且不误报代码块里的示例。")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="校验文档相对链接与锚点")
    parser.add_argument("--list", action="store_true", help="打印扫描规模与所有链接")
    parser.add_argument("--self-test", action="store_true", help="先跑内置样本自检，证明校验器本身有效")
    parser.add_argument("--max-report", type=int, default=30, help="最多打印多少条问题")
    args = parser.parse_args()

    if args.self_test:
        code = run_self_test()
        if code != 0:
            return code

    files, dirs = build_index()
    md_files = iter_markdown()
    if not md_files:
        print("未找到任何 markdown 文件，检查工作目录是否正确。")
        return 1

    problems: list[str] = []
    total_links = internal = 0
    for source in md_files:
        with open(source, encoding="utf-8") as fh:
            text = fh.read()
        for line, target in extract_targets(text):
            total_links += 1
            if target.startswith(SKIP_PREFIX) or target.startswith("<"):
                continue
            internal += 1
            reason = check_link(source, target, files, dirs)
            if reason:
                problems.append(f"{rel(source)}:{line} → {target}\n    {reason}")
            elif args.list:
                print(f"OK  {rel(source)}:{line} → {target}")

    print(f"扫描 {len(md_files)} 个 markdown 文件，链接 {total_links} 条，其中仓库内相对链接 {internal} 条。")
    if not problems:
        print("全部通过：相对链接与锚点均可达。")
        return 0

    print(f"发现 {len(problems)} 处问题（最多显示 {args.max_report} 处）：")
    for p in problems[: args.max_report]:
        print("  " + p)
    if len(problems) > args.max_report:
        print(f"  …… 其余 {len(problems) - args.max_report} 处省略")
    return 1


if __name__ == "__main__":
    sys.exit(main())
