from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from config import embeddings
from utils.data_loader import load_products
from utils.logger import logger


class ProductRAG:
    """商品知识库 RAG"""

    def __init__(self):
        self.products = load_products()
        self.vectordb = None
        self._build_index()

    def _product_to_docs(self, product: dict) -> list[Document]:
        """将一个商品转为多个文档片段"""
        docs = []
        pid = product["id"]
        name = product["name"]

        # 片段1: 基本信息
        docs.append(Document(
            page_content=(
                f"{name} 基本信息：价格{product['price']}元，"
                f"评分{product['rating']}（{product['review_count']}条评价），"
                f"{product['description']}。"
                f"卖家：{product['seller']}，库存：{product['stock']}件"
            ),
            metadata={"product_id": pid, "type": "basic", "name": name}
        ))

        # 片段2: 产品特性
        docs.append(Document(
            page_content=f"{name} 产品特性：{'、'.join(product['features'])}",
            metadata={"product_id": pid, "type": "features", "name": name}
        ))

        # 片段3: 技术规格
        specs = "、".join(f"{k}:{v}" for k, v in product["specs"].items())
        docs.append(Document(
            page_content=f"{name} 技术规格：{specs}",
            metadata={"product_id": pid, "type": "specs", "name": name}
        ))

        # 片段4: 用户评价
        docs.append(Document(
            page_content=(
                f"{name} 用户评价：共{product['review_count']}条评价，"
                f"评分{product['rating']}/5.0"
            ),
            metadata={"product_id": pid, "type": "reviews", "name": name}
        ))

        # 片段5: 关键词（用于推荐匹配）
        docs.append(Document(
            page_content=f"{name} 关键词：{'、'.join(product['keywords'])}",
            metadata={"product_id": pid, "type": "keywords", "name": name}
        ))

        return docs

    def _build_index(self):
        """构建向量索引"""
        if not self.products:
            logger.warning("No products loaded, skip building index")
            return

        all_docs = []
        for p in self.products:
            all_docs.extend(self._product_to_docs(p))

        self.vectordb = Chroma.from_documents(
            documents=all_docs,
            embedding=embeddings,
            collection_name="products",
        )
        logger.info(f"Product index built: {len(all_docs)} documents from {len(self.products)} products")

    def search(self, query: str, top_k: int = 3) -> list[dict]:
        """检索最相关的商品片段"""
        if not self.vectordb:
            return []
        results = self.vectordb.similarity_search_with_score(query, k=top_k)
        return [
            {
                "content": doc.page_content,
                "product_id": doc.metadata.get("product_id"),
                "product_name": doc.metadata.get("name"),
                "type": doc.metadata.get("type"),
                "score": score,
            }
            for doc, score in results
        ]

    def recommend(self, requirements: dict) -> list[dict]:
        """根据需求推荐商品

        requirements: {"max_price": 500, "keywords": ["降噪"], "category": "耳机"}
        """
        candidates = self.products

        # 按价格筛选
        if "max_price" in requirements:
            candidates = [p for p in candidates if p["price"] <= requirements["max_price"]]

        # 按品类筛选
        if "category" in requirements:
            candidates = [p for p in candidates if p["category"] == requirements["category"]]

        # 按关键词匹配打分
        if "keywords" in requirements:
            scored = []
            for p in candidates:
                match_count = sum(
                    1 for kw in requirements["keywords"]
                    if kw in " ".join(p["keywords"]) or kw in p["name"] or kw in p["description"]
                )
                scored.append((match_count, p))
            scored.sort(key=lambda x: (-x[0], -x[1]["rating"]))
            candidates = [p for _, p in scored if scored[0][0] == 0 or _ > 0]

        # 按评分排序
        candidates.sort(key=lambda p: -p["rating"])

        return [
            {
                "id": p["id"],
                "name": p["name"],
                "price": p["price"],
                "rating": p["rating"],
                "review_count": p["review_count"],
                "description": p["description"],
            }
            for p in candidates[:3]
        ]
