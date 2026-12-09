#!/usr/bin/env python3
"""校验 deploy/.env.example 与 compose / 文档 三者一致。

背景：`deploy/docker-compose.yml` 用 `${VAR:-default}` 读取配置，但仓库里长期没有
`.env.example`。新人只能从文档里一句一句抄变量名，漏一个就静默走默认值——最典型的是
`COOKIE_SECURE`：文档说"写进 .env 即可"，compose 里却硬编码成 `"false"`，写了也不生效。

本脚本做四件事（纯标准库，不需要 PyYAML，也不会读取任何真实密钥）：

1. 从 `deploy/*.yml` 抽出所有 `${VAR}` / `${VAR:-默认值}`，得到"必需变量"集合；
2. 从 `.env.example` 抽 `KEY=VALUE`，要求"必需变量 ⊆ 模板"；
3. 反查"模板里有、compose 里没有"的键——写了也不会生效，必须报错；
4. 对敏感变量做默认值泄漏检查：模板里的值不允许等于 compose 里的开发默认值。

用法：
    python3 scripts/check_deploy_env.py            # 校验，失败退出码 1
    python3 scripts/check_deploy_env.py --list     # 只打印解析结果，便于人工核对

CI 里由 `.github/workflows/ci.yml` 的 `docs` job 调用。
"""

from __future__ import annotations

import argparse
import glob
import os
import re
import sys

COMPOSE_GLOB = os.path.join("deploy", "*.yml")
ENV_EXAMPLE = os.path.join("deploy", ".env.example")

# 这些变量一旦出现在模板里就不允许带开发默认值，否则等于把仓库里的弱密码抄到生产
SENSITIVE = (
    "MYSQL_ROOT_PASSWORD",
    "DB_PASSWORD",
    "CO_FIELD_KEY",
    "GRAFANA_PASSWORD",
)

# 变量在文档里必须有落脚点，否则模板会变成"没人知道要填什么"的孤儿文件
DOC_FILES = (
    os.path.join("docs", "ops", "运维手册.md"),
    os.path.join("docs", "final", "deployment-runbook.md"),
)

VAR_RE = re.compile(r"\$\{([A-Z][A-Z0-9_]*)(?::-([^}]*))?\}")
ENV_LINE_RE = re.compile(r"^\s*([A-Z][A-Z0-9_]*)\s*=\s*(.*?)\s*$")


def read(path: str) -> str:
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def collect_compose_vars() -> tuple[dict[str, set[str]], dict[str, set[str]]]:
    """返回 (必需变量 -> 出现文件集合, 变量 -> compose 内开发默认值集合)。"""
    required: dict[str, set[str]] = {}
    defaults: dict[str, set[str]] = {}
    for path in sorted(glob.glob(COMPOSE_GLOB)):
        for name, default in VAR_RE.findall(read(path)):
            required.setdefault(name, set()).add(path)
            if default:
                defaults.setdefault(name, set()).add(default)
    return required, defaults


def collect_env_example() -> dict[str, str]:
    values: dict[str, str] = {}
    if not os.path.exists(ENV_EXAMPLE):
        return values
    for line in read(ENV_EXAMPLE).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = ENV_LINE_RE.match(line)
        if m:
            values[m.group(1)] = m.group(2)
    return values


def check() -> list[str]:
    problems: list[str] = []
    required, defaults = collect_compose_vars()
    example = collect_env_example()

    if not required:
        problems.append(f"{COMPOSE_GLOB} 里一个 ${{VAR}} 都没解析到，正则或文件路径可能失效")
    if not example:
        problems.append(f"{ENV_EXAMPLE} 不存在或没有任何 KEY=VALUE 行")

    for name in sorted(set(required) - set(example)):
        files = "、".join(sorted(required[name]))
        problems.append(f"缺少变量 {name}（compose 在 {files} 用到，模板里没写）")

    for name in sorted(set(example) - set(required)):
        problems.append(
            f"模板里的 {name} 在 compose 中没有任何 ${{{name}}} 引用——写了也不生效，"
            "要么在 compose 里补上引用，要么从模板删掉"
        )

    for name in SENSITIVE:
        if name not in example:
            continue
        value = example[name]
        if value in defaults.get(name, set()):
            problems.append(
                f"敏感变量 {name} 在模板里直接抄了 compose 的开发默认值 `{value}`，"
                "占位符应写成 `<...>` 形式"
            )
        elif not (value.startswith("<") and value.endswith(">")):
            problems.append(f"敏感变量 {name} 的值 `{value}` 不是 `<占位符>` 形式，容易被当成真值直接使用")

    for doc in DOC_FILES:
        if not os.path.exists(doc):
            problems.append(f"文档不存在：{doc}")
            continue
        if ".env.example" not in read(doc):
            problems.append(f"{doc} 没有引用 .env.example，模板会变成孤儿文件")

    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="校验 deploy/.env.example 与 compose/文档的一致性")
    parser.add_argument("--list", action="store_true", help="只打印解析结果，不做校验")
    args = parser.parse_args()

    required, defaults = collect_compose_vars()
    example = collect_env_example()

    if args.list:
        print(f"compose 必需变量（{len(required)}）：")
        for name in sorted(required):
            d = "、".join(sorted(defaults.get(name, set()))) or "（无默认值）"
            print(f"  {name:<22} 默认 {d}  出处 {'、'.join(sorted(required[name]))}")
        print(f"\n.env.example 声明（{len(example)}）：")
        for name in sorted(example):
            print(f"  {name:<22} {example[name]}")
        return 0

    problems = check()
    if problems:
        print("deploy 配置一致性校验失败：", file=sys.stderr)
        for p in problems:
            print("  ✗ " + p, file=sys.stderr)
        print(
            "\n修复方式：补全 deploy/.env.example（变量写全、敏感项用 <占位符>），"
            "或同步 compose 与两份部署文档。本地可先跑 --list 看解析结果。",
            file=sys.stderr,
        )
        return 1

    print(
        f"OK：compose 的 {len(required)} 个变量与 .env.example 完全对应，"
        f"{len(SENSITIVE)} 个敏感项均为占位符，两份部署文档都已引用模板。"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
