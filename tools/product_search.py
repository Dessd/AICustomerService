from langchain.tools import BaseTool
from utils.data_loader import load_products
from utils.logger import logger


class ProductSearchTool(BaseTool):
    """搜索和推荐商品"""

    name: str = "product_search"
    description: str = (
        "根据用户需求搜索和推荐商品。输入应为需求描述，如'500以内的降噪耳机'或'苹果手机'"
    )

    def _run(self, query: str) -> str:
        products = load_products()
        query_lower = query.lower()

        # 解析价格限制
        max_price = None
        import re
        price_match = re.search(r'(\d+)\s*以[内下]', query)
        if price_match:
            max_price = int(price_match.group(1))

        # 关键词匹配
        keywords = []
        for kw in ["降噪", "无线", "蓝牙", "头戴式", "入耳式", "苹果", "索尼", "小米", "三星",
                     "耳机", "手机", "便宜", "性价比", "高端", "旗舰"]:
            if kw in query:
                keywords.append(kw)

        # 品牌匹配
        brand_map = {"苹果": "Apple", "索尼": "Sony", "小米": "Xiaomi", "三星": "Samsung",
                      "jbl": "JBL", "bose": "Bose", "anker": "Anker"}
        target_brand = None
        for cn, en in brand_map.items():
            if cn in query or en.lower() in query_lower:
                target_brand = en
                break

        # 筛选
        candidates = products
        if max_price:
            candidates = [p for p in candidates if p["price"] <= max_price]
        if target_brand:
            candidates = [p for p in candidates if p["brand"] == target_brand]

        # 关键词打分
        if keywords:
            scored = []
            for p in candidates:
                text = f"{p['name']} {p['description']} {' '.join(p['keywords'])} {p['brand']}"
                score = sum(1 for kw in keywords if kw in text.lower())
                scored.append((score, p))
            scored.sort(key=lambda x: (-x[0], -x[1]["rating"]))
            candidates = [p for s, p in scored if s > 0] if any(s > 0 for s, _ in scored) else candidates

        # 按评分排序
        candidates.sort(key=lambda p: -p["rating"])
        candidates = candidates[:3]

        if not candidates:
            return "抱歉，没有找到符合条件的商品。"

        lines = ["为您推荐以下商品：\n"]
        for i, p in enumerate(candidates, 1):
            lines.append(
                f"  {i}. {p['name']} - ¥{p['price']:.2f}\n"
                f"     评分：{p['rating']}/5.0（{p['review_count']}条评价）\n"
                f"     简介：{p['description']}\n"
            )

        logger.info(f"Product search: '{query}' -> {len(candidates)} results")
        return "\n".join(lines)

    async def _arun(self, query: str) -> str:
        return self._run(query)
