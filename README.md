# FullStack Calculator

一个用于练习全栈开发的前后端分离计算器项目。前端负责交互与展示，后端负责表达式解析、安全校验与计算。

后端基于 **FastAPI**，前端使用 **原生 HTML / CSS / JavaScript**，通过 REST API 通信。

## 功能特性

- 支持基础四则运算与括号，例如 `(10 - 4) / 2`
- 后端对表达式做字符白名单校验，拒绝非法输入
- 使用受限 `eval` 环境求值，避免执行任意代码
- 前端展示计算结果与后端返回的错误信息
- 自动生成 Swagger 交互式 API 文档

## 技术栈

| 层 | 技术 |
|---|---|
| 前端 | 原生 HTML / CSS / JavaScript（`fetch` 调用 API） |
| 后端 | Python 3.13 + FastAPI + Uvicorn |
| 数据校验 | Pydantic |
| 版本管理 | Git / GitHub |

## 项目结构

```text
FullStackCalculator/
├── backend/                 # 后端
│   ├── app/
│   │   ├── __init__.py      # 使 app 成为 Python 包
│   │   ├── main.py          # FastAPI 入口、CORS、路由
│   │   └── schemas.py       # 请求 / 响应数据模型
│   └── requirements.txt     # 后端依赖清单
├── frontend/                # 前端
│   ├── index.html           # 页面结构
│   ├── style.css            # 页面样式
│   └── app.js               # 页面逻辑：调用后端 API
├── .gitignore
└── README.md
```

## 快速开始

需要同时启动后端和前端两个服务。**建议开两个终端窗口**，分别执行。

### 1. 启动后端（端口 8000）

```powershell
cd backend

# 创建虚拟环境（仅首次需要）
python -m venv .venv

# 激活虚拟环境（Windows PowerShell）
.\.venv\Scripts\Activate.ps1

# 安装依赖
pip install -r requirements.txt

# 启动服务
uvicorn app.main:app --reload --port 8000
```

> macOS / Linux 用户激活命令为 `source .venv/bin/activate`。
> 若 PowerShell 报“禁止运行脚本”，先执行一次：
> `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

启动成功后：

- API 根地址：http://127.0.0.1:8000
- 交互式文档：http://127.0.0.1:8000/docs

### 2. 启动前端（端口 5500）

**新开一个终端**，在项目根目录执行：

```powershell
cd frontend
python -m http.server 5500
```

然后浏览器打开：

```text
http://localhost:5500
```

> 前端必须通过本地服务器访问，不能直接双击 `index.html` 打开（`file://` 协议会触发更严格的跨域限制）。

## API 说明

### `GET /health`

健康检查，用于确认后端是否正常启动。

响应示例：

```json
{ "status": "ok" }
```

### `POST /api/calculate`

计算一个数学表达式。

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

### 关于 CORS

前后端分别运行在 `5500` 和 `8000` 端口，属于跨域请求。后端已在 `backend/app/main.py` 中通过 `CORSMiddleware` 放行以下来源：

- `http://localhost:5500`
- `http://127.0.0.1:5500`

如果修改了前端端口，需要同步更新这里的白名单，否则浏览器会拦截请求。

## 路线图

- [x] 初始化 Git 仓库并推送到 GitHub
- [x] 添加 `.gitignore`
- [x] 添加项目 README
- [x] 搭建后端最小 API（`/api/calculate`、`/health`）
- [x] 配置 CORS，解决前后端跨域
- [x] 搭建前端页面并调用后端 API
- [ ] 实现计算历史记录
- [ ] 支持键盘输入与计算器按钮布局
- [ ] 添加自动化测试
- [ ] 部署上线（后端 + 前端）

## 开发日志

- 2026-12-12：初始化仓库，添加 `.gitignore` 与 README
- 2026-12-12：实现 FastAPI 后端最小接口，包含表达式校验与错误处理
- 2026-12-12：实现原生 JS 前端，配置 CORS，完成前后端联调