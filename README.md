# AmzBot - 亚马逊电商智能客服系统

基于 LangChain 的 AI 智能客服系统，模拟亚马逊店铺客服场景。

## 功能特性

- 📱 **商品知识库问答** - RAG 检索商品信息，精准回答规格、对比等问题
- 📦 **订单/物流查询** - Function Calling 查询订单状态和物流轨迹
- 🔄 **退换货流程引导** - 多轮对话状态机，完整退换货 SOP
- 🎯 **智能商品推荐** - 需求解析 + 筛选排序，附推荐理由
- ❓ **FAQ 自动回复** - RAG 检索常见问题，直接返回标准答案
- 🧠 **意图识别** - 关键词匹配 + LLM 分类，5 种意图路由

## 页面展示

![页面展示](screenshots/页面展示.png)

## 技术架构

```
买家提问
     │
     ▼
[意图识别] ──→ DeepSeek 判断意图类别
     │
     ├── 商品咨询 → [RAG 检索] → 商品知识库 → 精准回答
     ├── 退换货   → [Agent] → 订单查询 + 退换货流程引导
     ├── 物流查询 → [Function Calling] → 订单工具 → 物流状态
     ├── 商品推荐 → [Agent] → 商品筛选 + 推荐理由
     └── FAQ问答  → [RAG 检索] → FAQ知识库 → 直接回答
     │
     ▼
[对话记忆] ──→ 保留上下文（多轮对话）
     │
     ▼
[Streamlit UI] ──→ 展示答案 + 推荐商品卡片
```

## 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| LLM | DeepSeek (deepseek-chat) | OpenAI 兼容 API |
| 框架 | LangChain | RAG + Agent 编排 |
| 向量数据库 | ChromaDB | 商品 + FAQ 知识库 |
| Embedding | sentence-transformers | 本地免费向量化 |
| 前端 | Streamlit | 聊天界面 |
| 后端 | Python 3.11+ | 主语言 |

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env，填入 DeepSeek API Key
```

### 3. 运行

```bash
streamlit run app.py
```

## 目录结构

```
amzbot/
├── app.py                       # Streamlit 主入口
├── config.py                    # 配置管理
├── agent/
│   ├── core.py                  # 客服 Agent 核心
│   ├── intent.py                # 意图识别模块
│   └── prompt.py                # 系统提示词
├── rag/
│   ├── product_rag.py           # 商品知识库 RAG
│   └── faq_rag.py               # FAQ 知识库 RAG
├── tools/
│   ├── order_query.py           # 订单查询工具
│   ├── logistics.py             # 物流查询工具
│   ├── return_exchange.py       # 退换货工具
│   └── product_search.py        # 商品搜索/推荐工具
├── data/                        # 模拟数据
├── utils/                       # 工具函数
└── tests/                       # 测试用例
```

## 示例对话

**商品咨询：**
> 用户：Sony XM5 降噪效果怎么样？
> AmzBot：Sony WH-1000XM5 采用行业领先主动降噪技术...

**订单查询：**
> 用户：查一下订单 114-3941689-8765432
> AmzBot：订单 114-3941689-8765432：商品 Sony WH-1000XM5，状态已发货...

**退换货：**
> 用户：我想退货
> AmzBot：好的，请问您的订单号是多少？
> 用户：114-3941689-8765432
> AmzBot：请问退货原因是什么？1.质量问题 2.不想要了...

**商品推荐：**
> 用户：推荐一个500以内的降噪耳机
> AmzBot：为您推荐：1. JBL Tune 760NC - ¥499...

## 运行测试

```bash
pytest tests/ -v
```

## 项目亮点

- 结合真实亚马逊运营经验，客服场景贴近实际
- 完整退换货 SOP 流程（30天退货期、原因分类、运费规则）
- 意图识别 + 多模块协作，非简单问答
- 独立的双 RAG 知识库（商品 + FAQ），避免检索混淆
- 多轮对话状态机，引导式退换货流程
