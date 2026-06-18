from langchain.tools import BaseTool
from utils.data_loader import load_orders
from utils.logger import logger


class OrderQueryTool(BaseTool):
    """根据订单号查询订单详情"""

    name: str = "order_query"
    description: str = "根据订单号查询订单详情。输入应为订单号，如 114-3941689-8765432"

    def _run(self, order_id: str) -> str:
        orders = load_orders()
        order_id = order_id.strip()

        for order in orders:
            if order["order_id"] == order_id:
                status_map = {
                    "pending": "待发货",
                    "shipped": "已发货",
                    "delivered": "已签收",
                }
                status_text = status_map.get(order["status"], order["status"])

                result = (
                    f"订单 {order['order_id']}：\n"
                    f"  商品：{order['product_name']}\n"
                    f"  数量：{order['quantity']}\n"
                    f"  金额：¥{order['price']:.2f}\n"
                    f"  状态：{status_text}\n"
                    f"  下单时间：{order['order_date']}\n"
                )
                if order.get("shipping_date"):
                    result += f"  发货时间：{order['shipping_date']}\n"
                if order.get("estimated_delivery"):
                    result += f"  预计送达：{order['estimated_delivery']}\n"
                if order.get("tracking_number"):
                    result += f"  运单号：{order['tracking_number']}（{order['carrier']}）\n"

                logger.info(f"Order query: {order_id} -> {status_text}")
                return result

        logger.warning(f"Order not found: {order_id}")
        return f"未找到订单 {order_id}，请检查订单号是否正确。"

    async def _arun(self, order_id: str) -> str:
        return self._run(order_id)


def query_orders_by_buyer(buyer_id: str) -> str:
    """根据买家ID查询所有订单"""
    orders = load_orders()
    buyer_orders = [o for o in orders if o["buyer_id"] == buyer_id]

    if not buyer_orders:
        return f"未找到买家 {buyer_id} 的订单记录。"

    status_map = {"pending": "待发货", "shipped": "已发货", "delivered": "已签收"}
    lines = [f"买家 {buyer_id} 共有 {len(buyer_orders)} 个订单：\n"]
    for o in buyer_orders:
        lines.append(
            f"  {o['order_id']} | {o['product_name']} | "
            f"¥{o['price']:.2f} | {status_map.get(o['status'], o['status'])} | "
            f"{o['order_date']}"
        )

    return "\n".join(lines)
