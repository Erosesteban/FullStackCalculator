#准备工作：每个测试运行前后自动执行的事

import pytest
from fastapi.testclient import TestClient
from app.main import app, history

"""
main.py 里有一行：history: deque[HistoryItem] = deque(maxlen=HISTORY_LIMIT)
这是模块级变量——整个进程只有一个 history，所有请求共享它。
问题来了：如果测试 A 算了一次，history 里有一条记录；测试 B 期望“初始历史为空”，就会失败。测试之间互相污染，这叫“测试不隔离”。

@pytest.fixture：声明这是一个 fixture（测试的“准备装置”）。
autouse=True：每个测试自动使用它，不用在测试函数参数里写名字。
yield 之前：setup，测试开始前执行。
yield 之后：teardown，测试结束后执行（即使测试失败也会执行）。
只在开始前清，能保证“测试开始时干净”；只在结束后清，能保证“测试不污染下一个”。
两边都清是最稳的。但更重要的原因是：yield 之后的清理在测试失败时也会执行，保证不会因为一个测试崩了就让后面的全乱。
"""
@pytest.fixture(autouse=True)
def reset_history():
    """每个测试开始前清空历史，结束后再清一次，保证测试之间互不影响。"""
    history.clear()
    yield
    history.clear()

"""
没有 autouse，需要测试函数在参数里写 client 才会注入。
TestClient(app) 把 FastAPI 应用包起来，提供 .get()、.post()、.delete() 方法，在进程内发请求，不需要启动 uvicorn。
返回的 response 对象有 .status_code 和 .json()，和真实 HTTP 响应一样。
"""
@pytest.fixture
def client():
    """提供一个 TestClient 实例，供测试函数使用。"""
    return TestClient(app)