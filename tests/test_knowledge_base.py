import os
import shutil
import pytest
from pathlib import Path

from app.knowledge_base.builder import KnowledgeBaseBuilder
from app.knowledge_base.retriever import KnowledgeBaseRetriever

# --- 测试设置 ---
# 将测试中使用的路径指向一个临时的、隔离的目录

# 项目根目录
TEST_BASE_DIR = Path(__file__).resolve().parent.parent
# 原始数据目录
ORIGINAL_PDFS_DIR = TEST_BASE_DIR / "data" / "raw_pdfs"

# 临时的测试数据目录
TEST_DATA_DIR = TEST_BASE_DIR / "tests" / "test_data"
TEST_PDFS_DIR = TEST_DATA_DIR / "raw_pdfs"
TEST_KB_STORE_DIR = TEST_DATA_DIR / "knowledge_base_store"

# 定义测试用的PDF文件
TEST_PDF_FILES = ["比亚迪2025Q3.pdf", "小米2025中期.pdf"]


@pytest.fixture(scope="module")
def test_environment():
    """
    一个 pytest fixture，用于在测试开始前搭建隔离的测试环境，
    并在测试结束后进行清理。
    
    它会做以下事情:
    1. 创建临时的 PDF 目录和知识库存储目录。
    2. 从主数据文件夹复制一个真实的PDF文件到临时目录，用于测试。
    3. yield 控制权给测试函数。
    4. 测试结束后，删除所有临时目录和文件。
    """
    # --- Set up ---
    # 清理旧的测试目录（如果存在）
    if TEST_DATA_DIR.exists():
        shutil.rmtree(TEST_DATA_DIR)

    # 创建临时目录
    TEST_PDFS_DIR.mkdir(parents=True, exist_ok=True)
    TEST_KB_STORE_DIR.mkdir(parents=True, exist_ok=True)

    # 复制测试用的PDF文件
    for pdf_name in TEST_PDF_FILES:
        source_path = ORIGINAL_PDFS_DIR / pdf_name
        if source_path.exists():
            shutil.copy(source_path, TEST_PDFS_DIR / pdf_name)
        else:
            pytest.skip(f"测试PDF文件 {pdf_name} 不存在，跳过知识库测试。")

    # --- Yield ---
    # 将临时目录的路径提供给测试函数
    yield {"pdfs_dir": TEST_PDFS_DIR, "store_dir": TEST_KB_STORE_DIR}

    # --- Tear down ---
    # 清理临时目录
    # shutil.rmtree(TEST_DATA_DIR)


def test_knowledge_base_build(test_environment):
    """
    测试 KnowledgeBaseBuilder 是否能成功构建所有索引文件。
    """
    # --- Arrange ---
    builder = KnowledgeBaseBuilder(pdfs_dir=test_environment["pdfs_dir"])
    # 修改 builder 实例的存储路径，使其指向测试目录
    builder_module = "app.knowledge_base.builder"
    monkeypatch.setattr(f"{builder_module}.KB_STORE_DIR",
                        test_environment["store_dir"])
    monkeypatch.setattr(f"{builder_module}.FAISS_INDEX_PATH",
                        test_environment["store_dir"] / "faiss_index.bin")
    monkeypatch.setattr(f"{builder_module}.DOCUMENTS_PATH",
                        test_environment["store_dir"] / "documents.pkl")
    monkeypatch.setattr(f"{builder_module}.BM25_INDEX_PATH",
                        test_environment["store_dir"] / "bm25_index.pkl")

    # builder.KB_STORE_DIR = test_environment["store_dir"]
    # builder.FAISS_INDEX_PATH = test_environment["store_dir"] / "faiss_index.bin"
    # builder.DOCUMENTS_PATH = test_environment["store_dir"] / "documents.pkl"
    # builder.BM25_INDEX_PATH = test_environment["store_dir"] / "bm25_index.pkl"

    # --- Act ---
    builder.build()

    # --- Assert ---
    # 检查所有预期的文件是否都已创建
    assert (test_environment["store_dir"] / "faiss_index.bin").exists()
    assert (test_environment["store_dir"] / "documents.pkl").exists()
    assert (test_environment["store_dir"] / "bm25_index.pkl").exists()


def test_knowledge_base_retrieval(test_environment):
    """
    测试 KnowledgeBaseRetriever 是否能成功加载索引并检索到相关内容。
    这是一个集成测试，它依赖于 build 步骤的成功。
    """
    # --- Arrange ---
    # 1. 首先，像上一个测试一样，先构建知识库
    builder = KnowledgeBaseBuilder(pdfs_dir=test_environment["pdfs_dir"])
    builder_module = "app.knowledge_base.builder"
    monkeypatch.setattr(f"{builder_module}.KB_STORE_DIR",
                        test_environment["store_dir"])
    monkeypatch.setattr(f"{builder_module}.FAISS_INDEX_PATH",
                        test_environment["store_dir"] / "faiss_index.bin")
    monkeypatch.setattr(f"{builder_module}.DOCUMENTS_PATH",
                        test_environment["store_dir"] / "documents.pkl")
    monkeypatch.setattr(f"{builder_module}.BM25_INDEX_PATH",
                        test_environment["store_dir"] / "bm25_index.pkl")

    # builder.KB_STORE_DIR = test_environment["store_dir"]
    # builder.FAISS_INDEX_PATH = test_environment["store_dir"] / "faiss_index.bin"
    # builder.DOCUMENTS_PATH = test_environment["store_dir"] / "documents.pkl"
    # builder.BM25_INDEX_PATH = test_environment["store_dir"] / "bm25_index.pkl"
    builder.build()

    # 2. 接着，创建一个 Retriever 实例来加载构建好的知识库
    # 我们需要临时修改 retriever 模块中的路径常量，使其指向测试目录
    retriever_module = "app.knowledge_base.retriever"
    monkeypatch.setattr(f"{retriever_module}.FAISS_INDEX_PATH",
                        test_environment["store_dir"] / "faiss_index.bin")
    monkeypatch.setattr(f"{retriever_module}.DOCUMENTS_PATH",
                        test_environment["store_dir"] / "documents.pkl")
    monkeypatch.setattr(f"{retriever_module}.BM25_INDEX_PATH",
                        test_environment["store_dir"] / "bm25_index.pkl")

    retriever = KnowledgeBaseRetriever()

    # --- Act ---
    # 3. 使用一个肯定存在于测试PDF中的关键词进行检索
    query = "小米"
    results = retriever.retrieve(query, top_k=3)

    # --- Assert ---
    # 4. 断言检索结果
    assert retriever.is_ready(), "Retriever 未能成功加载知识库。"
    assert isinstance(results, list)
    assert len(results) > 0

    # 检查返回的结果中是否真的包含了查询的关键词
    content_match = any(query in doc.page_content for doc in results)
    assert content_match, f"检索结果中没有找到关键词 '{query}'"

    # 测试另一个关键词
    query_byd = "比亚迪"
    results_byd = retriever.retrieve(query_byd, top_k=3)
    assert len(results_byd) > 0
    content_match_byd = any(query_byd in doc.page_content
                            for doc in results_byd)
    assert content_match_byd, f"检索结果中没有找到关键词 '{query_byd}'"


# 注意:
# 运行此测试需要安装 pytest: `pip install pytest`
# 在项目根目录运行: `pytest`
# `monkeypatch` 是 pytest 内置的一个 fixture，这里我们需要导入它
from _pytest.monkeypatch import MonkeyPatch

monkeypatch = MonkeyPatch()
