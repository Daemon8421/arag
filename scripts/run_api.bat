REM /scripts/run_api.bat
REM 启动后端 API 服务器的脚本。

@echo off
echo Starting FastAPI server at http://127.0.0.1:8000

REM 你需要先安装 uvicorn: pip install uvicorn
REM --reload 参数可以在代码变更时自动重启服务，便于开发

uvicorn app.api.main:app --host 127.0.0.1 --port 8000 --reload

pause
