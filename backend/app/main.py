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

app = FastAPI(title="FullStack Calculator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

HISTORY_LIMIT = 10
history: deque[HistoryItem] = deque(maxlen=HISTORY_LIMIT)


@app.get("/health")
async def health_check():
    """健康检查：确认服务是否正常启动。"""
    return {"status": "ok"}


@app.post("/api/calculate", response_model=CalculateResponse)
async def calculate(payload: CalculateRequest):
    """接收数学表达式，计算成功后自动记入历史。"""
    expression = payload.expression.strip()
    if not expression:
        raise HTTPException(status_code=400, detail="表达式不能为空")

    allowed_chars = set("0123456789.+-*/() ")
    if not set(expression).issubset(allowed_chars):
        raise HTTPException(status_code=400, detail="表达式包含不允许的字符")

    try:
        result = eval(expression, {"__builtins__": {}}, {})
    except ZeroDivisionError:
        raise HTTPException(status_code=422, detail="除数不能为零")
    except Exception:
        raise HTTPException(status_code=422, detail="表达式格式无效，无法计算")

    history.appendleft(
        HistoryItem(
            expression=expression,
            result=result,
            created_at=datetime.now().isoformat(timespec="seconds"),
        )
    )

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