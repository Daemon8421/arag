# FinReAct Agent - 企业财报智能分析助手

本项目是一个基于 ReAct 框架的财报智能分析系统，旨在利用大语言模型（LLM）的推理能力和外部工具的精确计算能力，实现对企业财报的自动化、高精度分析。

## 目录结构

```
/arag
|-- /app                    # 后端核心应用代码
|   |-- /api                # API接口与路由
|   |-- /agent              # ReAct引擎与工具集
|   |-- /knowledge_base     # 知识库构建与检索模块
|-- /data                   # 持久化数据
|   |-- /raw_pdfs           # 存放原始财报PDF
|   |-- /knowledge_base_store # 存放生成的索引文件
|-- /frontend               # 前端Streamlit应用
|-- /scripts                # 项目启动与管理脚本
|-- config.py               # 全局配置文件
|-- requirements.txt        # Python依赖
|-- README.md               # 项目说明文档
```

## 快速开始

1.  **安装依赖**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **配置环境**:
    打开 `config.py` 文件，根据你的实际情况配置LLM和Embedding模型等相关参数。

3.  **构建知识库**:
    将你的财报PDF文件放入 `/data/raw_pdfs/` 目录，然后运行：
    ```bash
    # Windows
    .\scripts\build_kb.bat
    ```

4.  **启动服务**:
    本项目包含两个独立的服务，你需要分别在两个终端中启动它们。

    *   **启动后端API服务**:
      ```bash
      # Windows
      .\scriptsun_api.bat
      ```

    *   **启动前端Web界面**:
      ```bash
      # Windows
      .\scriptsun_frontend.bat
      ```

5.  **访问应用**:
    打开浏览器，访问 `http://127.0.0.1:8501` 即可开始使用。

```
