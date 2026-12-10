# 逐人提交证据核查（对应验收清单 §7 T2）· 2026-12-10

> 整理人：彭耀阳（`pengyaoyang111` / SM），由 AI 助手协助统计。
> 目的：把 T2 里「逐人核对本人提交」从"人工翻 PR 列表"变成一条可复跑的命令。
> 口径：`git log develop --no-merges`，名单取自 `docs/团队章程v1.0.md` §2。

## 1. 结论

| 姓名 | GitHub 账号 | 提交数 | 首次 | 最近 |
| --- | --- | --- | --- | --- |
| 林恺洋 | `Lin-Kaiyang2412` | 36 | 2026-10-22 | 2026-12-10 |
| 彭耀阳 | `pengyaoyang111` | 18 | 2026-10-27 | 2026-12-10 |
| 彭咸哲 | `lemonripe` | 10 | 2026-10-26 | 2026-10-31 |
| 帅博文 | `Borair` | 5 | 2026-10-23 | 2026-11-04 |
| 朱淦 | `zgabcd1` | 26 | 2026-10-23 | 2026-12-03 |

- **5/5 名成员在 `develop` 上都有本人提交**，T2 里「至少 1 次本人提交」这半条对 5 人全部成立；
- **没有归属不明的提交**（95 个提交的作者名+邮箱全部能对上名单）；
- T2 的另一半「至少 1 次对他人 PR 的评审」不归本脚本管，用 `scripts/review_audit.py`（#118）按 PR 拉取。

## 2. 为什么 T2 一直"核对不完"：`--author` 是个陷阱

清单给的办法是「打开 `git log --author=<本人 GitHub 账号>`」。实测这条命令会漏人：

| 提交里的作者名 | 邮箱 | 归属 |
| --- | --- | --- |
| `EricShuai` | `63332204+Borair@users.noreply.github.com` | 帅博文（`Borair`） |
| `朱淦` | `1281174309@qq.com` | 朱淦（`zgabcd1`） |
| `Lin-Kaiyang2412` | `lin-kaiyang2412@users.noreply.github.com` | 林恺洋（同一人另一邮箱） |

- `git log --author=Borair` 匹配不到 `EricShuai`，帅博文的 5 个提交会全部漏掉；
- GitHub 的贡献图按**邮箱**归属，所以网页上看得见、命令行查不到，两边数字自然对不上。

本脚本因此把归属规则固定为「邮箱优先（含 `+账号@users.noreply.github.com` 形式），其次作者名等于 GitHub 账号或中文名」，匹配不上的一律列为「未归属」而不是"就近塞给某人"。

## 3. 需要本人说明的一点（不是缺陷）

彭咸哲（`lemonripe`）的最近一次提交是 **2026-10-31**，此后 5 周多在 `develop` 上没有新提交。
按 T2 的字面口径（≥1 次本人提交）仍成立，本文不据此判定任何问题；但若验收方追问
"持续贡献"，这属于需要本人说明的事实，而不是文档能替他回答的事。同理，帅博文最近提交
为 2026-11-04。

## 4. 复现

```bash
git fetch --unshallow        # 浅克隆必须先补历史，否则统计只覆盖可见的那一段
python3 scripts/check_contribution_evidence.py            # 打印统计表
python3 scripts/check_contribution_evidence.py --self-test # 先验证归属规则
python3 scripts/check_contribution_evidence.py --check     # 有人 0 提交/存在未归属提交则退出码 1
```

**没有接进 CI**：这是"交付前核对一次"的证据工具，不是每次 PR 都该跑的回归门禁——
某位成员一段时间没提交是正常的项目状态，不该把 CI 弄红。需要卡的时候用 `--check`。

## 5. 边界

- 只统计 `develop` 分支、排除 merge commit，与 GitHub 贡献图同口径；`sprint/*` 分支上的
  未合并提交不计入；
- 只回答"有没有本人提交"，不评价提交质量，也不代替对他人 PR 的评审证据；
- 名单与账号仍只在团队章程一处维护，脚本只读。
