# FullStack Calculator

这是一个前后端分离的全栈计算器，是用来练手的全栈项目。前端提供计算器键盘与键盘输入，后端负责表达式校验、求值与计算历史管理。

## 功能

- 支持基础四则运算、括号与小数点
- 后端对表达式做字符白名单校验，并使用受限 `eval` 环境求值
- 自动记录最近 10 条成功计算，最新的在最前
- 前端展示历史列表，点击可回填表达式，支持一键清空
- 计算器键盘布局，同时支持物理键盘：`Enter` 计算、`Backspace` 退格、`Esc` 清空
- 后端测试覆盖计算、错误分支与历史记录

## 技术栈

| 层 | 技术 |
|---|---|
| 前端 | 原生 HTML / CSS / JavaScript |
| 后端 | Python · FastAPI · Uvicorn |
| 数据校验 | Pydantic |
| 测试 | pytest · httpx |

## 项目结构

```text
FullStackCalculator/
├── backend/
│   ├── app/
│   │   ├── __init__.py       #用来标识包，无内容
│   │   ├── main.py           # FastAPI 入口、CORS、路由、历史存储
│   │   └── schemas.py        # 请求 / 响应 / 历史数据模型
│   ├── tests/
│   │   ├── conftest.py       # fixture：TestClient 与测试隔离，在测试前后进行
│   │   └── test_calculator.py # 测试的内容
│   ├── pytest.ini            #指定测试的目录在哪   
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── .gitignore
└── README.md
```

## 快速开始

需要两个终端，分别启动后端和前端。

### 后端（端口 8000）

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

API 文档：http://127.0.0.1:8000/docs

### 前端（端口 5500）

```powershell
cd frontend
python -m http.server 5500
```

浏览器打开：http://localhost:5500

> 前端需通过本地服务器访问，不能直接双击 `index.html`。

## API

### `GET /health`

健康检查。

```json
{ "status": "ok" }
```

### `POST /api/calculate`

计算表达式，成功后自动记入历史。

请求体：

```json
{ "expression": "1 + 2 * 3" }
```

成功响应（200）：

```json
{ "expression": "1 + 2 * 3", "result": 7.0, "error": null }
```

错误响应：

| 状态码 | 场景 | `detail` |
|---|---|---|
| 400 | 表达式为空 | 表达式不能为空 |
| 400 | 含非法字符 | 表达式包含不允许的字符 |
| 422 | 除数为零 | 除数不能为零 |
| 422 | 表达式格式无效 | 表达式格式无效，无法计算 |

### `GET /api/history`

返回最近 10 条历史，最新的在最前。

```json
{
  "items": [
    { "expression": "1 + 2 * 3", "result": 7.0, "created_at": "2026-12-12T15:30:00" }
  ],
  "count": 1
}
```

### `DELETE /api/history`

清空全部历史。

```json
{ "status": "cleared" }
```

## 运行测试

```powershell
cd backend
pytest
```

## 说明

- **跨域**：前后端分别运行在 `5500` 和 `8000` 端口，后端已通过 `CORSMiddleware` 放行 `http://localhost:5500` 与 `http://127.0.0.1:5500`。修改前端端口时需同步更新白名单。
- **历史存储**：历史记录保存在后端进程内存中，重启后端服务后会被清空。