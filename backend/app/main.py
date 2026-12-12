from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.schemas import CalculateRequest, CalculateResponse

app = FastAPI(title="FullStack Calculator API")

# 允许前端页面跨域访问后端
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    """健康检查：确认服务是否正常启动。"""
    return {"status": "ok"}


@app.post("/api/calculate", response_model=CalculateResponse)
async def calculate(payload: CalculateRequest):
    """接收一个数学表达式字符串，返回计算结果。"""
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

    return CalculateResponse(expression=expression, result=result)