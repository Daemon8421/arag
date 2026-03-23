import os
import pickle
from pathlib import Path
import logging

import faiss
import numpy as np
from langchain_community.document_loaders import PyPDFLoader
# from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_text_splitters import RecursiveCharacterTextSplitter
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

# 配置日志
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s')

# --- 配置常量 ---
# 使用 Path 对象来处理路径，提高跨平台兼容性
# BASE_DIR 是项目根目录 (d:\project\pythonproject\arag)
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# 定义数据目录
RAW_PDFS_DIR = BASE_DIR / "data" / "raw_pdfs"
KB_STORE_DIR = BASE_DIR / "data" / "knowledge_base_store"

# 默认的 Embedding 模型
# DEFAULT_EMBEDDING_MODEL = 'paraphrase-multilingual-mpnet-base-v2'
DEFAULT_EMBEDDING_MODEL = "/mnt/d/project/pythonproject/arag/weights/bge-large-zh-v1.5"

# 定义持久化文件的路径
FAISS_INDEX_PATH = KB_STORE_DIR / "faiss_index.bin"
DOCUMENTS_PATH = KB_STORE_DIR / "documents.pkl"
BM25_INDEX_PATH = KB_STORE_DIR / "bm25_index.pkl"


class KnowledgeBaseBuilder:
    """
    负责从PDF文档构建和持久化知识库。

    该类会处理PDF的加载、文本分块、向量化，并构建BM25和FAISS两种索引，
    最后将所有构建好的数据持久化到本地磁盘。
    """

    def __init__(self,
                 pdfs_dir=RAW_PDFS_DIR,
                 model_name=DEFAULT_EMBEDDING_MODEL):
        """
        初始化Builder。

        Args:
            pdfs_dir (Path or str): 存放原始PDF文件的目录。
            model_name (str): 用于生成文本向量的SentenceTransformer模型名称。
        """
        self.pdfs_dir = Path(pdfs_dir)
        logging.info(f"使用 Embedding 模型: {model_name}")
        self.embedding_model = SentenceTransformer(model_name)
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000, chunk_overlap=200, length_function=len)

    def _load_and_split_pdfs(self) -> list:
        """
        加载并切割指定目录下的所有PDF文件。

        Returns:
            list: LangChain Document 对象的列表，每个对象代表一个文本块。
        """
        pdf_files = list(self.pdfs_dir.glob("*.pdf"))
        if not pdf_files:
            logging.warning(f"在目录 {self.pdfs_dir} 中没有找到 PDF 文件。")
            return []

        logging.info(
            f"找到 {len(pdf_files)} 个 PDF 文件进行处理: {[f.name for f in pdf_files]}")

        docs = []
        for pdf_file in pdf_files:
            try:
                loader = PyPDFLoader(str(pdf_file))
                docs.extend(loader.load_and_split(self.text_splitter))
            except Exception as e:
                logging.error(f"处理文件 {pdf_file.name} 时发生错误: {e}")

        logging.info(f"所有PDF共被切分为 {len(docs)} 个文本块。")
        return docs

    def build(self):
        """
        执行知识库的完整构建流程并持久化。
        """
        # 确保存储目录存在
        KB_STORE_DIR.mkdir(exist_ok=True)

        # 1. 加载和分块文档
        documents = self._load_and_split_pdfs()
        if not documents:
            logging.info("没有可处理的文档，构建流程终止。")
            return

        # 提取纯文本内容用于后续处理
        doc_contents = [d.page_content for d in documents]

        # 2. 构建并持久化 BM25 索引
        logging.info("开始构建 BM25 索引...")
        tokenized_corpus = [doc.split(" ") for doc in doc_contents]
        bm25 = BM25Okapi(tokenized_corpus)
        with open(BM25_INDEX_PATH, "wb") as f:
            pickle.dump(bm25, f)
        logging.info(f"BM25 索引已成功构建并保存到 {BM25_INDEX_PATH}")

        # 3. 构建并持久化 FAISS 向量索引
        logging.info("开始使用 SentenceTransformer 生成文本向量...")
        embeddings = self.embedding_model.encode(doc_contents,
                                                 convert_to_numpy=True,
                                                 show_progress_bar=True)

        logging.info(f"向量生成完毕，维度为: {embeddings.shape}")

        d = embeddings.shape[1]  # 向量维度
        faiss_index = faiss.IndexFlatL2(d)
        faiss_index.add(embeddings.astype('float32'))

        faiss.write_index(faiss_index, str(FAISS_INDEX_PATH))
        logging.info(f"FAISS 索引已成功构建并保存到 {FAISS_INDEX_PATH}")

        # 4. 持久化处理后的文档块
        with open(DOCUMENTS_PATH, "wb") as f:
            pickle.dump(documents, f)
        logging.info(f"文档块已成功保存到 {DOCUMENTS_PATH}")

        logging.info("知识库构建完成！")


def main():
    """主函数，用于直接运行脚本"""
    builder = KnowledgeBaseBuilder()
    builder.build()


if __name__ == "__main__":
    main()
