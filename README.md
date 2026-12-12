# FullStack Calculator

> 一个用于练手的前后端分离计算器。

---

## 项目概览

- **定位**：练手项目，目标是打通“前端页面 → HTTP 请求 → 后端 API → 返回数据 → 页面更新”的完整链路。
- **形态**：前后端分离。前端是静态页面，后端是独立运行的 API 服务，通过 JSON 通信。
- **数据存储**：历史记录存在后端内存中，**重启后端会清空**。这是当前阶段的预期行为。

### 技术栈

| 层 | 技术 | 选它的原因 |
|---|---|---|
| 前端 | 原生 HTML / CSS / JavaScript | 零构建工具，每行代码都直接对应“发请求、收响应、改页面”，适合建立直觉 |
| 后端 | Python 3.13 + FastAPI | 自带交互式 API 文档，Pydantic 自动校验 |
| 应用服务器 | Uvicorn | 监听端口、接收请求，交给 FastAPI 处理 |
| 数据校验 | Pydantic | 声明“请求/响应长什么样”，自动检查 |
| 版本管理 | Git / GitHub | 记录每一步演进 |

### 功能清单

- 输入数学表达式，点击计算，显示结果
- 后端做字符白名单校验 + 受限 `eval` 求值
- 后端记录最近 10 条成功计算的历史，最新在前
- 前端渲染历史列表，点击可回填表达式，支持一键清空
- 自动生成 Swagger 交互式文档

---

## 目录结构

```text
FullStackCalculator/
├── backend/
│   ├── app/
│   │   ├── __init__.py          # 使 app 成为 Python 包（空文件）
│   │   ├── main.py              # FastAPI 入口、CORS、路由、历史存储
│   │   └── schemas.py           # 请求 / 响应 / 历史记录的数据模型
│   └── requirements.txt         # 依赖清单（UTF-8 编码）
├── frontend/
│   ├── index.html               # 页面结构
│   ├── style.css                # 页面样式
│   └── app.js                   # 调用 API、渲染历史
├── .gitignore
└── README.md
```

---

## 快速开始

需要**两个终端窗口**，一个跑后端，一个跑前端。

### 终端 1：后端（端口 8000）

```powershell
cd backend
python -m venv .venv                          # 仅首次
.\.venv\Scripts\Activate.ps1                  # 激活
pip install -r requirements.txt               # 装依赖
uvicorn app.main:app --reload --port 8000     # 启动
```

> macOS / Linux 激活命令为 `source .venv/bin/activate`。
> 若 PowerShell 报“禁止运行脚本”，先执行一次：
> `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

启动成功后：

- API 根地址：http://127.0.0.1:8000
- 交互式文档：http://127.0.0.1:8000/docs

### 终端 2：前端（端口 5500）

在项目根目录执行：

```powershell
cd frontend
python -m http.server 5500
```

浏览器打开：**http://localhost:5500**

> 必须通过本地服务器访问，不能直接双击 `index.html`（`file://` 协议会触发更严格的跨域限制）。

---

# 搭建过程

按实际顺序分 4 个阶段。每阶段固定回答四件事：**目标 / 核心思路 / 踩坑 / 验证**。具体代码在对应文件里，这里不复述。

---

## 阶段 0：初始化仓库与项目骨架

### 目标

建立 GitHub 仓库、本地“前后端分离”目录骨架，并让 `.gitignore` 先于任何代码生效。

### 核心思路

- **单仓库（Monorepo）**：前后端放同一个 Git 仓库，根目录下用 `frontend/` 和 `backend/` 两个平行目录区分职责。比硬塞进一个 `src/` 更清晰，两套技术栈的依赖和构建互不干扰。
- **`.gitignore` 先于 `git add`**：`.venv/`、`__pycache__/` 这类目录体积大且与环境相关，必须在第一次提交前就忽略掉，否则一旦进入 Git 历史就很难彻底清除。
- **根目录一份 `.gitignore` 就够**：`node_modules/` 不带开头斜杠时，Git 会自动匹配所有层级下的同名目录，不需要在子目录重复写。

### 踩坑

- **空目录不被 Git 追踪**。`frontend/`、`backend/` 建好后在 GitHub 上不显示，因为里面没文件。要么直接放代码，要么放 `.gitkeep` 占位。
- **`git init` 必须在根目录**。在子目录里单独初始化，会被识别为“内嵌仓库”，推上去只显示灰色子模块链接。
- **Windows 有 CMD 和 PowerShell 两套终端**，命令语法完全不同。本项目命令全部按 PowerShell 写。判断方法：PowerShell 提示符带 `PS`。

### 验证

- `git status` 显示 `working tree clean`
- GitHub 首页能看到 `.gitignore` 和 `README.md`
- 子目录 `frontend/`、`backend/` 不在 `git status` 的未追踪列表里（空目录）

### 对应文件与提交

- 文件：根目录 `.gitignore`
- 提交：`chore: initialize fullstack calculator project skeleton`

---

## 阶段 1：搭建后端最小 API

### 目标

在 `backend/` 里跑起一个 FastAPI 服务，提供 `POST /api/calculate`：接收表达式字符串、返回计算结果，带输入校验和错误处理。

### 核心思路

- **虚拟环境隔离**：`backend/.venv/` 是这个项目专属的 Python 环境。所有依赖只装在它里面，不污染全局。判断是否真正激活的标准不是“命令没报错”，而是 **`pip -V` 的路径指向 `.venv\Lib\site-packages`**。
- **依赖清单可复现**：`pip freeze` 导出 `requirements.txt`，别人克隆后 `pip install -r requirements.txt` 就能装回一模一样的环境。
- **应用入口与数据模型分离**：`main.py` 管应用和路由，`schemas.py` 管“请求/响应长什么样”。后者是前后端的**契约**，独立出来以后前端对接时目标更明确。
- **`eval` 的安全处理**：`eval` 能把字符串当代码执行，直接对用户输入用它是严重漏洞。这里用两道防护：
  1. **字符白名单**——只允许数字、`.`、`+ - * /`、括号和空格；
  2. **受限命名空间**——`eval(expression, {"__builtins__": {}}, {})` 让求值环境里没有内置函数可调用。
- **错误用 `HTTPException` 表达**：空表达式 → 400；非法字符 → 400；除零 / 格式无效 → 422。状态码的语义区分让前端能针对不同错误给出不同提示。

### 已知局限

白名单按“字符”过滤，`2 ** 8` 这种幂运算的字符全在白名单内，能通过校验。更严格的方案是用 AST 解析、只允许特定节点类型——留作后续优化，本阶段不处理。

### 踩坑

- **虚拟环境“假激活”**。在 **CMD** 里执行 `.\.venv\Scripts\Activate.ps1` 不报错也不生效——CMD 不认识 `.ps1`，静默返回。此时 `pip install` 会装到全局环境。判断方法见上方“`pip -V` 路径”。CMD 的正确激活脚本是 `activate.bat`。
- **PowerShell 执行策略禁止运行脚本**。报“无法加载文件……禁止运行脚本”时，以当前用户放行一次：`Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`。
- **PowerShell 5.1 下 `>` 重定向会写成 UTF-16**，Git 里看是乱码。必须用 `pip freeze | Out-File -Encoding utf8 requirements.txt` 显式指定编码。
- **`ModuleNotFoundError: No module named 'app'`**：说明不在 `backend/` 目录下执行 `uvicorn`。

### 验证

打开 `http://127.0.0.1:8000/docs`，在 Swagger 页面里逐条测：

| 输入 | 期望 |
|---|---|
| `1 + 2 * 3` | 200，`result: 7.0` |
| `(10 - 4) / 2` | 200，`result: 3.0` |
| 空字符串 | 400，`detail: 表达式不能为空` |
| `1 + abc` | 400，`detail: 表达式包含不允许的字符` |
| `1/0` | 422，`detail: 除数不能为零` |

### 对应文件与提交

- 文件：`backend/app/main.py`、`backend/app/schemas.py`、`backend/requirements.txt`
- 提交：`feat(backend): add minimal FastAPI calculate endpoint`

---

## 阶段 2：前后端联调与 CORS

### 目标

在 `frontend/` 写原生 HTML/CSS/JS 页面，通过 `fetch` 调用 `/api/calculate` 并渲染结果，同时解决跨域问题。

### 核心思路

- **同源与跨域**：浏览器把“协议 + 域名 + 端口”三者相同才算同源。前端 `5500`、后端 `8000` 端口不同 → 不同源。同源策略默认禁止不同源的页面用 JS 读取对方数据，所以请求会被浏览器拦下。
- **CORS 是后端配置，不是前端配置**。后端通过 `CORSMiddleware` 在响应头里声明“允许哪些源访问”，浏览器看到就放行。所以这一步要改的是 `backend/app/main.py`，前端只需要正常发请求。
- **白名单要覆盖 `localhost` 和 `127.0.0.1` 两种写法**，因为浏览器把它们视为不同源。
- **前端必须通过本地服务器访问**。直接双击 `index.html` 是 `file://` 协议，源为 `null`，CORS 处理更麻烦。用 `python -m http.server 5500` 起一个静态服务器，前端就有了规范的 `http://localhost:5500` 源。
- **URL 抽成常量**：前端 `app.js` 里把后端地址写成 `API_BASE`，以后部署只改一处。

### 踩坑

- **`blocked by CORS policy`**：三件事依次检查——中间件是否加在 `FastAPI()` 之后、路由之前；后端是否重启过；前端是否从 `5500` 端口访问。
- **PowerShell 里 `curl` 是 `Invoke-WebRequest` 的别名**，语法和真 curl 不同。命令行测试接口要写 `curl.exe`。
- **停掉后端再点计算**：前端应显示“网络错误”，而不是白屏。这个分支必须验证——它对应 `fetch` 的 `catch`，很多人只测成功路径，上线后才发现错误处理是空的。

### 验证

打开 `http://localhost:5500`，逐条对照：

| 操作 | 期望 |
|---|---|
| 输入 `1 + 2 * 3` 点计算 | 显示“结果：7.0” |
| 输入 `1/0` | 红色“错误：除数不能为零” |
| 输入 `1 + abc` | 红色“错误：表达式包含不允许的字符” |
| 清空输入点计算 | 红色“请输入表达式” |
| **停掉后端**再点计算 | 红色“网络错误：...” |

最后一条验证完记得重启后端。

### 对应文件与提交

- 文件：`backend/app/main.py`（CORS）、`frontend/index.html`、`frontend/style.css`、`frontend/app.js`
- 提交：`feat(frontend): add vanilla JS calculator UI with CORS-enabled API call`

---

## 阶段 3：加入计算历史记录

### 目标

让后端记住最近 10 次成功计算，前端渲染成列表，支持点击回填和一键清空。

### 核心思路

- **引入“状态”**。之前后端算完就忘，是无状态的；现在要记住历史，就有了状态。第一版用**内存存储**——放在 Python 变量里。简单、够快，代价是**重启进程就清空**。这是有意选择的起点：先专注“怎么用状态”，持久化留到以后接数据库时再做。
- **`deque(maxlen=10)` 解决“只留最近 10 条”**。双端队列带长度上限，第 11 条进来自动挤掉最老的一条，不需要手写“超限就删最旧”。
- **新记录用 `appendleft` 加到最左边**，这样 `list(history)` 天然就是“最新在前”，前端不用再排序。
- **“加历史”不单独做接口**。历史是计算的**副作用**——算成功就自动记一条，用户不需要手动操作。所以只在 `calculate` 成功返回前追加，失败路径因为已经 `raise` 会提前中断，天然不会进历史。
- **清空历史用 `DELETE /api/history`**。REST 语义约定：`DELETE` 表示删除资源，这里删除的是“历史记录”这个集合。

### 踩坑

- **刷新浏览器历史还在，重启后端历史清空**——这是内存存储的预期行为，不是 bug。README 里必须写明，否则别人（包括三个月后的自己）会当故障排查。
- **每次渲染前必须清空列表**（`innerHTML = ""`），否则重复追加。
- **`deque` 要转成 `list` 再交给 Pydantic**：模型字段声明的是 `list[HistoryItem]`，直接传 deque 不保证兼容。
- **历史区高度要限制**（CSS `max-height` + `overflow-y: auto`），否则 10 条记录会把页面撑得很难看。

### 设计取舍

- **为什么只记成功的**：失败的计算对用户没有复用价值，点击回填也只会再次失败。
- **为什么历史点击后是“回填”而不是“重新计算”**：回填让用户可以基于旧表达式修改，比直接重算更灵活。

### 验证

| 步骤 | 操作 | 期望 |
|---|---|---|
| 1 | 页面刚打开 | 历史区“暂无历史记录” |
| 2 | 算 `1 + 2` | 历史出现一条，位于顶部 |
| 3 | 再算 `(3 + 4) * 2` | 新记录在最上面，旧的往下移 |
| 4 | 点历史里的一条 | 表达式回填输入框，光标在输入框 |
| 5 | 算 `1/0` | 红色错误，**历史不增加** |
| 6 | 连续算 12 次 | 历史**只保留 10 条**，最早的被挤掉 |
| 7 | 点“清空” | 回到“暂无历史记录” |
| 8 | 刷新浏览器 | 历史**还在** |
| 9 | 重启后端后刷新 | 历史**清空**（内存特性） |

第 5、8、9 条是重点：分别验证“失败不进历史”“刷新不丢”“重启即丢”。

### 对应文件与提交

- 文件：`backend/app/schemas.py`、`backend/app/main.py`、`frontend/index.html`、`frontend/style.css`、`frontend/app.js`
- 提交：`feat: add calculation history with in-memory storage and clear action`

---

# API 参考

> 这一节是接口契约，不属于实现代码，保留完整定义方便对接。

## `GET /health`

健康检查。

```json
{ "status": "ok" }
```

## `POST /api/calculate`

计算数学表达式，成功时自动记入历史。

请求体：

```json
{ "expression": "1 + 2 * 3" }
```

成功响应（200）：

```json
{ "expression": "1 + 2 * 3", "result": 7.0, "error": null }
```

错误响应：

| 状态码 | 场景 | 响应示例 |
|---|---|---|
| 400 | 表达式为空 | `{ "detail": "表达式不能为空" }` |
| 400 | 含非法字符 | `{ "detail": "表达式包含不允许的字符" }` |
| 422 | 除数为零 | `{ "detail": "除数不能为零" }` |
| 422 | 表达式格式无效 | `{ "detail": "表达式格式无效，无法计算" }` |

## `GET /api/history`

返回最近的历史记录，最新在前，最多 10 条。

```json
{
  "items": [
    { "expression": "1 + 2 * 3", "result": 7.0, "created_at": "2026-12-12T15:30:00" }
  ],
  "count": 1
}
```

## `DELETE /api/history`

清空全部历史。

```json
{ "status": "cleared" }
```

---

# 关键概念索引

按主题汇总项目涉及的名词，方便回查。

### Git / GitHub

- **`.gitignore`**：声明不追踪的文件，必须在首次 `git add` 前就绪
- **单仓库（Monorepo）**：前后端放同一仓库，用平行目录区分
- **`git init` 的位置**：必须在根目录；子目录内初始化会变成“内嵌仓库”

### Python 环境

- **虚拟环境**：项目独立的 Python 环境，装在 `.venv/`
- **激活成功的判断标准**：`pip -V` 的路径指向 `.venv\Lib\site-packages`，不是看命令有没有报错
- **`requirements.txt`**：依赖清单，`pip install -r requirements.txt` 可复现环境

### 后端

- **FastAPI**：Web 框架，管路由和业务逻辑
- **Uvicorn**：应用服务器，管监听端口和接收请求
- **Pydantic / `BaseModel`**：数据模型，自动校验
- **路由 / 端点 / HTTP 方法**：URL + 方法 → 函数的映射
- **`HTTPException`**：主动抛出 HTTP 错误
- **中间件**：请求进入业务函数前的处理层
- **`deque(maxlen=N)`**：带长度上限的列表

### 前端

- **HTML / CSS / JS**：骨架 / 外观 / 行为
- **DOM 操作**：`getElementById`、`createElement`、`appendChild`
- **`addEventListener`**：绑定事件
- **`fetch` / `async` / `await`**：发请求和处理异步结果
- **`response.ok`**：状态码是否在 200–299

### 前后端协作

- **同源**：协议 + 域名 + 端口全相同
- **跨域 / CORS**：不同源时的放行机制，**后端配置**
- **JSON**：前后端交换数据的格式
- **静态文件服务器**：`python -m http.server 5500`

---

# 路线图

- [x] 初始化 Git 仓库并推送到 GitHub
- [x] 添加 `.gitignore`
- [x] 添加项目 README
- [x] 搭建后端最小 API（`/api/calculate`、`/health`）
- [x] 配置 CORS，解决前后端跨域
- [x] 搭建前端页面并调用后端 API
- [x] 实现计算历史记录（内存存储 + 列表渲染 + 清空）
- [ ] 计算器按钮布局 + 键盘输入
- [ ] 后端自动化测试（pytest）
- [ ] 用 AST 解析替换 `eval`，收紧表达式校验
- [ ] 部署上线（后端 Render / Railway，前端 GitHub Pages / Vercel）

---

# 开发日志

- **2026-12-12**：初始化仓库，添加 `.gitignore` 与 README
- **2026-12-12**：实现 FastAPI 后端最小接口，包含表达式校验与错误处理
- **2026-12-12**：实现原生 JS 前端，配置 CORS，完成前后端联调
- **2026-12-12**：实现计算历史记录（后端内存存储 + 前端列表渲染 + 清空功能）