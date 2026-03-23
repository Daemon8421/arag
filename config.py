# 整个项目的配置文件
# 集中管理所有可配置的参数，方便修改和部署

# =========== 数据路径配置 ===========
# 原始PDF财报存放路径
RAW_PDFS_PATH = "./data/raw_pdfs/"

# 生成的知识库索引存储路径
KB_STORE_PATH = "./data/knowledge_base_store/"

# =========== 网络与端口配置 ===========
# 后端API服务配置
API_HOST = "127.0.0.1"
API_PORT = 8000

# 前端Web界面配置
FRONTEND_HOST = "127.0.0.1"
FRONTEND_PORT = 8501

# =========== 大语言模型（LLM）配置 ===========
# 此处配置你将使用的LLM的API Key、API Base等
# 示例：LLM_API_KEY = "sk-xxxxxxxx"
# 示例：LLM_API_BASE = "https://api.openai.com/v1"
LLM_API_KEY = "sk-81397d753e56413491e948f083bfb89d"
LLM_API_BASE = "https://api.deepseek.com"
LLM_PROVIDER = "DeepSeek"  # 例如 "OpenAI", "Azure", "Gemini"
LLM_MODEL_NAME = "deepseek-chat"  # 例如 "gpt-4-turbo", "gemini-1.5-pro"

# =========== 检索与索引配置 ===========
# 向量模型配置
EMBEDDING_MODEL_NAME = "/mnt/d/project/pythonproject/arag/weights/bge-large-zh-v1.5"  # 例如 "bge-large-zh-v1.5"

# 文本分块（Chunking）配置
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150
