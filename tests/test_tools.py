import pytest
from tools.order_query import OrderQueryTool, query_orders_by_buyer
from tools.logistics import LogisticsTool
from tools.product_search import ProductSearchTool
from tools.return_exchange import ReturnExchangeTool


class TestOrderQueryTool:
    """订单查询测试"""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.tool = OrderQueryTool()

    def test_query_existing_order(self):
        result = self.tool.run("114-3941689-8765432")
        assert "Sony WH-1000XM5" in result
        assert "已发货" in result

    def test_query_nonexistent_order(self):
        result = self.tool.run("000-0000000-0000000")
        assert "未找到" in result

    def test_query_by_buyer(self):
        result = query_orders_by_buyer("buyer_001")
        assert "buyer_001" in result
        assert "2 个订单" in result


class TestLogisticsTool:
    """物流查询测试"""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.tool = LogisticsTool()

    def test_query_existing_tracking(self):
        result = self.tool.run("SF1234567890")
        assert "顺丰速运" in result
        assert "物流轨迹" in result

    def test_query_nonexistent_tracking(self):
        result = self.tool.run("XX0000000000")
        assert "未找到" in result


class TestProductSearchTool:
    """商品搜索测试"""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.tool = ProductSearchTool()

    def test_search_with_price(self):
        result = self.tool.run("500以内的降噪耳机")
        assert "推荐" in result

    def test_search_by_brand(self):
        result = self.tool.run("索尼耳机")
        assert "Sony" in result

    def test_search_no_result(self):
        result = self.tool.run("不存在的商品xyz")
        assert "没有找到" in result or "推荐" in result


class TestReturnExchangeTool:
    """退换货测试"""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.tool = ReturnExchangeTool()

    def test_return_quality_issue(self):
        result = self.tool.run("114-3941689-8765432|质量问题")
        assert "退货申请" in result
        assert "卖家" in result  # 卖家承担运费

    def test_return_no_reason(self):
        result = self.tool.run("114-3941689-8765432")
        assert "请提供" in result

    def test_return_nonexistent_order(self):
        result = self.tool.run("000-0000000-0000000|质量问题")
        assert "未找到" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
