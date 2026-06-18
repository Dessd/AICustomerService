from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from config import embeddings
from utils.data_loader import load_faq
from utils.logger import logger


class FAQRAG:
    """FAQ 知识库 RAG"""

    def __init__(self):
        self.faqs = load_faq()
        self.vectordb = None
        self._build_index()

    def _build_index(self):
        """构建向量索引"""
        if not self.faqs:
            logger.warning("No FAQ loaded, skip building index")
            return

        docs = []
        for faq in self.faqs:
            docs.append(Document(
                page_content=f"问题：{faq['question']}\n答案：{faq['answer']}",
                metadata={
                    "faq_id": faq["id"],
                    "category": faq["category"],
                    "question": faq["question"],
                }
            ))

        self.vectordb = Chroma.from_documents(
            documents=docs,
            embedding=embeddings,
            collection_name="faq",
        )
        logger.info(f"FAQ index built: {len(docs)} documents")

    def search(self, query: str, top_k: int = 3) -> list[dict]:
        """检索最相关的 FAQ"""
        if not self.vectordb:
            return []
        results = self.vectordb.similarity_search_with_score(query, k=top_k)
        return [
            {
                "content": doc.page_content,
                "faq_id": doc.metadata.get("faq_id"),
                "category": doc.metadata.get("category"),
                "question": doc.metadata.get("question"),
                "score": score,
            }
            for doc, score in results
        ]
