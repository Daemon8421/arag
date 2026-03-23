# /app/api/routers.py
# API 路由定义文件。

from fastapi import APIRouter
from pydantic import BaseModel
from app.agent.engine import ReActEngine

# 主要职责:
# 1. 定义所有HTTP接口的端点（Endpoints），例如 "/chat"。
# 2. 定义请求和响应的数据模型（Pydantic models）。
# 3. 处理进入的API请求，调用核心逻辑（ReAct 引擎）。
# 4. 构造并返回HTTP响应。

# --- 数据模型 ---

class ChatRequest(BaseModel):
    """/chat 请求体的数据模型"""
    query: str

class ChatResponse(BaseModel):
    """/chat 响应体的数据模型"""
    answer: str


# --- 路由设置 ---

router = APIRouter()

# 在模块加载时，实例化一次 ReActEngine
# 这可以避免每次请求都重新加载模型，提高性能
# 注意：这可能会使得 uvicorn --reload 在修改引擎代码后行为异常，
# 在生产环境中是标准实践。
engine = ReActEngine()

@router.post("/chat", response_model=ChatResponse, tags=["Agent"])
async def chat_endpoint(request: ChatRequest):
    """
    接收用户查询，并由 ReAct Agent 处理后返回最终答案。
    """
    final_answer = engine.run(request.query)
    return ChatResponse(answer=final_answer)
