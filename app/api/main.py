# /app/api/main.py
# 后端 API 服务的主入口文件。

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import routers
import config

# 主要职责:
# 1. 创建并配置 FastAPI 应用实例。
# 2. 挂载（include）来自 routers.py 的路由。
# 3. 配置应用的中间件，例如处理跨域请求（CORS）。
# 4. 定义应用的启动和关闭事件（如果需要）。
# 5. 作为 uvicorn 的启动目标，正式运行 API 服务器。


# 创建 FastAPI 应用
app = FastAPI(
    title="FinReAct Agent API",
    description="企业财报智能分析助手的后端API",
    version="1.0.0",
)

# 配置 CORS 中间件
# 这是为了允许来自前端（例如 http://localhost:8501）的跨域请求
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        f"http://{config.FRONTEND_HOST}:{config.FRONTEND_PORT}",
        "http://localhost", # For general local testing
    ],
    allow_credentials=True,
    allow_methods=["*"],  # 允许所有 HTTP 方法
    allow_headers=["*"],  # 允许所有 HTTP 头
)

# 包含 /chat 等 API 路由
app.include_router(routers.router, prefix="/api")

# 定义一个根路径，用于健康检查
@app.get("/", tags=["Health Check"])
async def read_root():
    """
    根路径，用于简单的服务健康检查。
    """
    return {"status": "ok", "message": "Welcome to FinReAct Agent API"}
