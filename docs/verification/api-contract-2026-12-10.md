# API 契约核对：前端调用 / 后端路由 / Postman 集合（2026-12-10）

> 基线：`develop` @ `1335834`。三方规模：后端 43 条路由（Controller 42 + 过滤链 1）、前端 24 条调用、Postman 集合 13 条（核对前 4 条）。
> 结论：**前端 24 条调用全部命中后端路由，无 404 风险；Postman 从 4 条补到 13 条；后端有 19 条路由 C 端页面未调用，其中 5 条属真实功能缺口**。新增 `scripts/check_api_contract.py` 与独立 status check 防复发。

## 1. 为什么要机械核对

路径错配不会在编译期暴露：前端 `fetch('/api' + path)` 拼出一个后端不存在的路径，TS 类型检查、ESLint、后端单测（走 MockMvc 直接调 Controller）全部通过——只有真人点到那个按钮才 404，而后端返回的是 Problem Details 的 404，与「资源不存在」同一个状态码，很容易被读成「这个功能还没做」。

Postman 集合同理：它是评审/答辩现场手工点的入口，路径写错就是演示当场翻车，而集合本身没有任何东西会告诉你它错了。

## 2. 核对结果

### 2.1 前端 → 后端：24/24 命中

按域分布：认证 5（csrf/register/login/logout/me）、问答 8（列表、详情、发布、删除、回答、采纳、认证回答、投票）、评论 1、发现 3（搜索、相关、热门标签）、声誉 3（排行榜、声誉档案、悬赏）、通知 3（列表、未读数、全部已读）、悬赏详情 1。

**没有一条调用指向不存在的路由**，说明 `api.ts` 的 `request()` 封装在演进过程中没有留下旧路径。

### 2.2 一条容易误判的路由：`POST /api/v1/auth/logout`

`AuthController` 里没有 `@PostMapping("/logout")`——登出由 Spring Security 过滤链处理（`SecurityConfig` 第 89 行 `.logoutUrl("/api/v1/auth/logout")`）。**只扫 `*Controller.java` 的朴素比对会把前端这条调用判成「后端没有」**，然后诱导人去前端删掉登出按钮。

脚本因此单独识别过滤链声明的路由，并在 `--report` 里标注来源；`--self-test` 里专门有一条反例：关掉过滤链识别后，同一条调用必须被报成错误。这条结论是本次核对里最值得留下的一条：**契约的边界不等于注解的边界**。

### 2.3 后端 → 前端：19 条未被 C 端页面调用

| 分类 | 条数 | 路由 | 判断 |
|---|---|---|---|
| 管理端 | 5 | `GET /admin/users`、`POST /admin/users`、`POST /admin/users/{id}/verify`、`PUT /admin/users/{id}/role`、`GET /admin/reputation/reconciliation` | C 端 SPA 本就没有管理界面，属预期（管理端走 Postman/接口直调） |
| 课程域 | 8 | `GET/POST /courses`、`GET /courses/mine`、`POST /courses/{id}/join`、`GET/PUT /courses/{id}/applications`、`GET/PUT /courses/{id}/members` | 同上：课程管理是教师/管理员动作，无 C 端入口 |
| 个人资料 | 1 | `PUT /auth/me` | 界面未提供「改昵称/邮箱」入口 |
| **功能缺口** | **5** | `PUT /questions/{id}`（编辑问题）、`PUT /answers/{id}`（编辑回答）、`DELETE /answers/{id}`（删除回答）、`POST /notifications/{id}/read`（单条已读）、`GET /users/{id}/reputation/ledger`（声誉流水） | **后端能力已实现且有测试，前端无任何入口** |

最后 5 条不是路径错配，而是「有后端、没界面」。它们不影响构建，但影响两件事：一是答辩时被问「编辑问题在哪」会答不上来；二是 `PUT /questions/{id}` 的权限规则（只有提问者或课程管理者，`QA-1003`）、`DELETE /answers/{id}` 的规则（被采纳的回答不能由回答者删除，`QA-2002`）只在后端测试里被验证过，没有任何界面路径能走到。**本核对只列清单，不代为决定是否补界面**——补界面属需求范围决策。

### 2.4 Postman 集合：4 条 → 13 条

核对前集合只有 4 条（注册、登录、取 CSRF、发布问题），对应的是 S2 骨架验收，覆盖 42 条 Controller 路由的 9.5%。新增「演示闭环（对应 E2E-01 ~ E2E-04）」9 条：

| 条目 | 方法 路径 | 为什么补 |
|---|---|---|
| 问题列表（最新） | `GET /questions?page=1` | E2E-01 断言「首页最新列表出现」 |
| 问题详情 | `GET /questions/{{questionId}}` | QS-01 的观测入口（P95 ≤ 300ms） |
| 搜索问题 | `GET /search/questions?q=…` | E2E-02 检索链路 |
| 热门标签 | `GET /tags/popular?limit=15` | 首页侧栏依赖 |
| 发布回答 | `POST /questions/{{questionId}}/answers` | E2E-02 回答 |
| 投票 | `PUT /votes` | E2E-02 投票；`QA-1015` 自助投票拦截 |
| 发表评论 | `POST /comments` | 评论链路的 404/422 分支 |
| 我的通知 | `GET /notifications?page=1` | E2E-03 通知 |
| 排行榜 | `GET /leaderboard?period=week` | E2E-03 声誉展示 |

新增变量 `questionId`（默认 `1`）。非 GET 条目沿用集合既有约定带 `X-XSRF-TOKEN: {{csrfToken}}` 头——**这个变量默认是空的，必须先跑「获取 CSRF Token」并从 Cookie 取值填入**，否则会得到 `AUTH-403-CSRF`。

未收录的 30 条（管理端、课程申请、编辑类）需要真实数据与角色（教师/管理员），写进去也只能得到 403/404 的空壳请求，反而稀释演示入口。**请求体字段取自前端 `api.ts` 的生产调用（`{ body }`、`{ targetType, targetId, value }`）**，但本机没有 JDK/Docker 运行栈，未逐个执行；「路径对但必填字段仍缺」属运行态验证范围（见 §4）。

## 3. 新增校验：`scripts/check_api_contract.py`

纯标准库，四步：解析前端（只认 `request(...)` / `get(...)` 两种封装，剥离查询串，`${...}` 归一成 `{}`）→ 解析 Controller（类级 `@RequestMapping` + 方法级 `@XxxMapping`，`{var}` 归一成 `{}`）→ 解析集合 JSON（`{{baseUrl}}` 整段去掉，`{{questionId}}` 归一成 `{}`）→ 三方比对。

判定规则：

- 前端 / Postman 有、后端无 ⇒ **失败**（退出码 1），报出文件与行号；
- 后端有、前端未调用 ⇒ 只进 `--report`，不判失败（管理端接口本就不该被 C 端页面调用）；
- 前端同一条调用重复定义 ⇒ 失败（通常意味着重构后留了旧函数）。

`--self-test` 的 7 类反例：

1. 好样本全绿（含过滤链上的 logout）；
2. 关掉过滤链识别后，logout 必须被报错——证明 §2.2 的必要性；
3. 前端路径拼错（`/v1/question/{id}`）；
4. 方法不匹配（PUT 写成 POST）；
5. Postman 集合路径拼错（命中数必须正确统计）；
6. 前端重复定义；
7. 漏写 `/api` 前缀；以及 `{{baseUrl}}` 与路径变量分别归一（整段删除 vs `{}`）。

```bash
$ python3 scripts/check_api_contract.py --self-test
自检通过：解析正确、好样本全绿、7 类错配均能报出。

$ python3 scripts/check_api_contract.py
OK: 前端 24 条调用 / Postman 13 条 均能在后端 43 条路由中找到
```

## 4. 边界

- **只比对「方法 + 路径」**，不比对请求体字段、响应体结构、状态码与权限注解。字段级一致性靠前后端类型（`types.ts` 与 View 记录）与集成测试保证。
- 占位符名称被归一成 `{}`：`{id}` 与 `{questionId}` 视为同一路径。这是有意的——前端用什么变量名与后端 `@PathVariable` 的名字无关（按位置绑定）；代价是**占位符个数或顺序写错不会被发现**。
- 不验证运行时可达：路由存在 ≠ 能通（权限、CSRF、数据前置条件都可能拦住）。这一层由 `stack-smoke` 与 e2e 覆盖。
- 解析前端只认 `request()` / `get()` 两种封装形态；若将来引入第二种 http 客户端或裸 `fetch`，需要在 `RE_CALL` 里补形态，否则会漏（脚本会打印前端调用条数，条数异常下跌即是信号）。

## 5. 复发防护

新增 `.github/workflows/api-contract.yml`：纯标准库、秒级，PR 上单独显示为「API 契约核对」status check。改前端调用、改 Controller 映射、改 Postman 集合任一处，另两处没跟上就会红。
