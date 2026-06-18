import json
from config import PRODUCTS_PATH, ORDERS_PATH, FAQ_PATH, LOGISTICS_PATH
from utils.logger import logger


def load_json(path: str) -> list:
    """加载 JSON 数据文件"""
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        logger.info(f"Loaded {len(data)} items from {path}")
        return data
    except FileNotFoundError:
        logger.error(f"File not found: {path}")
        return []
    except json.JSONDecodeError as e:
        logger.error(f"JSON decode error in {path}: {e}")
        return []


def load_products() -> list:
    return load_json(PRODUCTS_PATH)


def load_orders() -> list:
    return load_json(ORDERS_PATH)


def load_faq() -> list:
    return load_json(FAQ_PATH)


def load_logistics() -> list:
    return load_json(LOGISTICS_PATH)
