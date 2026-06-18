import pytest
from rag.product_rag import ProductRAG
from rag.faq_rag import FAQRAG


class TestProductRAG:
    """商品知识库测试"""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.rag = ProductRAG()

    def test_build_index(self):
        assert self.rag.vectordb is not None

    def test_search_basic(self):
        results = self.rag.search("Sony 降噪耳机")
        assert len(results) > 0
        assert any("Sony" in r["content"] for r in results)

    def test_search_specific(self):
        results = self.rag.search("AirPods Pro 价格")
        assert len(results) > 0
        assert any("AirPods" in r["content"] for r in results)

    def test_recommend_by_price(self):
        results = self.rag.recommend({"max_price": 500})
        assert len(results) > 0
        assert all(r["price"] <= 500 for r in results)

    def test_recommend_by_keywords(self):
        results = self.rag.recommend({"keywords": ["降噪"]})
        assert len(results) > 0


class TestFAQRAG:
    """FAQ 知识库测试"""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.rag = FAQRAG()

    def test_build_index(self):
        assert self.rag.vectordb is not None

    def test_search_return_policy(self):
        results = self.rag.search("退货政策是什么")
        assert len(results) > 0
        assert any("退货" in r["content"] for r in results)

    def test_search_payment(self):
        results = self.rag.search("支持什么支付方式")
        assert len(results) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
