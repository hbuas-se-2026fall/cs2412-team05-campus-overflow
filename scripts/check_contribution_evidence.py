#!/usr/bin/env python3
"""按人统计 develop 分支的提交证据，并列出"归不到任何组员名下"的提交。

背景：验收清单 §7 T2 要求「确认每人至少有 1 次本人提交 + 1 次对他人 PR 的评审」，
给的办法是「打开 `git log --author=<本人 GitHub 账号>`」。这条命令有个坑：

* GitHub 的贡献图是按**提交邮箱**归属的，不是按作者名；
* 帅博文的提交作者名是 `EricShuai`，邮箱是 `63332204+Borair@users.noreply.github.com`
  ——`git log --author=Borair` 直接漏掉这 5 个提交；
* 朱淦有 1 个提交作者名写作中文「朱淦」，邮箱沿用 `zgabcd1` 的邮箱。

于是同一个人在不同口径下数字对不上，T2 就永远"待核对"。本脚本把口径固定下来：

1. 名单与账号取自 `docs/团队章程v1.0.md` §2（姓名 / 学号 / GitHub 账号）；
2. 归属规则**以邮箱为主**：`<id>+<账号>@users.noreply.github.com` 或 `<账号>@...`，
   其次比对作者名等于 GitHub 账号或中文名；
3. `--no-merges` 与 `develop` 分支，与 GitHub 贡献图口径一致；
4. 任何邮箱+作者名都匹配不上名单的提交，单独列为「未归属」，不猜、不硬塞给谁。

用法：
    python3 scripts/check_contribution_evidence.py            # 打印统计表
    python3 scripts/check_contribution_evidence.py --check    # 有人 0 提交或存在未归属提交时退出码 1
    python3 scripts/check_contribution_evidence.py --self-test

注意：需要在**有完整历史**的克隆里运行（`git fetch --unshallow` 或 checkout 时
`fetch-depth: 0`），否则统计结果只覆盖浅克隆能看到的那一段。
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHARTER = os.path.join("docs", "团队章程v1.0.md")
BRANCH = "develop"
NOREPLY_RE = re.compile(r"^(?:\d+\+)?([A-Za-z0-9-]+)@users\.noreply\.github\.com$")


def read(path: str) -> str:
    with open(os.path.join(ROOT, path), encoding="utf-8") as fh:
        return fh.read()


def members() -> list[tuple[str, str, str]]:
    """返回 [(姓名, 学号, GitHub 账号)]，来源为团队章程 §2 成员表。"""
    out: list[tuple[str, str, str]] = []
    for line in read(CHARTER).splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 4 and re.fullmatch(r"\d{10}", cells[1] or ""):
            out.append((cells[0], cells[1], cells[2]))
    if not out:
        raise SystemExit(f"未能从 {CHARTER} 解析出成员表。")
    return out


def git_log() -> list[tuple[str, str, str]]:
    """返回 [(作者名, 邮箱, ISO 日期)]，develop 分支、排除 merge commit。"""
    cmd = ["git", "-C", ROOT, "log", BRANCH, "--no-merges", "--date=short", "--format=%an\t%ae\t%ad"]
    try:
        raw = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    except subprocess.CalledProcessError as exc:  # pragma: no cover - 环境问题
        raise SystemExit(f"git log 执行失败：{exc.stderr.strip()}")
    rows: list[tuple[str, str, str]] = []
    for line in raw.splitlines():
        parts = line.split("\t")
        if len(parts) == 3:
            rows.append((parts[0], parts[1], parts[2]))
    return rows


def attribute(name: str, email: str, team: list[tuple[str, str, str]]) -> str | None:
    """把一个提交归属到 GitHub 账号；归不上返回 None。"""
    m = NOREPLY_RE.match(email.lower())
    noreply_user = m.group(1).lower() if m else None
    email_user = email.split("@")[0].lower() if "@" in email else ""
    for cn_name, _sid, account in team:
        acc = account.lower()
        if noreply_user == acc or email_user == acc:
            return account
        if name == account or name == cn_name:
            return account
    return None


SELF_TEST_TEAM = [("张三", "2024000001", "zhangsan"), ("李四", "2024000002", "lisi")]


def run_self_test() -> int:
    failures: list[str] = []
    cases = [
        ("zhangsan", "zhangsan@qq.com", "zhangsan"),
        ("张三", "zhangsan@qq.com", "zhangsan"),
        ("EricShuai", "63332204+Borair@users.noreply.github.com", None),  # 非本样本成员
        ("李四", "lisi2024@163.com", "lisi"),
        ("朱淦", "someone@qq.com", None),
    ]
    for name, email, want in cases[:2] + cases[4:]:
        got = attribute(name, email, SELF_TEST_TEAM)
        if got != want:
            failures.append(f"attribute({name}, {email}) = {got!r}，期望 {want!r}")

    # noreply 邮箱按 GitHub 账号归属，即使作者名是别名
    team = [("帅博文", "2023117306", "Borair")]
    if attribute("EricShuai", "63332204+Borair@users.noreply.github.com", team) != "Borair":
        failures.append("noreply 邮箱应按账号归属到 Borair")

    if failures:
        print("自检失败：")
        for f in failures:
            print("  - " + f)
        return 1
    print("自检通过：账号邮箱、中文名、noreply 别名三种写法都能正确归属，野生邮箱不误判。")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="按人统计提交证据")
    parser.add_argument("--check", action="store_true", help="有人 0 提交或存在未归属提交时退出码 1")
    parser.add_argument("--self-test", action="store_true", help="先跑归属规则自检")
    args = parser.parse_args()

    if args.self_test and run_self_test() != 0:
        return 1

    team = members()
    rows = git_log()
    if not rows:
        print(f"{BRANCH} 分支在本地克隆里看不到任何提交，请先 git fetch --unshallow。")
        return 1

    counts: dict[str, int] = {acc: 0 for _n, _s, acc in team}
    first: dict[str, str] = {}
    last: dict[str, str] = {}
    unmapped: list[tuple[str, str, str]] = []
    for name, email, day in rows:
        acc = attribute(name, email, team)
        if acc is None:
            unmapped.append((name, email, day))
            continue
        counts[acc] += 1
        first[acc] = min(first.get(acc, day), day)
        last[acc] = max(last.get(acc, day), day)

    print(f"口径：`git log {BRANCH} --no-merges`，共 {len(rows)} 个提交；名单来源 {CHARTER}。\n")
    print("| 姓名 | GitHub 账号 | 提交数 | 首次 | 最近 |")
    print("| --- | --- | --- | --- | --- |")
    for cn_name, _sid, account in team:
        print(f"| {cn_name} | `{account}` | {counts[account]} | {first.get(account, '—')} | {last.get(account, '—')} |")

    zero = [acc for acc, n in counts.items() if n == 0]
    if unmapped:
        print(f"\n未归属提交 {len(unmapped)} 个（作者名 + 邮箱都匹配不上名单，未计入任何人）：")
        seen: set[tuple[str, str]] = set()
        for name, email, day in sorted(unmapped):
            key = (name, email)
            if key in seen:
                continue
            seen.add(key)
            days = sum(1 for n, e, _d in unmapped if (n, e) == key)
            print(f"  - {name} <{email}>：{days} 个（最早 {day}）")

    if zero or unmapped:
        if zero:
            print(f"\n有 0 提交的成员：{'、'.join(f'`{a}`' for a in zero)}")
        if args.check:
            return 1
        print("\n（未加 --check，退出码 0；加 --check 会因上述问题失败）")
        return 0

    print(f"\n全部通过：{len(team)} 名成员在 {BRANCH} 上都有本人提交，且没有归属不明的提交。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
