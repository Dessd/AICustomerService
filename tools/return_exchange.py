import uuid
from datetime import datetime
from langchain.tools import BaseTool
from utils.data_loader import load_orders
from utils.logger import logger


class ReturnExchangeTool(BaseTool):
    """处理退换货请求"""

    name: str = "return_exchange"
    description: str = (
        "处理退换货请求。输入格式：订单号|退货原因，如 '114-3941689-8765432|质量问题'"
    )

    def _run(self, input_str: str) -> str:
        parts = input_str.split("|")
        if len(parts) < 2:
            return "请提供订单号和退货原因，格式：订单号|退货原因"

        order_id = parts[0].strip()
        reason = parts[1].strip()

        # 查找订单
        orders = load_orders()
        order = None
        for o in orders:
            if o["order_id"] == order_id:
                order = o
                break

        if not order:
            return f"未找到订单 {order_id}，请检查订单号。"

        # 检查是否可退
        if not order.get("can_return"):
            return f"订单 {order_id} 当前状态不支持退换货（可能尚未发货）。"

        # 检查退货期限
        return_deadline = order.get("return_deadline")
        if return_deadline:
            deadline = datetime.strptime(return_deadline, "%Y-%m-%d")
            if datetime.now() > deadline:
                return f"订单 {order_id} 已超过退货期限（{return_deadline}），无法退换货。"

        # 退换货方案
        reason_plans = {
            "质量问题": {"free_shipping": True, "action": "退款", "message": "质量问题，免费退货，全额退款"},
            "不想要了": {"free_shipping": False, "action": "退款", "message": "非质量问题，买家承担运费，全额退款"},
            "尺寸不合": {"free_shipping": True, "action": "换货", "message": "尺寸不合，免费换货"},
            "型号不合": {"free_shipping": True, "action": "换货", "message": "型号不合，免费换货"},
            "发错货": {"free_shipping": True, "action": "退款", "message": "发错货，免费退货，全额退款"},
        }

        plan = None
        for key, val in reason_plans.items():
            if key in reason:
                plan = val
                break

        if not plan:
            plan = {"free_shipping": False, "action": "退款", "message": "其他原因，买家承担运费，全额退款"}

        # 生成退货单号
        return_id = f"RET-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:4].upper()}"

        result = (
            f"已为您创建退货申请：\n"
            f"  退货单号：{return_id}\n"
            f"  订单号：{order_id}\n"
            f"  商品：{order['product_name']}\n"
            f"  退货原因：{reason}\n"
            f"  处理方式：{plan['message']}\n"
            f"  退款金额：¥{order['price']:.2f}\n"
            f"  运费承担：{'卖家' if plan['free_shipping'] else '买家'}\n"
            f"  退货地址：深圳市南山区xxx仓库\n"
            f"  请在7天内寄出商品。退款将在收到退货后3-5个工作日内原路退回。\n"
        )

        logger.info(f"Return created: {return_id} for order {order_id}, reason: {reason}")
        return result

    async def _arun(self, input_str: str) -> str:
        return self._run(input_str)
