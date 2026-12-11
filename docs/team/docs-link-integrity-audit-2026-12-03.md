# 文档链接完整性核对与断链修复 · 2026-12-03

> 整理人：彭耀阳（`pengyaoyang111` / SM），由 AI 助手协助扫描核对。
> 范围：`develop` 分支 `docs/` 全部 Markdown（排除 JaCoCo 自动生成的 `jacoco-resources/`）+ 根目录 `README.md`。
> 性质：纯文档质量修复——不改任何观点、不改他人结论、不碰代码与测试、不依赖 secrets/服务器/真人确认。
> 复现：脚本随文附后，任何人可在仓库根目录重跑，结果应一致。

## 1. 为什么做这件事

角色承诺书（本人 `role-commitment-pengyaoyang.md` 第 7 条）把「维护团队材料、保持文档与实际一致」列为 SM 职责。链接失效是客观、可复现的文档缺陷：点开是 404，评审或答辩时会被追问。本次用脚本全量扫描，而非人工抽查。

## 2. 方法与口径

- 解析每个 `.md` 中的 Markdown 链接 `[文字](目标)`；
- 跳过外链（`http(s)://`、`mailto:`）、锚点（`#`）、`data:`；
- 对相对链接，按「该文件所在目录」解析为实际路径，判断目标是否存在；
- 目录：`docs/` 下所有 `.md` + `README.md`，共 80 个文件；排除 JaCoCo 报告目录（非人工维护）。

扫描脚本（仓库根目录执行，Python 3）：

```python
import os, re, urllib.parse
broken, total, md_files = [], 0, []
for dp, dn, fn in os.walk('docs'):
    if 'jacoco-resources' in dp:
        continue
    for f in fn:
        if f.endswith('.md'):
            md_files.append(os.path.join(dp, f))
md_files += ['README.md']
for path in md_files:
    text = open(path, encoding='utf-8', errors='ignore').read()
    for m in re.finditer(r'\[[^\]]*\]\(([^)]+)\)', text):
        target = m.group(1).strip()
        if not target or target.startswith(('http://', 'https://', '#', 'mailto:', 'data:')):
            continue
        t = urllib.parse.unquote(target.split('#')[0].split(' ')[0])
        if not t:
            continue
        total += 1
        resolved = os.path.normpath(os.path.join(os.path.dirname(path), t))
        if not os.path.exists(resolved):
            broken.append((path, target))
print(f"{len(md_files)} md / {total} 相对链接 / {len(broken)} 断链")
for p, t in broken:
    print(f"  [{p}] -> {t}")
```

## 3. 结果

修复前：**80 个 md / 52 条相对链接 / 2 条断链**，且 2 条都指向不存在的文件：

| 位置 | 原链接 | 问题 |
| --- | --- | --- |
| `docs/team/role-commitment-zhugan.md:54` | `[roster.md](roster.md)` | 仓库内无 `docs/team/roster.md` |
| `docs/team/role-commitment-zhugan.md:54` | `[charter-v1.0.md](charter-v1.0.md)` | 仓库内无 `docs/team/charter-v1.0.md` |

这 2 条的本意是引用团队章程中的「成员角色」与「职责矩阵」。仓库实际文件是 `docs/团队章程v1.0.md`（§2 成员与角色、§3 角色职责矩阵）。对照其余 4 位成员的角色承诺书，均写作 `[团队章程 v1.0](../团队章程v1.0.md)`——即只有朱淦这一份用了不存在的旧文件名，属明显的路径遗漏。

## 4. 修复

仅改 `docs/team/role-commitment-zhugan.md` 第 54 行一处，把两个失效链接改为指向团队章程对应章节，与其余成员写法对齐：

```diff
-> 本承诺书与 [roster.md](roster.md)、[charter-v1.0.md](charter-v1.0.md) 中的角色定义一致；
+> 本承诺书与 [团队章程 v1.0 §2 成员与角色](../团队章程v1.0.md)、[团队章程 v1.0 §3 职责矩阵](../团队章程v1.0.md) 中的角色定义一致；
```

- 未改动朱淦的角色定义、承诺内容或任何结论；
- 未改动其他文件；
- 未改动代码、测试、CI 配置。

## 5. 复验

修复后重跑同一脚本：**80 个 md / 52 条相对链接 / 0 条断链**。

```bash
git diff --check          # 通过，无空白错误
python3 <上述脚本>         # 输出 0 条断链
```

---

## 6. 边界与说明

- 本报告只核对**链接目标是否存在**，不判断目标文档内容是否正确或过期；
- 排除 JaCoCo 自动生成目录，因其为构建产物、非人工维护的链接源；
- 本报告主体是一次快照核对（develop `1296645`，#100 合并后）；2026-12-10 起同类问题
  已由 §7 的 CI 门禁持续覆盖，不必再依赖"记得重跑脚本"；
- 修复对象为团队共享文档，改动仅为失效路径纠正，不改变作者观点；如朱淦本人希望换一种表述，以作者意见为准。

---

## 7. 复发防护（2026-12-10）：把一次性扫描固化为 CI 门禁

§5 写的是「80 个 md / 52 条相对链接 / 0 条断链」，而 §6 自己也承认这只是**快照**：
以后谁再重命名一个文档，同样的 404 会重新出现，且没有人会记得再跑一遍脚本。所以补上
自动化门禁——`scripts/check_docs_links.py` 已由新增的
`.github/workflows/docs-links.yml` 在每次 PR 上执行（单独一个 workflow，只因它只依赖
Python 标准库、几秒跑完，不必跟 `ci.yml` 里需要 JDK/Node 的 job 一起排队）。

**它比 §2 的一次性脚本多做了三件事：**

1. **区分大小写**。`os.path.exists` 在 Windows/macOS 上不区分大小写，`docs/ADR/x.md`
   本地照样打得开，但 Git 索引与 GitHub 渲染是大小写敏感的。脚本改为比对仓库真实目录项，
   大小写不符单独报「路径大小写不匹配：仓库里实际是 `docs/adr/x.md`」。
2. **校验锚点**。`[xxx](其他文档.md#小节)` 的文件存在、锚点却可能指向一个已被改名的标题。
   脚本按 GitHub 的 slug 规则（小写、去标点、空格转 `-`、重名加 `-1`）反算标题锚点，
   同时接受手写的 `<a id>` / `<a name>`。
3. **带自检**。`--self-test` 用内置样本先证明"该报的能报"（缺文件、大小写、坏锚点），
   并证明代码块里被当作示例贴出来的坏链接**不会**误报。否则一次"全部通过"根本区分不了
   「文档真的没问题」和「校验逻辑写废了」。

**当前实测（develop `1335834`）：**

| 项 | 数值 |
| --- | --- |
| 扫描文件 | 101 个 Markdown（`docs/**` + 根 `README.md`） |
| 链接总数 | 150 条（含外链） |
| 仓库内相对链接 | 99 条 |
| 问题 | 0 |
| 自检 | 通过 |

**边界**：与 §6 一致，只校验"目标是否可达"，不判断目标内容是否过期；不校验外链（外站
可用性不属仓库可控范围）；`docs/reports/jacoco/**` 是构建产物，其生成的 HTML 不计入扫描源，
但被人工文档引用时仍会校验目标存在。

---

*本记录由 SM 整理，所有结论附可复现脚本与 diff；不含任何需要他人代签或环境配置才能验证的内容。*
