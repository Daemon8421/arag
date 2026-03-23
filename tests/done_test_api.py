# /tests/test_api.py
# 针对 app/api 模块的单元测试。

import pytest
from fastapi.testclient import TestClient

# 导入 FastAPI 应用实例
from app.api.main import app

# 导入需要被“模拟”的类
from app.agent.engine import ReActEngine

# 使用 pytest 的 monkeypatch fixture 来替换 ReActEngine 的行为
@pytest.fixture
def mocked_engine(monkeypatch):
    """
    这个 fixture 会在测试期间替换 ReActEngine.run 方法。
    """
    def mock_run(self, query: str) -> str:
        # 无论输入什么查询，都返回一个固定的、可预测的答案
        return f"This is a mocked answer for the query: '{query}'"

    # 使用 monkeypatch 来应用这个替换
    monkeypatch.setattr(ReActEngine, "run", mock_run)

# 创建一个用于测试的客户端
# 这个客户端可以直接与我们的 FastAPI 应用进行交互，而无需启动一个真实的服务器
client = TestClient(app)

def test_chat_endpoint_success(mocked_engine):
    """
    测试 /api/chat 端点在成功情况下的行为。
    `mocked_engine` fixture 会在此测试函数运行时自动生效。
    """
    # 1. 定义请求体
    test_query = "Hello, this is a test."
    request_payload = {"query": test_query}

    # 2. 发送 POST 请求到 /api/chat
    response = client.post("/api/chat", json=request_payload)

    # 3. 验证响应
    # 验证 HTTP 状态码是否为 200 (OK)
    assert response.status_code == 200

    # 验证响应体的内容是否符合预期
    expected_answer = f"This is a mocked answer for the query: '{test_query}'"
    assert response.json() == {"answer": expected_answer}

def test_chat_endpoint_invalid_payload():
    """
    测试当发送一个无效的请求体（例如，没有 'query' 字段）时，
    API 是否能按预期返回 422 Unprocessable Entity 错误。
    """
    # 发送一个不包含 "query" 字段的请求
    response = client.post("/api/chat", json={"not_a_query": "test"})

    # FastAPI 会自动处理数据验证，并对无效的 payload 返回 422
    assert response.status_code == 422
