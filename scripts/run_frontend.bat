REM /scripts/run_frontend.bat
REM 启动前端 Streamlit Web 界面的脚本。

@echo off
echo Starting Streamlit frontend at http://127.0.0.1:8501

REM 你需要先安装 streamlit: pip install streamlit

streamlit run frontend/app.py --server.port 8501

pause
