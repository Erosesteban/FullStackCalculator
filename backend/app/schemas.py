
#本文件要处理的问题是前后端的交互问题，前端发送的json，和后端返回的内容，需要进行规定。依靠这个文件进行约定


#BaseModel是一个类，继承它可以实现“读取注解、运行时校验、自动序列化”
#自动序列化：把 Python 对象转成可以传输的格式（dict 或 JSON 字符串）
#有一个 CalculateResponse(expression="1+2", result=3.0) 对象，BaseModel 提供 .model_dump()，
#能直接变成 {"expression": "1+2", "result": 3.0}，result 自动保持浮点数、字段名自动对齐。
#FastAPI 返回响应时就是调的这个，所以写 return CalculateResponse(...)，浏览器收到的是规范的 JSON。
from pydantic import BaseModel

#定义一个类，继承 BaseModel
class CalculateRequest(BaseModel):
    """前端发给后端的请求格式。"""
    #expression: str 这一行是类型注解（type annotation）。它声明：这个模型有一个字段叫 expression，类型是字符串
    #类型注解在普通python里是根本不检查的，哪怕x:str = 123也不会报错，通过类的__annotations__ 属性可以验证
    #而pydantic给类型注解进行校验，会在运行时真的检查这些注解，运行时校验即在对象创建那一刻，检查传入的数据。
    expression: str


class CalculateResponse(BaseModel):
    """后端返回给前端的响应格式。"""
    expression: str
    result: float
    #error: str | None = None：str | None 表示“字符串或 None”，= None 是默认值。意思是这个字段可以不存在，不存在时默认为 None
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