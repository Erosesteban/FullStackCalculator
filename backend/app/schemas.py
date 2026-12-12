from pydantic import BaseModel


class CalculateRequest(BaseModel):
    """前端发给后端的请求格式。"""
    expression: str


class CalculateResponse(BaseModel):
    """后端返回给前端的响应格式。"""
    expression: str
    result: float
    error: str | None = None


class HistoryItem(BaseModel):
    """一条历史记录。"""
    expression: str
    result: float
    created_at: str


class HistoryResponse(BaseModel):
    """历史记录列表的响应格式。"""
    items: list[HistoryItem]
    count: int