

"""
client 参数触发 client fixture，拿到 TestClient。
client.get("/health") 发 GET 请求，走的是 main.py 里 @app.get("/health") 注册的路由。
assert 是 Python 断言：条件为假就抛 AssertionError，pytest 捕获后标记这个测试失败。
"""
def test_health_returns_ok(client):
    """健康检查接口应返回 200 和 status=ok。"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

"""
json={...} 参数让 TestClient 自动把字典序列化成 JSON 请求体，并带上 Content-Type: application/json。
这个测试不只验证“算对了”，还验证了“历史确实记了一条”。这是测试“副作用”的写法——计算接口的副作用就是往 history 里追加记录。
count == 1 能成立，前提是 reset_history 在测试开始前把 history 清空了。
"""
def test_calculate_success(client):
    """正常表达式应返回 200，结果正确，且历史增加一条。"""
    response = client.post(
        "/api/calculate",
        json={"expression": "1 + 2 * 3"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["expression"] == "1 + 2 * 3"
    assert data["result"] == 7.0

    history_response = client.get("/api/history")
    assert history_response.status_code == 200
    history_data = history_response.json()
    assert history_data["count"] == 1
    assert history_data["items"][0]["expression"] == "1 + 2 * 3"


def test_calculate_empty_expression_returns_400(client):
    """空表达式应返回 400。"""
    response = client.post("/api/calculate", json={"expression": "   "})
    assert response.status_code == 400
    assert response.json()["detail"] == "表达式不能为空"


def test_calculate_illegal_chars_returns_400(client):
    """含非法字符的表达式应返回 400。"""
    response = client.post("/api/calculate", json={"expression": "1 + abc"})
    assert response.status_code == 400
    assert response.json()["detail"] == "表达式包含不允许的字符"


def test_calculate_division_by_zero_returns_422(client):
    """除零应返回 422。"""
    response = client.post("/api/calculate", json={"expression": "1/0"})
    assert response.status_code == 422
    assert response.json()["detail"] == "除数不能为零"


def test_calculate_invalid_syntax_returns_422(client):
    """语法无效的表达式（如括号不匹配）应返回 422。"""
    response = client.post("/api/calculate", json={"expression": "1 + (2 * 3"})
    assert response.status_code == 422
    assert response.json()["detail"] == "表达式格式无效，无法计算"


def test_history_limit_keeps_only_10(client):
    """连续计算 12 次后，历史应只保留 10 条，且最早的被挤掉。"""
    for i in range(12):
        client.post("/api/calculate", json={"expression": f"{i} + 1"})

    history_response = client.get("/api/history")
    data = history_response.json()

    assert data["count"] == 10
    expressions = [item["expression"] for item in data["items"]]
    assert "0 + 1" not in expressions
    assert "1 + 1" not in expressions
    assert "11 + 1" in expressions


def test_delete_history_clears_all(client):
    """DELETE /api/history 应清空全部历史。"""
    client.post("/api/calculate", json={"expression": "1 + 1"})
    assert client.get("/api/history").json()["count"] == 1

    delete_response = client.delete("/api/history")
    assert delete_response.status_code == 200
    assert delete_response.json() == {"status": "cleared"}

    assert client.get("/api/history").json()["count"] == 0