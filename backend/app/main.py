"""
本文件主要完成以下四项功能：

1、创建应用：告诉 FastAPI“我要启动一个后端服务”
2、配置跨域：让 5500 端口的前端能访问 8000 端口的后端
3、定义路由：把“某个 URL + 方法”绑定到“某个函数”
4、管理历史状态：用一个全局变量记住最近 10 次计算
"""


#----------------导入部分-----------------------
"""
deque：标准库，带长度上限的双端队列

datetime：标准库，取当前时间

FastAPI、HTTPException、CORSMiddleware：第三方库 fastapi 里的三个东西

CalculateRequest 等四个：上一文件schemas定义的数据模型
"""
from collections import deque
from datetime import datetime

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.schemas import (
    CalculateRequest,
    CalculateResponse,
    HistoryItem,
    HistoryResponse,
)

#----------------------应用实例与中间件部分----------------------
"""
FastAPI(...) 是一个类，app 是它的实例。这个实例内部维护着路由表（一张“URL + 方法 → 函数”的映射表）、中间件列表、配置信息。

title 参数只是给 Swagger 文档显示用，不影响功能。

app 是一个模块级变量。整个 main.py 被导入时，这一行执行一次，创建一个 app 对象；之后所有路由、中间件都注册到这个对象上；uvicorn 启动时找到的就是这个对象。
"""
app = FastAPI(title="FullStack Calculator API")


"""
中间件（Middleware）是一个包裹整个应用的函数链。请求进来时，先经过中间件；中间件处理完再交给路由函数；路由函数返回后，响应再经过中间件（逆序）出去。
即：  请求 → [中间件1] → [中间件2] → 路由函数 → [中间件2] → [中间件1] → 响应

add_middleware 就是往这条链上挂一个中间件。

CORSMiddleware不改变业务逻辑，只做一件很具体的事：检查请求的 Origin 头，如果在白名单里，就在响应里加 Access-Control-Allow-Origin 头。

浏览器收到响应后，看到这个头里有自己的源，才允许 JS 读取响应内容。没有这个头，浏览器直接拦截，前端看到的就是 blocked by CORS policy。

三个参数的含义
allow_origins：白名单，哪些源可以访问。这里放了 localhost:5500 和 127.0.0.1:5500 两个写法，因为浏览器把它们视为不同源。

allow_methods=["*"]：允许所有 HTTP 方法（GET、POST、DELETE 等）。* 是通配符。

allow_headers=["*"]：允许请求带任何请求头。前端发 JSON 时会带 Content-Type: application/json，这个必须放行。
"""

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)


#---------------历史状态部分------------------

#deque 是双端队列，支持从两端高效地插入和删除。maxlen=10 表示最多存 10 个元素——第 11 个元素进来时，最老的那个自动被挤出去。
HISTORY_LIMIT = 10
history: deque[HistoryItem] = deque(maxlen=HISTORY_LIMIT)
"""
Python 的模块有一个特性：同一个模块在一个进程里只会被完整执行一次。

具体过程：
1、uvicorn 启动，第一次 import app.main，Python 执行 main.py 的每一行：导入、创建 app、注册中间件、创建 history 这个空 deque、注册路由。
2、之后 uvicorn 每个请求进来，FastAPI 调用路由函数。路由函数里的代码可以访问 history——因为它是在模块作用域里定义的，函数内部能“看到”外层的模块变量。
3、所有请求访问的是同一个 history 对象。第一个请求 appendleft 一条，第二个请求读到的就是有数据的状态。
4、uvicorn 进程重启，Python 重新导入模块，重新执行一遍，history 被重新创建成一个空 deque——所以重启后历史清空。

一句话总结：模块级变量 = 进程级单例。只要进程不重启，这个对象只有一个。
"""


#--------------------------装饰器部分-------------------------
"""
@app.get("/health") 是装饰器语法，等价于：

def health_check():
    return {"status": "ok"}

health_check = app.get("/health")(health_check)


1、app.get("/health") 本身返回一个函数（叫它 decorator），decorator(health_check) 执行后，把 health_check 注册到 app 内部的路由表，然后返回原函数。

async 就是“这函数里会有等待操作，等待时先让 CPU 去干别的，别干等”。
await 就是“我在这里要等一个操作完成，等的时候先让 CPU 去干别的”。
"""
@app.get("/health")
async def health_check():
    """健康检查：确认服务是否正常启动。"""
    return {"status": "ok"}


@app.post("/api/calculate", response_model=CalculateResponse)
async def calculate(payload: CalculateRequest):
    """接收数学表达式，计算成功后自动记入历史。"""
    """
    .strip() 去掉首尾空格。" " 经过这步变成 ""。
    if not expression：空字符串在 Python 里是“假值”，not "" 为 True，所以会进入这个分支。这里没判断 None，因为模型校验已经保证了 expression 一定是字符串。
    raise HTTPException(...)：主动抛出一个 HTTP 错误。FastAPI 捕获后，转成 {"detail": "表达式不能为空"} 加状态码 400 的响应。函数在这里中断，后面的代码不会执行。
    """
    expression = payload.expression.strip()
    if not expression:
        raise HTTPException(status_code=400, detail="表达式不能为空")
    """
    set("...") 把字符串转成字符集合，每个字符是集合里的一个元素。
    set(expression) 把用户输入也转成字符集合。
    .issubset(...) 判断“用户输入的每个字符是否都在白名单里”。
    只要有一个字符不在白名单（比如字母 abc），就返回 400。
    """
    allowed_chars = set("0123456789.+-*/() ")
    if not set(expression).issubset(allowed_chars):
        raise HTTPException(status_code=400, detail="表达式包含不允许的字符")

    """eval(字符串, globals, locals) 三个参数,该函数用来解析字符串为表达式并返回值：
    第一个：要执行的表达式字符串，比如 "1+2*3"
    第二个：求值时使用的全局命名空间。{"__builtins__": {}} 表示求值环境里没有任何内置函数——open、__import__、exec 全都不可用。
    第三个：局部命名空间，空字典。
    因为 eval 如果能调用内置函数，有人可以提交 __import__("os").system("rm -rf /") 删除文件。
    ZeroDivisionError 是 Python 内置异常，1/0 会触发，专门捕获并返回 422。
    except Exception 兜底，捕获 SyntaxError（括号不匹配等）等其他所有异常，返回 422。
    """
    try:
        result = eval(expression, {"__builtins__": {}}, {})
    except ZeroDivisionError:
        raise HTTPException(status_code=422, detail="除数不能为零")
    except Exception:
        raise HTTPException(status_code=422, detail="表达式格式无效，无法计算")
    #datetime.now().isoformat(timespec="seconds")：当前时间的 ISO 格式字符串，形如 "2026-12-12T15:30:00"。
    history.appendleft(
        HistoryItem(
            expression=expression,
            result=result,
            created_at=datetime.now().isoformat(timespec="seconds"),
        )
    )
    #构造响应模型实例，FastAPI 按 response_model=CalculateResponse 序列化成 JSON 返回
    return CalculateResponse(expression=expression, result=result)


@app.get("/api/history", response_model=HistoryResponse)
async def get_history():
    """返回最近的计算历史，最新的在最前面。"""
    items = list(history)
    return HistoryResponse(items=items, count=len(items))


@app.delete("/api/history")
async def clear_history():
    """清空全部历史记录。"""
    history.clear()
    return {"status": "cleared"}