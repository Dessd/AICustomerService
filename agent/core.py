from langchain_classic.memory import ConversationBufferWindowMemory
from config import llm
from agent.intent import classify_intent
from agent.prompt import SYSTEM_PROMPT, PRODUCT_INQUIRY_PROMPT, FAQ_PROMPT
from rag.product_rag import ProductRAG
from rag.faq_rag import FAQRAG
from tools.order_query import OrderQueryTool, query_orders_by_buyer
from tools.logistics import LogisticsTool
from tools.product_search import ProductSearchTool
from tools.return_exchange import ReturnExchangeTool
from utils.logger import logger


class AmzBot:
    """亚马逊智能客服 Agent"""

    def __init__(self):
        # 初始化 RAG
        logger.info("Initializing AmzBot...")
        self.product_rag = ProductRAG()
        self.faq_rag = FAQRAG()

        # 初始化工具
        self.order_tool = OrderQueryTool()
        self.logistics_tool = LogisticsTool()
        self.product_search_tool = ProductSearchTool()
        self.return_tool = ReturnExchangeTool()

        # 对话记忆
        self.memory = ConversationBufferWindowMemory(k=10, return_messages=True)

        # 退换货状态
        self.return_state = {}  # {buyer_id: {"state": "...", "order_id": "...", ...}}

        logger.info("AmzBot initialized")

    def _get_chat_history(self) -> str:
        """获取对话历史"""
        messages = self.memory.chat_memory.messages
        if not messages:
            return ""
        history = []
        for msg in messages[-6:]:  # 最近3轮
            role = "买家" if msg.type == "human" else "客服"
            history.append(f"{role}: {msg.content}")
        return "\n".join(history)

    async def chat(self, message: str, buyer_id: str = "default") -> dict:
        """处理用户消息

        Returns:
            {"reply": "...", "intent": "...", "source": "..."}
        """
        logger.info(f"Chat input: [{buyer_id}] {message}")

        # 1. 意图识别
        intent_result = await classify_intent(message)
        intent = intent_result["intent"]
        entities = intent_result["entities"]

        # 2. 路由处理
        if intent == "product_inquiry":
            reply = await self._handle_product_inquiry(message)
            source = "商品知识库"

        elif intent == "order_logistics":
            reply = self._handle_order_logistics(message, entities)
            source = "订单/物流系统"

        elif intent == "return_exchange":
            reply = self._handle_return_exchange(message, buyer_id, entities)
            source = "退换货系统"

        elif intent == "recommendation":
            reply = self._handle_recommendation(message)
            source = "商品推荐"

        elif intent == "faq":
            reply = await self._handle_faq(message)
            source = "FAQ知识库"

        else:
            reply = "抱歉，我没有理解您的问题。您可以试试问商品信息、订单状态、退换货或推荐商品。"
            source = "默认回复"

        # 3. 保存对话
        self.memory.chat_memory.add_user_message(message)
        self.memory.chat_memory.add_ai_message(reply)

        logger.info(f"Chat output: intent={intent}, source={source}")
        return {"reply": reply, "intent": intent, "source": source}

    async def _handle_product_inquiry(self, question: str) -> str:
        """处理商品咨询"""
        # RAG 检索
        results = self.product_rag.search(question, top_k=5)
        if not results:
            return "抱歉，没有找到相关商品信息。您可以换个关键词试试。"

        context = "\n".join(r["content"] for r in results)

        prompt = PRODUCT_INQUIRY_PROMPT.format(context=context, question=question)
        response = await llm.ainvoke(prompt)
        return response.content

    def _handle_order_logistics(self, message: str, entities: dict) -> str:
        """处理订单/物流查询"""
        # 有订单号
        if entities.get("order_id"):
            order_result = self.order_tool.run(entities["order_id"])

            # 如果订单有运单号，同时查物流
            if "运单号" in order_result:
                import re
                tracking_match = re.search(r'运单号：(\S+)', order_result)
                if tracking_match:
                    tracking = tracking_match.group(1).split("（")[0]
                    logistics_result = self.logistics_tool.run(tracking)
                    return f"{order_result}\n\n{logistics_result}"

            return order_result

        # 有运单号
        if entities.get("tracking_number"):
            return self.logistics_tool.run(entities["tracking_number"])

        # 没有实体，提示提供订单号
        return "请提供您的订单号或运单号，我来帮您查询。"

    def _handle_return_exchange(self, message: str, buyer_id: str, entities: dict) -> str:
        """处理退换货请求（多轮对话状态机）"""
        state = self.return_state.get(buyer_id, {"state": "INIT"})

        # 已有订单号，直接创建退货
        if entities.get("order_id") and "质量问题" in message or "不想要" in message or "发错" in message:
            return self.return_tool.run(f"{entities['order_id']}|{message}")

        if state["state"] == "INIT":
            if entities.get("order_id"):
                state["order_id"] = entities["order_id"]
                state["state"] = "WAIT_REASON"
                self.return_state[buyer_id] = state
                return (
                    f"好的，我来帮您处理订单 {entities['order_id']} 的退换货。\n\n"
                    f"请问退货原因是什么？\n"
                    f"  1. 质量问题\n"
                    f"  2. 不想要了\n"
                    f"  3. 尺寸/型号不合\n"
                    f"  4. 发错货"
                )
            else:
                state["state"] = "WAIT_ORDER_ID"
                self.return_state[buyer_id] = state
                return "好的，请问您的订单号是多少？"

        elif state["state"] == "WAIT_ORDER_ID":
            if entities.get("order_id"):
                state["order_id"] = entities["order_id"]
                state["state"] = "WAIT_REASON"
                self.return_state[buyer_id] = state
                return (
                    f"好的，我来帮您处理订单 {entities['order_id']} 的退换货。\n\n"
                    f"请问退货原因是什么？\n"
                    f"  1. 质量问题\n"
                    f"  2. 不想要了\n"
                    f"  3. 尺寸/型号不合\n"
                    f"  4. 发错货"
                )
            else:
                return "没有识别到订单号，请提供正确的订单号（格式如 114-3941689-8765432）。"

        elif state["state"] == "WAIT_REASON":
            # 映射数字到原因
            reason_map = {"1": "质量问题", "2": "不想要了", "3": "尺寸不合", "4": "发错货"}
            reason = message.strip()
            for k, v in reason_map.items():
                if k in reason or v in reason:
                    reason = v
                    break

            result = self.return_tool.run(f"{state['order_id']}|{reason}")
            # 清除状态
            self.return_state.pop(buyer_id, None)
            return result

        return "请提供订单号和退货原因，我来帮您处理。"

    def _handle_recommendation(self, message: str) -> str:
        """处理商品推荐"""
        # 解析需求
        import re
        requirements = {}

        price_match = re.search(r'(\d+)\s*以[内下]', message)
        if price_match:
            requirements["max_price"] = int(price_match.group(1))

        keywords = []
        for kw in ["降噪", "无线", "蓝牙", "耳机", "手机", "苹果", "索尼", "小米"]:
            if kw in message:
                keywords.append(kw)
        if keywords:
            requirements["keywords"] = keywords

        for cat in ["耳机", "手机"]:
            if cat in message:
                requirements["category"] = cat
                break

        results = self.product_rag.recommend(requirements)
        if not results:
            return self.product_search_tool.run(message)

        lines = ["为您推荐以下商品：\n"]
        for i, p in enumerate(results, 1):
            lines.append(
                f"  {i}. {p['name']} - ¥{p['price']:.2f}\n"
                f"     评分：{p['rating']}/5.0（{p['review_count']}条评价）\n"
                f"     简介：{p['description']}\n"
            )

        return "\n".join(lines)

    async def _handle_faq(self, question: str) -> str:
        """处理 FAQ 问题"""
        results = self.faq_rag.search(question, top_k=2)
        if not results:
            return "抱歉，没有找到相关FAQ。您可以转人工客服获取帮助。"

        # 如果最佳匹配分数很高，直接返回
        if results[0]["score"] < 0.3:
            return results[0]["content"].split("答案：")[-1].strip()

        context = "\n".join(r["content"] for r in results)
        prompt = FAQ_PROMPT.format(context=context, question=question)
        response = await llm.ainvoke(prompt)
        return response.content
