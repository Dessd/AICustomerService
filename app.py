import os
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

import asyncio
import streamlit as st
from agent.core import AmzBot

st.set_page_config(
    page_title="AmzBot - 亚马逊智能客服",
    page_icon="🛒",
    layout="wide",
)

# 初始化 Agent
@st.cache_resource
def get_bot():
    return AmzBot()


def main():
    bot = get_bot()

    # 侧边栏
    with st.sidebar:
        st.title("🛒 AmzBot")
        st.markdown("**亚马逊智能客服助手**")
        st.divider()

        st.subheader("📦 快捷查询")
        order_input = st.text_input("订单号查询", placeholder="114-3941689-8765432")
        if st.button("查询订单") and order_input:
            with st.spinner("查询中..."):
                result = bot.order_tool.run(order_input)
                st.info(result)

        st.divider()

        st.subheader("💡 常见问题")
        faq_items = [
            "退货政策是什么？",
            "支持哪些支付方式？",
            "多久能收到货？",
            "发票怎么开？",
        ]
        for faq in faq_items:
            if st.button(faq, key=f"faq_{faq}"):
                st.session_state.messages.append({"role": "user", "content": faq})
                with st.spinner("思考中..."):
                    loop = asyncio.new_event_loop()
                    result = loop.run_until_complete(bot.chat(faq))
                    loop.close()
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": result["reply"],
                    "intent": result["intent"],
                    "source": result["source"],
                })
                st.rerun()

        st.divider()
        if st.button("🗑️ 清空对话"):
            st.session_state.messages = []
            st.rerun()

    # 主区域
    st.title("💬 AmzBot 智能客服")

    # 初始化对话
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    "您好！我是 AmzBot，亚马逊店铺的AI客服助手 🛒\n\n"
                    "我可以帮您：\n"
                    "- 📱 查询商品信息和规格\n"
                    "- 📦 查询订单和物流状态\n"
                    "- 🔄 处理退换货请求\n"
                    "- 🎯 推荐合适的商品\n"
                    "- ❓ 回答常见问题\n\n"
                    "请问有什么可以帮您的？"
                ),
                "intent": "greeting",
                "source": "系统",
            }
        ]

    # 显示对话历史
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg["role"] == "assistant" and msg.get("intent") not in ("greeting", None):
                st.caption(f"📍 意图: {msg.get('intent', '-')} | 来源: {msg.get('source', '-')}")

    # 用户输入
    if prompt := st.chat_input("请输入您的问题..."):
        # 显示用户消息
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # 处理并显示回复
        with st.chat_message("assistant"):
            with st.spinner("思考中..."):
                loop = asyncio.new_event_loop()
                result = loop.run_until_complete(bot.chat(prompt))
                loop.close()

            st.markdown(result["reply"])
            st.caption(f"📍 意图: {result['intent']} | 来源: {result['source']}")

        st.session_state.messages.append({
            "role": "assistant",
            "content": result["reply"],
            "intent": result["intent"],
            "source": result["source"],
        })


if __name__ == "__main__":
    main()
