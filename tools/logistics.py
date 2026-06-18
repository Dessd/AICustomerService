from langchain.tools import BaseTool
from utils.data_loader import load_logistics
from utils.logger import logger


class LogisticsTool(BaseTool):
    """根据运单号查询物流状态"""

    name: str = "logistics_query"
    description: str = "根据运单号查询物流状态和轨迹。输入应为运单号，如 SF1234567890"

    def _run(self, tracking_number: str) -> str:
        logistics = load_logistics()
        tracking_number = tracking_number.strip()

        for item in logistics:
            if item["tracking_number"] == tracking_number:
                status_map = {
                    "in_transit": "运输中",
                    "delivered": "已签收",
                }
                status_text = status_map.get(item["status"], item["status"])

                result = (
                    f"运单 {item['tracking_number']}（{item['carrier']}）：\n"
                    f"当前状态：{status_text}\n\n"
                    f"物流轨迹：\n"
                )
                for update in item["updates"]:
                    result += f"  {update['time']}  {update['location']}  {update['status']}\n"

                logger.info(f"Logistics query: {tracking_number} -> {status_text}")
                return result

        logger.warning(f"Tracking number not found: {tracking_number}")
        return f"未找到运单 {tracking_number} 的物流信息，请检查运单号是否正确。"

    async def _arun(self, tracking_number: str) -> str:
        return self._run(tracking_number)
