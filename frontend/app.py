import streamlit as st
import requests
import json
import logging

# --- 配置 ---
API_URL = "http://127.0.0.1:8000/api/chat"
logging.basicConfig(level=logging.INFO)

# --- Streamlit 页面设置 ---
st.set_page_config(
    page_title="FinReAct Agent",
    page_icon="🤖",
    layout="wide"
)

st.title("FinReAct Agent - 财报智能分析助手")
st.caption("一个由 ReAct 框架驱动，能够自主调用工具进行精确分析的智能体。")

# --- 初始化会话状态 ---
# 使用 session_state 来持久化存储聊天记录
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "您好！我是 FinReAct Agent，一个专业的财报分析助手。请问有什么可以帮您分析的吗？"}
    ]

# --- 显示聊天记录 ---
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --- 聊天输入框 ---
if prompt := st.chat_input("请输入您的问题..."):
    # 1. 将用户输入添加到聊天记录并显示
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. 显示思考中的提示，并调用后端API
    with st.chat_message("assistant"):
        with st.spinner("思考中..."):
            try:
                # 构造请求体
                payload = {"query": prompt}
                
                # 发送 POST 请求
                response = requests.post(API_URL, json=payload, timeout=300) # 设置较长的超时时间
                response.raise_for_status()  # 如果请求失败，则抛出 HTTPError
                
                # 解析响应
                api_response = response.json()
                final_answer = api_response.get("answer", "抱歉，我没有得到有效的回答。")

                # 显示最终答案
                st.markdown(final_answer)
                
                # 将助手的回答也添加到聊天记录
                st.session_state.messages.append({"role": "assistant", "content": final_answer})

            except requests.exceptions.RequestException as e:
                # 处理网络或HTTP错误
                error_message = f"请求后端服务时出错: {e}"
                logging.error(error_message)
                st.error(error_message)
                st.session_state.messages.append({"role": "assistant", "content": error_message})
            except json.JSONDecodeError:
                # 处理JSON解析错误
                error_message = "无法解析后端返回的数据格式。"
                logging.error(f"{error_message} 响应内容: {response.text}")
                st.error(error_message)
                st.session_state.messages.append({"role": "assistant", "content": error_message})


# --- 侧边栏 ---
with st.sidebar:
    st.header("使用说明")
    st.info(
        """
        这是一个基于 ReAct 框架的财报分析 Agent。您可以像与真人分析师对话一样，向它提出复杂的财报分析问题。

        **示例问题:**
        - `小米2025年上半年的总营收是多少？`
        - `比亚迪2025年第三季度的净利润是多少？`
        - `请对比亚迪和小米的研发投入。`

        **运行状态:**
        - 后端 API 应运行在 `http://127.0.0.1:8000`
        - 本前端页面由 Streamlit 构建
        """
    )

    st.header("知识库文件")
    # 这里可以未来扩展，用于显示data/raw_pdfs下的文件列表
    # a simple placeholder for now
    st.code(
        "- 比亚迪2025Q3.pdf\n- 小米2025中期.pdf",
        language=None
    )

# 要运行此应用:
# 1. 确保后端 API 服务已启动: uvicorn app.api.main:app --host 0.0.0.0 --port 8000
# 2. 在命令行中运行: streamlit run frontend/app.py
