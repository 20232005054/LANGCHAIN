"""
知识库文件上传 Web 服务
基于 Streamlit 构建，用户通过网页上传 TXT 文件，自动完成去重校验并写入向量知识库。

运行方式：
    streamlit run app_file_uploader.py

Streamlit 机制：页面上任何元素发生变化（如上传文件），整个脚本会从头重新执行一遍。
"""
import time

import streamlit as st
from knowledge_base import KnowledgeBaseService

# ── 1. 页面标题 ────────────────────────────────────────────────────────────────
st.title("知识库更新服务")

# ── 2. 文件上传组件 ────────────────────────────────────────────────────────────
# 只接受 .txt 格式，且每次只能上传一个文件
uploader_file = st.file_uploader(
    "请上传TXT文件",
    type=['txt'],
    accept_multiple_files=False,    # False 表示仅接受一个文件的上传
)

# ── 3. 初始化知识库服务（只初始化一次）────────────────────────────────────────
# Streamlit 每次页面刷新都会重新执行脚本，直接写 KnowledgeBaseService() 会反复创建对象。
# session_state 是 Streamlit 提供的跨刷新状态字典，用它来缓存 service 实例，
# 保证整个会话期间只初始化一次 Chroma 向量库连接。
if "service" not in st.session_state:
    st.session_state["service"] = KnowledgeBaseService()

# ── 4. 处理上传文件 ────────────────────────────────────────────────────────────
if uploader_file is not None:
    # 提取文件的基本信息并展示
    file_name = uploader_file.name
    file_type = uploader_file.type
    file_size = uploader_file.size / 1024    # 转换为 KB

    st.subheader(f"文件名：{file_name}")
    st.write(f"格式：{file_type} | 大小：{file_size:.2f} KB")

    # 读取文件内容：getvalue() 返回 bytes，decode 转为字符串
    text = uploader_file.getvalue().decode("utf-8")

    # ── 5. 写入知识库 ──────────────────────────────────────────────────────────
    # st.spinner：在代码块执行期间显示转圈加载动画，提升用户体验
    with st.spinner("载入知识库中。。。"):
        time.sleep(1)
        # upload_by_str 内部会：MD5 去重 → 文本分割 → 向量化 → 写入 Chroma
        result = st.session_state["service"].upload_by_str(text, file_name)
        st.write(result)   # 显示"[成功]"或"[跳过]"的结果提示
