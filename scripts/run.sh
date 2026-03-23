# 1. 构建知识库
python app/knowledge_base/builder.py

# 2. 启动后端 API 服务
uvicorn app.api.main:app --host 127.0.0.1 --port 8000

# 3. 启动前端 Web 界面
streamlit run frontend/app.py --server.port 8501