#!/usr/bin/env python3
"""核对每份会议纪要的「参会人」是否覆盖全部组员，并核对"已逐人确认"有没有证据。

背景：交付清单里长期挂着一条「参会人逐人确认待补」（D12 / Sprint 评审 / §7 T3）。
这条待办的问题在于它**不可核查**——"待补"到底是 5 个人里缺 1 个，还是缺 5 个，还是
早就补完了没人更新文档，任何人看清单都判断不出来。2026-12-09 的微信群逐人回复与截图
（#110 归档）之后，四份纪要的参会人行都改成了「已逐人确认」，但清单没有跟着改，
于是文档之间互相矛盾。

本脚本不去替人确认，只做三件可复现的事：

1. 以 `docs/团队章程v1.0.md` §2 的成员表为**唯一名单来源**（不硬编码人名，
   换人/改名时脚本自动跟着走）；
2. 对 `docs/meetings/` 下每份纪要（排除模板），检查「参会人」行是否覆盖全部成员，
   并输出 纪要 × 成员 的覆盖矩阵；
3. 若纪要声明了「已逐人确认」，则要求在**同一行**给得出证据（图片/文件链接），
   且该证据文件在仓库里真实存在。声明了确认却拿不出证据，等同于没确认。

用法：
    python3 scripts/check_meetings.py           # 校验，有问题退出码 1
    python3 scripts/check_meetings.py --matrix  # 打印覆盖矩阵（人 × 会议）

CI 里由 `.github/workflows/docs-links.yml` 调用。
"""

from __future__ import annotations

import argparse
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHARTER = os.path.join("docs", "团队章程v1.0.md")
MEETING_GLOB = os.path.join("docs", "meetings", "*.md")
TEMPLATE = "meeting-minutes-template.md"

ATTENDEE_ROW_RE = re.compile(r"^\|\s*参会人\s*\|(.*)\|\s*$", re.MULTILINE)
LINK_RE = re.compile(r"!?\[[^\]]*\]\(\s*([^)\s]+)")
CONFIRM_MARKERS = ("已逐人确认", "逐人确认")
# 引用其他纪要的写法：`2026-10-27-sprint-3-retro.md`
REF_MEETING_RE = re.compile(r"`?(\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.md)`?")
# 行动项表格必须具备的表头，缺列就无法追踪闭环
ACTION_HEADERS = ("负责人", "截止", "验收标准")


def read(path: str) -> str:
    with open(os.path.join(ROOT, path), encoding="utf-8") as fh:
        return fh.read()


def roster() -> list[str]:
    """从团队章程 §2 成员表取姓名，作为唯一名单来源。"""
    text = read(CHARTER)
    names: list[str] = []
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        # 成员表行：姓名 | 学号 | GitHub 账号 | 角色（学号为 10 位数字）
        if len(cells) == 4 and re.fullmatch(r"\d{10}", cells[1] or ""):
            names.append(cells[0])
    if not names:
        raise SystemExit(f"未能从 {CHARTER} 解析出成员表，请检查格式。")
    return names


def meeting_files() -> list[str]:
    files = [p for p in sorted(glob.glob(os.path.join(ROOT, MEETING_GLOB))) if not p.endswith(TEMPLATE)]
    return files


SELF_TEST_MEMBERS = ["甲", "乙", "丙"]
SELF_TEST_GOOD = (
    "# 样本\n\n"
    "| 项 | 内容 |\n| --- | --- |\n"
    "| 参会人 | 甲、乙、丙——**已逐人确认**（截图 [shot.png](shot.png)） |\n\n"
    "| 行动项 | 负责人 | 截止 | 验收标准 |\n| --- | --- | --- | --- |\n"
    "| X | 甲 | 明天 | 完成 |\n"
)


def run_self_test(charter_members: list[str]) -> int:
    """用内置样本证明"该报的能报、合理变体不误报"。"""
    import tempfile

    failures: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, "docs", "meetings"), exist_ok=True)
        base = os.path.join(tmp, "docs", "meetings")
        open(os.path.join(base, "shot.png"), "wb").close()
        open(os.path.join(base, "2026-01-01-ref.md"), "w", encoding="utf-8").close()

        no_table = SELF_TEST_GOOD.replace("| X | 甲 | 明天 | 完成 |", "").replace(
            "| 行动项 | 负责人 | 截止 | 验收标准 |", "| 行动项 | 负责人 |")
        cases = {
            "合规样本": (SELF_TEST_GOOD, 0),
            "缺一人": (SELF_TEST_GOOD.replace("、丙", ""), 1),
            "无证据": (SELF_TEST_GOOD.replace("（截图 [shot.png](shot.png)）", ""), 1),
            "证据不存在": (SELF_TEST_GOOD.replace("(shot.png)", "(missing.png)"), 1),
            "缺行动项表": (no_table, 1),
            "无参会人行": ("# 样本\n\n正文没有参会人字段。\n", 1),
        }
        for label, (text, expect) in cases.items():
            _c, problems, _n = check_text("<" + label + ">", text, base, SELF_TEST_MEMBERS)
            if len(problems) != expect:
                failures.append(f"{label}：应报 {expect} 条，实际 {len(problems)} 条 → {problems}")

        ref_text = SELF_TEST_GOOD.replace(
            "| 行动项 | 负责人 | 截止 | 验收标准 |\n| --- | --- | --- | --- |\n| X | 甲 | 明天 | 完成 |",
            "> 行动项即 `2026-01-01-ref.md` 中的 A1~A3。")
        _c, probs, notes = check_text("<引用式>", ref_text, base, SELF_TEST_MEMBERS)
        if probs or not notes:
            failures.append(f"引用式行动项不应判缺陷，实际 problems={probs} notes={notes}")
        if not check_text("<引用式坏目标>", ref_text.replace("2026-01-01-ref.md", "2026-01-02-nope.md"),
                          base, SELF_TEST_MEMBERS)[1]:
            failures.append("引用了不存在的纪要却未报错")

    if len(charter_members) < 2:
        failures.append(f"从团队章程只解析出 {len(charter_members)} 名成员，疑似成员表格式变了")

    if failures:
        print(f"自检失败 {len(failures)} 项：")
        for f in failures:
            print("  - " + f)
        return 1
    print("自检通过：缺人/缺证据/证据不存在/缺行动项均能报，合规样本与引用式行动项不误报。")
    return 0


def check_text(rel: str, text: str, base_dir: str, members: list[str]) -> tuple[list[str], list[str], list[str]]:
    """对一份纪要正文做检查，返回 (覆盖到的成员, 问题, 备注)。

    正文与基准目录都由调用方传入，自检样本才能复用同一套规则；否则"检查通过"
    只说明脚本没崩，不能说明规则还在起作用。
    """
    problems: list[str] = []
    notes: list[str] = []

    m = ATTENDEE_ROW_RE.search(text)
    if not m:
        return [], [f"{rel}：缺「参会人」行（模板字段未填）"], []

    cell = m.group(1)
    covered = [name for name in members if name in cell]
    missing = [name for name in members if name not in cell]
    if missing:
        problems.append(f"{rel}：参会人缺 {'、'.join(missing)}")

    claims_confirmed = any(marker in cell for marker in CONFIRM_MARKERS)
    if claims_confirmed:
        evidence = [t for t in LINK_RE.findall(cell) if not t.startswith(("http://", "https://", "#"))]
        if not evidence:
            problems.append(f"{rel}：声明「已逐人确认」但同一行没有给证据（截图/记录链接）")
        for target in evidence:
            resolved = os.path.normpath(os.path.join(base_dir, target.split("#")[0]))
            if not os.path.isfile(resolved):
                problems.append(f"{rel}：确认证据 {target} 在仓库里不存在")

    if not all(h in text for h in ACTION_HEADERS):
        # 有的纪要不重复贴行动项表，而是显式引用另一份纪要的行动项（如 Sprint Review
        # 引用回顾会的 A1~A6）。这属于结构变体而非缺列，但要求引用目标真实存在。
        referenced = sorted(set(REF_MEETING_RE.findall(text)))
        referenced = [r for r in referenced if r != os.path.basename(rel)]
        if referenced and "行动项" in text:
            where = "、".join(f"`{r}`" for r in referenced)
            notes.append(f"{rel}：行动项以引用方式给出（指向 {where}），不另列表")
            for r in referenced:
                if not os.path.isfile(os.path.join(base_dir, r)):
                    problems.append(f"{rel}：引用的纪要 {r} 不存在")
        else:
            problems.append(f"{rel}：行动项表缺列，也没引用其他纪要的行动项"
                            f"（需包含 {'/'.join(ACTION_HEADERS)}）")

    return covered, problems, notes


def main() -> int:
    parser = argparse.ArgumentParser(description="核对会议纪要参会人覆盖与确认证据")
    parser.add_argument("--matrix", action="store_true", help="打印 纪要 × 成员 覆盖矩阵")
    parser.add_argument("--self-test", action="store_true", help="先跑内置样本自检")
    args = parser.parse_args()

    members = roster()
    if args.self_test and run_self_test(members) != 0:
        return 1
    files = meeting_files()
    if not files:
        print("docs/meetings/ 下没有纪要文件。")
        return 1

    rows: list[tuple[str, list[str]]] = []
    problems: list[str] = []
    notes: list[str] = []
    for path in files:
        rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
        text = open(path, encoding="utf-8").read()
        covered, probs, nts = check_text(rel, text, os.path.dirname(path), members)
        rows.append((os.path.basename(path), covered))
        problems.extend(probs)
        notes.extend(nts)

    print(f"名单来源：{CHARTER}（{len(members)} 人：{'、'.join(members)}）")
    print(f"会议纪要：{len(files)} 份，覆盖单元格合计 {len(files) * len(members)} 个。\n")

    if args.matrix or problems:
        head = "| 纪要 | " + " | ".join(members) + " | 覆盖 |"
        sep = "| --- | " + " | ".join("---" for _ in members) + " | --- |"
        print(head)
        print(sep)
        for name, covered in rows:
            cells = ["✓" if m in covered else "—" for m in members]
            print(f"| {name} | " + " | ".join(cells) + f" | {len(covered)}/{len(members)} |")
        print()

    if notes:
        print("备注（不算缺陷的合理变体）：")
        for n in notes:
            print("  - " + n)
        print()

    if problems:
        print(f"发现 {len(problems)} 处问题：")
        for p in problems:
            print("  - " + p)
        return 1

    total = len(files) * len(members)
    print(f"全部通过：{len(files)} 份纪要的参会人都覆盖全部 {len(members)} 名成员"
          f"（{total}/{total} 格），声明确认的均已附存在的证据文件。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
