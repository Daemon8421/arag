# /app/agent/toolbox/search.py
# 财报本地混合检索工具。

import logging
from typing import Optional, List
from app.knowledge_base.retriever import KnowledgeBaseRetriever

# --- 初始化 ---
# 在模块加载时，创建 Retriever 的单一实例。
# 这样可以确保模型和索引只被加载一次，避免在每次工具调用时都重复加载，从而提高效率。
logging.info("Initializing KnowledgeBaseRetriever for the search tool...")
retriever_instance = KnowledgeBaseRetriever()

def format_retrieval_results(docs: List) -> str:
    """将检索到的 Document 对象列表格式化为对LLM友好的字符串。"""
    if not docs or (isinstance(docs, list) and len(docs) == 1 and "错误" in docs[0]):
        return "在本地知识库中没有检索到相关信息。"
    
    formatted_snippets = []
    for i, doc in enumerate(docs):
        # 从文档元数据中提取来源和页码
        source = doc.metadata.get('source', '未知来源')
        page = doc.metadata.get('page', '未知页码')
        
        # 将文件名部分提取出来，使其更可读
        source_filename = source.split('/')[-1].split('\\')[-1]
        
        snippet = (
            f"{i+1}. [来源: {source_filename}, 页码: {page}]\n"
            f"   内容: '{doc.page_content[:250]}...'"
        )
        formatted_snippets.append(snippet)
        
    return f"从知识库中检索到 {len(formatted_snippets)} 个相关片段:\n" + "\n".join(formatted_snippets)


def hybrid_search(query: str, year: Optional[int] = None, company: Optional[str] = None) -> str:
    """
    在本地的财报知识库中进行混合搜索，以查找和财务数据或分析相关的原文片段。
    当你需要从财报中查找特定信息（例如，某项业务的营收、利润、管理层讨论等）时，应使用此工具。

    Args:
        query (str): 核心搜索查询，描述你想要查找的信息。例如：'英伟达数据中心业务营收'。
        year (Optional[int]): (当前未实现) 限定的年份，用于缩小搜索范围。
        company (Optional[str]): (当前未实现) 限定的公司名称，用于在多公司场景下进行精确搜索。
    """
    logging.info(f"Search tool called with query: '{query}', year: {year}, company: {company}")
    
    # TODO: 在 retriever.py 中实现基于 year 和 company 的元数据过滤功能，
    # 然后在这里将这些参数传递过去。
    
    if not retriever_instance.is_ready():
        logging.error("Search tool cannot be used because the retriever is not ready.")
        return "错误: 知识库检索器未成功初始化，无法执行搜索。"

    # 调用 retriever 实例执行混合搜索
    retrieved_docs = retriever_instance.retrieve(query, top_k=5)
    
    # 将检索结果格式化为字符串
    return format_retrieval_results(retrieved_docs)
