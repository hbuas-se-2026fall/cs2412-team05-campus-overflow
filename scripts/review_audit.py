#!/usr/bin/env python3
"""复核某个账号在一组 PR 上的评审提交（含空正文重复提交）。

为什么需要它：`docs/team/review-records.md` 里的「提交次数 / Approve / Request changes」
是按 review 事件逐条数的。只要在页面上多点了几次 Approve，数字就会被虚增，人眼很难发现。
本脚本按 PR 拉 `/pulls/{n}/reviews`，把「谁、什么状态、什么时候、正文多长」打成表，
并单独把**空正文**的提交列出来——这类记录不算评审，只是重复提交。

用法（公开仓库可匿名读；设 GITHUB_TOKEN 可提高限额）：

    # 在线拉取
    python3 scripts/review_audit.py --login pengyaoyang111 --prs 96,98,102,109

    # 离线复核：先用 API 存成 rv_<PR号>.json，再指向该目录
    python3 scripts/review_audit.py --login pengyaoyang111 --prs 96,98 --from-dir _state

    # 顺便看每个 PR 的全部评审人
    python3 scripts/review_audit.py --prs 96,98 --all

退出码：正常输出 0；请求失败 1。发现空正文提交不算错误（那是需要如实披露的事实）。
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

DEFAULT_REPO = "hbuas-se-2026fall/cs2412-team05-campus-overflow"
API = "https://api.github.com"


def fetch_reviews(repo: str, pr: int, token: str | None) -> list[dict]:
    url = f"{API}/repos/{repo}/pulls/{pr}/reviews?per_page=100"
    req = urllib.request.Request(url)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "campus-overflow-review-audit")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def load_reviews(repo: str, pr: int, from_dir: str | None, token: str | None) -> list[dict]:
    if from_dir:
        path = os.path.join(from_dir, f"rv_{pr}.json")
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    return fetch_reviews(repo, pr, token)


def main() -> int:
    ap = argparse.ArgumentParser(description="复核某账号在指定 PR 上的评审提交")
    ap.add_argument("--repo", default=DEFAULT_REPO)
    ap.add_argument("--prs", required=True, help="逗号分隔的 PR 号，例如 96,98,102,109")
    ap.add_argument("--login", help="只统计这个账号；省略则打印全部评审人")
    ap.add_argument("--from-dir", help="离线模式：读取该目录下的 rv_<PR>.json")
    ap.add_argument("--all", action="store_true", help="无论 --login 如何，都打印每个 PR 的全部评审")
    args = ap.parse_args()

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    prs = [int(x) for x in args.prs.replace(" ", "").split(",") if x]
    only = args.login

    total = empty = 0
    covered: set[int] = set()
    empties: list[tuple[int, str]] = []

    for pr in prs:
        try:
            reviews = load_reviews(args.repo, pr, args.from_dir, token)
        except (urllib.error.URLError, OSError) as exc:
            print(f"读取 #{pr} 失败：{exc}", file=sys.stderr)
            return 1

        if args.all or only is None:
            print(f"#{pr} 全部评审（{len(reviews)} 条）：")
            for r in reviews:
                body = (r.get("body") or "").strip()
                print(
                    f"    {r['user']['login']:<20} {r['state']:<18} "
                    f"{r['submitted_at']}  正文 {len(body)} 字"
                )
            print()

        mine = [r for r in reviews if only is not None and r["user"]["login"] == only]
        if not mine:
            continue
        covered.add(pr)
        total += len(mine)
        for r in mine:
            if not (r.get("body") or "").strip():
                empty += 1
                empties.append((pr, r["submitted_at"]))

    if only is None:
        return 0

    print(f"账号 {only}：{len(covered)} 个 PR 上共 {total} 次评审提交，其中空正文 {empty} 次")
    if empties:
        print("空正文提交（不计为评审，属于页面重试造成的重复提交）：")
        for pr, when in empties:
            print(f"    #{pr}  {when}")
    print(f"剔除空正文后：{total - empty} 次")
    return 0


if __name__ == "__main__":
    sys.exit(main())
