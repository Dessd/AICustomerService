import os

# 必须在导入任何 HuggingFace 相关库之前设置镜像
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

# DeepSeek LLM
llm = ChatOpenAI(
    model="deepseek-chat",
    base_url="https://api.deepseek.com",
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    temperature=0.7,
)

# Embedding
from langchain_huggingface import HuggingFaceEmbeddings
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# 数据路径
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
PRODUCTS_PATH = os.path.join(DATA_DIR, "products.json")
ORDERS_PATH = os.path.join(DATA_DIR, "orders.json")
FAQ_PATH = os.path.join(DATA_DIR, "faq.json")
LOGISTICS_PATH = os.path.join(DATA_DIR, "logistics.json")
