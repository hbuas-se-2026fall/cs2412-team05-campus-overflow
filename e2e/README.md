# 端到端测试（Playwright）

对应答辩材料 **D4 测试报告** 的「端到端测试」层，以及 **模板 F** 现场演示中的「一键运行端到端测试」。

## 用例

| 编号 | 旅程 | 断言点 | 对应用户故事 |
| --- | --- | --- | --- |
| E2E-01 | 登录 → 发布带标签的问题 | 跳转详情页；首页最新列表出现该问题 | US-004 |
| E2E-02 | 搜索 → 回答 → 另一位用户投票 | 中文检索命中；回答出现；他人投票后票数 +1 | US-019 / US-007 / US-009 |
| E2E-03 | 提问 → 他答 → 采纳 | 「已采纳」标记出现；采纳按钮消失；通知中心出现该问题 | US-008 / US-013 / US-021 |
| E2E-04（负向） | 对已采纳的问题继续回答 | 界面给出「问题已采纳答案，不能继续回答」的拒绝提示，回答区无新增 | US-008 业务规则 |

## 怎么跑

```bash
cd e2e
npm ci
# 本地：用系统 Edge，不下载浏览器
npx playwright test
# CI / 无系统浏览器时：
npx playwright install --with-deps chromium
npx playwright test
```

环境变量：

| 变量 | 默认 | 说明 |
| --- | --- | --- |
| `E2E_BASE_URL` | `http://localhost:5173` | 本地 Vite；编排栈用 `http://localhost`（co-web 的 80 端口） |
| `E2E_CHANNEL` | 本地 `msedge` / CI 空 | 本地复用系统 Edge 或 Chrome，避免下载浏览器；CI 用自带 chromium |

前置条件：后端 8080 与前端 5173（或编排栈的 80）已起来，且 `demo` profile 的种子数据已导入（账号 `2023001/2023002/2023003`、`T2001`，密码统一 `Campus2026`）。

## 在 CI 里

`.github/workflows/stack-smoke.yml` 在「冒烟断言」之后新增两步：

1. **端到端测试（Playwright）**：`npm ci` → 安装 chromium → 对 `http://localhost` 跑全部用例；
2. **归档 E2E 报告**：把 `playwright-report/` 与 `test-results/` 复制进 `evidence/`，随 artifact 一起上传。

这样每次编排冒烟都会产出可下载的 E2E 报告，D4 需要的「端到端测试连续运行记录」直接取自 Actions 构件。

## 已知边界

- 用例是**有状态**的（会创建问题、回答、投票），只适合跑在一次性环境或本地 demo 库上；CI 用完即销毁，不受影响。
- 依赖种子数据的两条固定问题（「红黑树…」已采纳、「MySQL ngram…」未采纳）来覆盖正负两条回答规则。
