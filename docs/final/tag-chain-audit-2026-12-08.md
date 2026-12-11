# 版本标签链一致性核对与订正（2026-12-08）

> 核对人：彭耀阳（`pengyaoyang111` / SM）
> 触发：答辩 PPT（PO 的 #102）已补 v1.0.1 标签，但同仓库两份 Markdown 交付文档仍停在 v1.0.0，且 release-notes 自身标签链表与文首版本声明不一致。
> 结论先行：仓库实际有 **6 个标签**（v1.0.1 于 2026-12-03 发布），但 `docs/final/release-notes.md` §2 标签链表只列 5 个、`docs/final/final-delivery-checklist.md` D5/§5 也停在 v1.0.0。本次只补这两处的标签链事实，不改任何历史快照表述、不碰 PPT（PO 的 #102 独占）。

## 1. 核对口径

- 一手来源：GitHub Tags API、Release API、Commit API，以及 `git compare` 的 develop/main 关系；不依赖二手转述。
- 核对对象：release-notes 的「§2 版本标签链」、验收清单的「D5 代码提交历史」与「§5 发布说明」行。
- 边界：只同步「已发生且可实测」的标签事实；文档里带成文时点的历史快照（如"ADR-001~010"、各 Sprint 基线 commit）一律不改，避免与其基线对不上（与 #104 同一口径）。

## 2. 实测证据

### 2.1 标签实际清单（Tags API，`per_page=100`）

| 标签 | 提交（短） |
|---|---|
| v1.0.1 | `3d5faed` |
| v1.0.0 | `026f2e5` |
| v0.9.0 | `502bbd6` |
| v0.3.0 | `ca38d40` |
| v0.2.0 | `7a974d4` |
| v0.1.0 | `587e692` |

共 6 个。

### 2.2 v1.0.1 的时间与归属（Release / Commit / Compare API）

- `v1.0.1` Release：`published_at = 2026-12-03T03:38:55Z`，`name = v1.0.1 · 补丁版`。
- 标签指向 commit `3d5faed`，提交时间 `2026-12-03T03:37:55Z`，提交信息「chore(release): 同步 develop 到 main，作为 v1.0.1 发布基线（#68）」。
- `git compare develop...3d5faed`：`status = diverged`，`ahead_by = 2`，`behind_by = 35` —— v1.0.1 位于 main 发布基线，与当前 develop 分叉，不是 develop 的祖先。

### 2.3 与文档的差距

| 文档位置 | 原文 | 实际 | 判定 |
|---|---|---|---|
| release-notes 文首 | 「版本：v1.0.1（2026-11-19）」 | 内容成文 11-19、标签 12-03 | 不矛盾，保留（11-19 是补丁内容时点） |
| release-notes §2 标签链 | 5 行，止于 v1.0.0；注「5 个标签均落在 develop 与 main 共同历史」 | 6 个标签，v1.0.1 不在共同历史 | **漏记 + 表述需限定** |
| 验收清单 D5 | 「v0.1.0 → v1.0.0」，列 5 个标签 | 6 个，末端 v1.0.1 | **漏记** |
| 验收清单 §5 发布说明 | 「v1.0.0 Release Notes」 | 文档已是 v1.0.1（含 v1.0.0 首发） | **过期** |

## 3. 本次修改

- `docs/final/release-notes.md` §2：标签链补 `v1.0.1 @ 3d5faed（2026-12-03）`一行；把"5 个标签均落在共同历史"限定为"前 5 个"，并单独说明 v1.0.1 在 main 发布基线上、与 develop 分叉（附实测 ahead/behind）；补一行订正留痕。
- `docs/final/final-delivery-checklist.md` D5：标签链末端改为 v1.0.1，标签列表补 v1.0.1 及其 commit/日期。
- `docs/final/final-delivery-checklist.md` §5 发布说明：改为「v1.0.1 Release Notes（含 v1.0.0 首发说明）」。

## 4. 可复现脚本

```python
import json, urllib.request

REPO = "hbuas-se-2026fall/cs2412-team05-campus-overflow"
H = {"User-Agent": "tag-audit", "Accept": "application/vnd.github+json"}

def get(path):
    return json.load(urllib.request.urlopen(
        urllib.request.Request("https://api.github.com/repos/" + REPO + path, headers=H)))

tags = get("/tags?per_page=100")
print("标签数:", len(tags))
for t in tags:
    print(" ", t["name"], t["commit"]["sha"][:7])

rel = get("/releases/tags/v1.0.1")
print("v1.0.1 发布:", rel["published_at"])

cmp = get("/compare/d94b4e23b495e0907536181b3bd6e61c8b74592e...3d5faed096")
print("develop...v1.0.1:", cmp["status"],
      "ahead", cmp["ahead_by"], "behind", cmp["behind_by"])
```

预期：标签数 6；v1.0.1 发布 2026-12-03；compare 为 `diverged`（ahead 2 / behind 35）。

## 5. 边界与不做什么

- 不改答辩 PPT（`.pptx`）——PO 的 #102 独占该文件的 v1.0.1 同步，避免冲突。
- 不改 release-notes §7「ADR-001~010」等带成文时点的历史快照；ADR-011 的索引问题由 #104 单独处理，口径一致。
- 不改验收清单 §6 第 4 条的 AI 声明计数（由 #105 核对报告给出订正建议，PO 维护正文）。
- 不打新标签、不移动 v1.0.0/v1.0.1 标签——只改文档表述，不触碰 Git 历史。

## 6. AI 使用说明（按指导书 §9.3）

本报告的脚本编写、标签与 Release/commit 数据核对、文档起草使用了 **AI 编程助手** 辅助，特此声明：

- **AI 参与**：核对脚本编写、API 数据提取与表格排版、措辞整理；
- **本人决定**：核对口径（只同步可实测的标签事实、历史快照刻意不改）、改动范围（2 份 Markdown、不碰 PPT）、是否提交；
- **复核责任**：文中每一处事实（标签数、commit 短号、发布时间、ahead/behind 数）均来自 GitHub API 一手输出，可现场运行 §4 脚本复现。

如对任一表述有疑问，请在行级评论里追问。
