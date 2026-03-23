REM /scripts/build_kb.bat
REM 一键构建或更新本地知识库的脚本。

@echo off
echo Running knowledge base builder...

REM 设置PYTHONPATH，确保Python可以找到app模块
set PYTHONPATH=..

REM 调用 builder.py 脚本来执行索引构建流程
python ../app/knowledge_base/builder.py

echo Knowledge base build process finished.
pause
