import re
from config import llm
from utils.logger import logger

# 意图分类
INTENTS = {
    "product_inquiry": "商品咨询（功能、规格、对比）",
    "order_logistics": "订单或物流查询",
    "return_exchange": "退换货请求",
    "recommendation": "商品推荐",
    "faq": "常见问题（退货政策、支付方式等）",
}

# 关键词映射（快速匹配）
KEYWORD_MAP = {
    "return_exchange": ["退货", "退款", "退换", "换货", "退掉", "不要了", "发错货", "质量问题"],
    "order_logistics": ["订单", "物流", "快递", "到哪了", "发货", "运单", "配送", "签收"],
    "recommendation": ["推荐", "有什么好的", "建议买", "哪个好", "性价比", "便宜"],
}


def classify_intent_by_keywords(question: str) -> str | None:
    """关键词快速匹配"""
    for intent, keywords in KEYWORD_MAP.items():
        for kw in keywords:
            if kw in question:
                return intent
    return None


def extract_order_id(question: str) -> str | None:
    """提取订单号"""
    match = re.search(r'\d{3}-\d{7}-\d{7}', question)
    return match.group() if match else None


def extract_tracking_number(question: str) -> str | None:
    """提取运单号"""
    match = re.search(r'[A-Z]{2}\d{10,}', question)
    return match.group() if match else None


async def classify_intent(question: str) -> dict:
    """意图识别

    Returns:
        {"intent": "product_inquiry", "confidence": 0.95, "entities": {"order_id": "xxx"}}
    """
    entities = {}

    # 1. 先提取实体
    order_id = extract_order_id(question)
    if order_id:
        entities["order_id"] = order_id

    tracking = extract_tracking_number(question)
    if tracking:
        entities["tracking_number"] = tracking

    # 2. 关键词快速匹配
    keyword_intent = classify_intent_by_keywords(question)
    if keyword_intent:
        logger.info(f"Intent (keyword): {keyword_intent}, entities: {entities}")
        return {"intent": keyword_intent, "confidence": 0.9, "entities": entities}

    # 3. LLM 分类（兜底）
    try:
        prompt = f"""判断以下用户问题属于哪个类别，只返回类别名称，不要其他内容。

类别：
- product_inquiry: 商品咨询（功能、规格、对比、参数）
- order_logistics: 订单或物流查询
- return_exchange: 退换货请求
- recommendation: 商品推荐
- faq: 常见问题（退货政策、支付方式、发票、会员等）

用户问题：{question}
类别："""

        response = await llm.ainvoke(prompt)
        intent_text = response.content.strip().lower()

        # 匹配意图
        matched = None
        for intent_key in INTENTS:
            if intent_key in intent_text:
                matched = intent_key
                break

        if not matched:
            # 默认走商品咨询
            matched = "product_inquiry"

        logger.info(f"Intent (LLM): {matched}, entities: {entities}")
        return {"intent": matched, "confidence": 0.8, "entities": entities}

    except Exception as e:
        logger.error(f"Intent classification error: {e}")
        return {"intent": "product_inquiry", "confidence": 0.5, "entities": entities}
