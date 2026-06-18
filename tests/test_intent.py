import pytest
import asyncio
from agent.intent import classify_intent, classify_intent_by_keywords, extract_order_id


class TestKeywordMatch:
    """关键词匹配测试"""

    def test_return_exchange(self):
        assert classify_intent_by_keywords("我想退货") == "return_exchange"
        assert classify_intent_by_keywords("退款怎么退") == "return_exchange"
        assert classify_intent_by_keywords("发错货了") == "return_exchange"

    def test_order_logistics(self):
        assert classify_intent_by_keywords("我的订单到哪了") == "order_logistics"
        assert classify_intent_by_keywords("快递物流查询") == "order_logistics"

    def test_recommendation(self):
        assert classify_intent_by_keywords("推荐一个耳机") == "recommendation"
        assert classify_intent_by_keywords("有什么好的手机") == "recommendation"

    def test_no_match(self):
        assert classify_intent_by_keywords("Sony XM5 降噪怎么样") is None


class TestEntityExtraction:
    """实体提取测试"""

    def test_order_id(self):
        assert extract_order_id("查一下订单 114-3941689-8765432") == "114-3941689-8765432"
        assert extract_order_id("114-5823467-1234567 这个订单") == "114-5823467-1234567"

    def test_no_order_id(self):
        assert extract_order_id("推荐一个耳机") is None


class TestIntentClassification:
    """意图分类集成测试"""

    @pytest.mark.asyncio
    async def test_product_inquiry(self):
        result = await classify_intent("Sony XM5 降噪效果怎么样")
        assert result["intent"] == "product_inquiry"

    @pytest.mark.asyncio
    async def test_return_with_keyword(self):
        result = await classify_intent("我想退货")
        assert result["intent"] == "return_exchange"

    @pytest.mark.asyncio
    async def test_order_with_entity(self):
        result = await classify_intent("查一下订单 114-3941689-8765432")
        assert result["intent"] == "order_logistics"
        assert result["entities"]["order_id"] == "114-3941689-8765432"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
