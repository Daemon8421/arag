import pickle
import faiss
import numpy as np
import logging
from sentence_transformers import SentenceTransformer

from .builder import (
    KB_STORE_DIR,
    FAISS_INDEX_PATH,
    DOCUMENTS_PATH,
    BM25_INDEX_PATH,
    DEFAULT_EMBEDDING_MODEL
)

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


class KnowledgeBaseRetriever:
    """
    负责从本地知识库中检索相关文档。

    该类加载由 KnowledgeBaseBuilder 创建的持久化索引，并提供一个
    执行混合检索（BM25 关键字检索 + FAISS 向量检索）的方法。
    """

    def __init__(self, model_name=DEFAULT_EMBEDDING_MODEL):
        """
        初始化Retriever，加载所有必需的索引和模型。

        Args:
            model_name (str): 用于生成查询向量的SentenceTransformer模型名称。
                              必须与构建知识库时使用的模型一致。
        """
        self.embedding_model = None
        self.faiss_index = None
        self.documents = []
        self.bm25_index = None
        
        # 检查所有必需的文件是否存在
        if not all([FAISS_INDEX_PATH.exists(), DOCUMENTS_PATH.exists(), BM25_INDEX_PATH.exists()]):
            error_msg = "知识库索引文件不完整，请先运行 builder.py 构建知识库。"
            logging.error(error_msg)
            # 在这种情况下，可以让调用者决定如何处理，而不是直接抛出异常
            # raise FileNotFoundError(error_msg)
            return

        logging.info("开始加载知识库...")
        try:
            # 1. 加载 FAISS 索引
            self.faiss_index = faiss.read_index(str(FAISS_INDEX_PATH))
            logging.info(f"FAISS 索引加载成功，包含 {self.faiss_index.ntotal} 个向量。")

            # 2. 加载文档块
            with open(DOCUMENTS_PATH, "rb") as f:
                self.documents = pickle.load(f)
            logging.info(f"文档块加载成功，共 {len(self.documents)} 个。")

            # 3. 加载 BM25 索引
            with open(BM25_INDEX_PATH, "rb") as f:
                self.bm25_index = pickle.load(f)
            logging.info("BM25 索引加载成功。")
            
            # 4. 初始化 Embedding 模型
            logging.info(f"加载 Embedding 模型: {model_name}...")
            self.embedding_model = SentenceTransformer(model_name)
            logging.info("Embedding 模型加载成功。")
            
            logging.info("知识库加载完成！")

        except Exception as e:
            logging.error(f"加载知识库时发生严重错误: {e}")
            # 将组件重置为None，以便is_ready可以正确判断
            self.embedding_model = self.faiss_index = self.bm25_index = None
            self.documents = []


    def is_ready(self) -> bool:
        """
        检查Retriever是否已成功加载所有组件并准备好进行检索。

        Returns:
            bool: 如果所有组件都已加载，则为 True，否则为 False。
        """
        return all([self.embedding_model, self.faiss_index, self.bm25_index, self.documents])

    def retrieve(self, query: str, top_k: int = 5) -> list:
        """
        对给定的查询执行混合检索。

        Args:
            query (str): 用户的查询字符串。
            top_k (int): 希望从每种检索方法中返回的最相关结果的数量。

        Returns:
            list: 一个包含最相关文档块内容的列表。
        """
        if not self.is_ready():
            logging.warning("Retriever 未准备就绪，无法执行检索。")
            return ["错误：知识库未成功加载，请检查日志或重新构建知识库。"]

        # 1. BM25 关键字检索
        logging.info("执行 BM25 检索...")
        tokenized_query = query.split(" ")
        bm25_scores = self.bm25_index.get_scores(tokenized_query)
        # 获取得分最高的 top_k 个文档的索引
        bm25_top_k_indices = np.argsort(bm25_scores)[::-1][:top_k]
        logging.info(f"BM25 检索到 top-{top_k} 结果索引: {bm25_top_k_indices}")

        # 2. FAISS 向量检索
        logging.info("执行 FAISS 向量检索...")
        # 将查询字符串编码为向量
        query_embedding = self.embedding_model.encode([query], convert_to_numpy=True)
        # 在 FAISS 索引中搜索
        _, faiss_top_k_indices = self.faiss_index.search(query_embedding.astype('float32'), top_k)
        faiss_top_k_indices = faiss_top_k_indices[0] # search 方法返回的是一个二维数组
        logging.info(f"FAISS 检索到 top-{top_k} 结果索引: {faiss_top_k_indices}")

        # 3. 结果融合
        # 使用集合来自动去重
        combined_indices = set(bm25_top_k_indices) | set(faiss_top_k_indices)
        
        logging.info(f"融合后的唯一结果索引: {list(combined_indices)}")

        # 提取并返回去重后的文档内容
        # 这里我们返回整个 Document 对象，以便上层可以访问元数据
        results = [self.documents[i] for i in combined_indices]
        
        # 可选：可以根据某种规则对融合结果进行重新排序，但目前只做简单合并
        
        return results


def main():
    """主函数，用于演示和测试Retriever的功能"""
    retriever = KnowledgeBaseRetriever()
    
    if retriever.is_ready():
        # --- 测试用例 ---
        query1 = "小米的营收是多少"
        query2 = "比亚迪的利润"
        
        logging.info("-" * 20)
        logging.info(f"开始测试查询 1: '{query1}'")
        results1 = retriever.retrieve(query1)
        logging.info(f"查询 1 检索到 {len(results1)} 个结果。")
        for i, doc in enumerate(results1):
            # LangChain Document 对象有 page_content 和 metadata 属性
            logging.info(f"  结果 {i+1} (来自: {doc.metadata.get('source', 'N/A')}, page: {doc.metadata.get('page', 'N/A')}):")
            logging.info(f"    '{doc.page_content[:150]}...'")

        logging.info("-" * 20)
        logging.info(f"开始测试查询 2: '{query2}'")
        results2 = retriever.retrieve(query2, top_k=3)
        logging.info(f"查询 2 检索到 {len(results2)} 个结果。")
        for i, doc in enumerate(results2):
            logging.info(f"  结果 {i+1} (来自: {doc.metadata.get('source', 'N/A')}, page: {doc.metadata.get('page', 'N/A')}):")
            logging.info(f"    '{doc.page_content[:150]}...'")
    else:
        logging.error("无法运行演示，因为 Retriever 未能成功初始化。")

if __name__ == "__main__":
    # 注意：直接运行此脚本前，请确保已经运行过 `builder.py` 来创建索引文件。
    main()
