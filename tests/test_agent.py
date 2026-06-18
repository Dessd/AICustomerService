import pytest
import asyncio
from agent.core import AmzBot


class TestAmzBot:
    """Agent 集成测试"""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.bot = AmzBot()

    @pytest.mark.asyncio
    async def test_product_inquiry(self):
        result = await self.bot.chat("Sony XM5 降噪效果怎么样")
        assert result["intent"] == "product_inquiry"
        assert len(result["reply"]) > 0

    @pytest.mark.asyncio
    async def test_order_query(self):
        result = await self.bot.chat("查一下订单 114-3941689-8765432")
        assert result["intent"] == "order_logistics"
        assert "Sony" in result["reply"] or "订单" in result["reply"]

    @pytest.mark.asyncio
    async def test_recommendation(self):
        result = await self.bot.chat("推荐一个500以内的降噪耳机")
        assert result["intent"] == "recommendation"
        assert "推荐" in result["reply"]

    @pytest.mark.asyncio
    async def test_faq(self):
        result = await self.bot.chat("退货政策是什么")
        assert result["intent"] == "faq"
        assert "退货" in result["reply"] or "30天" in result["reply"]

    @pytest.mark.asyncio
    async def test_return_exchange(self):
        result = await self.bot.chat("我想退货", buyer_id="test_user")
        assert result["intent"] == "return_exchange"
        assert "订单号" in result["reply"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
