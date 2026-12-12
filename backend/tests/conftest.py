import pytest
from fastapi.testclient import TestClient
from app.main import app, history


@pytest.fixture(autouse=True)
def reset_history():
    """每个测试开始前清空历史，结束后再清一次，保证测试之间互不影响。"""
    history.clear()
    yield
    history.clear()


@pytest.fixture
def client():
    """提供一个 TestClient 实例，供测试函数使用。"""
    return TestClient(app)