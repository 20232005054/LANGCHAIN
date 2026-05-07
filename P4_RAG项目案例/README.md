# RAG 智能客服项目

基于 LangChain + Chroma + 阿里云通义千问的 RAG（检索增强生成）智能客服系统，支持知识库上传、向量检索、多轮对话。

---

## 📋 项目简介

本项目实现了一个完整的 RAG 应用，包含：

- **知识库管理**：通过 Web 界面上传 TXT 文件，自动向量化并存储
- **智能问答**：基于向量检索 + 大模型生成，提供准确的知识库问答
- **对话记忆**：支持多轮对话，自动保存会话历史
- **去重机制**：基于 MD5 校验，避免重复内容污染知识库

---

## 🏗️ 项目结构

```
P4_RAG项目案例/
├── app_file_uploader.py      # 知识库上传 Web 服务
├── app_qa.py                 # 智能问答 Web 服务
├── rag.py                    # RAG 核心逻辑（Chain 构建）
├── knowledge_base.py         # 知识库管理（上传、分割、向量化）
├── vector_stores.py          # 向量存储服务（Chroma 封装）
├── file_history_store.py     # 对话历史持久化（文件存储）
├── config_data.py            # 全局配置文件
├── md5.text                  # MD5 去重记录文件
├── data/                     # 知识库原始文件
│   ├── 尺码推荐.txt
│   ├── 洗涤养护.txt
│   └── 颜色选择.txt
├── chroma_db/                # 向量数据库存储目录
└── chat_history/             # 对话历史存储目录
    └── user_001              # 用户会话记录
```

---

## 🚀 快速开始

### 1. 环境准备

确保已安装 Python 3.8+ 和虚拟环境：

```bash
# 激活虚拟环境（如果还没激活）
venv\Scripts\activate

# 安装依赖
pip install streamlit langchain langchain-chroma langchain-community dashscope
```

### 2. 配置 API Key

在环境变量中配置阿里云 DashScope API Key：

```bash
# Windows PowerShell
$env:DASHSCOPE_API_KEY="your-api-key-here"

# Windows CMD
set DASHSCOPE_API_KEY=your-api-key-here

# Linux/Mac
export DASHSCOPE_API_KEY=your-api-key-here
```

或在代码中直接设置（不推荐）：
```python
import os
os.environ["DASHSCOPE_API_KEY"] = "your-api-key-here"
```

### 3. 启动服务

#### 方式一：先上传知识库，再启动问答（推荐）

```bash
# 步骤 1：启动知识库上传服务
streamlit run app_file_uploader.py

# 在浏览器中上传 data/ 目录下的 TXT 文件
# 上传完成后，关闭该服务

# 步骤 2：启动智能问答服务
streamlit run app_qa.py

# 在浏览器中开始提问
```

#### 方式二：直接启动问答（需已上传过知识库）

```bash
streamlit run app_qa.py
```

---

## 💡 使用说明

### 知识库上传（app_file_uploader.py）

1. 访问 `http://localhost:8501`
2. 点击"Browse files"选择 TXT 文件
3. 系统自动：
   - 计算文件内容 MD5
   - 检查是否已存在（去重）
   - 文本分割（超过 1000 字符）
   - 调用 embedding 模型向量化
   - 存入 Chroma 向量库

**支持的文件格式**：`.txt`（UTF-8 编码）

### 智能问答（app_qa.py）

1. 访问 `http://localhost:8501`（或 8502，如果 8501 被占用）
2. 在输入框中提问，例如：
   - "针织毛衣如何保养？"
   - "我体重 180 斤，推荐什么尺码？"
   - "深色衣服怎么洗？"
3. 系统自动：
   - 向量检索相关知识片段
   - 结合对话历史
   - 调用大模型生成回答
   - 保存对话记录

---

## ⚙️ 配置说明

编辑 `config_data.py` 可调整以下参数：

```python
# 文本分割
chunk_size = 1000              # 每个文本块最大字符数
chunk_overlap = 100            # 相邻文本块重叠字符数
max_split_char_number = 1000   # 超过此长度才分割

# 向量检索
similarity_threshold = 1       # 检索返回的文档数量（k 值）

# 模型配置
embedding_model_name = "text-embedding-v4"  # 阿里云 embedding 模型
chat_model_name = "qwen3-max"               # 阿里云对话模型

# 会话配置
session_config = {
    "configurable": {
        "session_id": "user_001",  # 用户会话 ID
    }
}
```

---

## 🔧 核心技术

### 1. MD5 去重机制

```python
# 上传流程
文本内容 → MD5 哈希 → 查询 md5.text
    ├─ 已存在 → 跳过
    └─ 不存在 → 向量化 → 入库 → 记录 MD5
```

**优势**：避免重复内容污染知识库，节省 API 调用成本。

### 2. RAG Chain 结构

```python
用户提问
    ├─ RunnablePassthrough → {input}
    └─ 向量检索 → 格式化 → {context}
            ↓
    合并 {input, context, history}
            ↓
    提示词模板 → 大模型 → 流式输出
```

### 3. 对话历史管理

- 基于文件的持久化存储（`chat_history/`）
- 每个用户独立会话文件
- 自动加载历史上下文

---

## 📊 数据流示意图

```
┌─────────────┐
│  上传 TXT   │
└──────┬──────┘
       │
       ▼
┌─────────────┐      ┌──────────────┐
│  MD5 去重   │─No──▶│  文本分割    │
└──────┬──────┘      └──────┬───────┘
       │                    │
      Yes                   ▼
       │             ┌──────────────┐
       │             │  向量化      │
       │             │ (embedding)  │
       │             └──────┬───────┘
       │                    │
       │                    ▼
       │             ┌──────────────┐
       │             │  Chroma 存储 │
       │             └──────────────┘
       │
       ▼
   [跳过]


┌─────────────┐
│  用户提问   │
└──────┬──────┘
       │
       ▼
┌─────────────┐      ┌──────────────┐
│  向量检索   │─────▶│  相关文档    │
└─────────────┘      └──────┬───────┘
                            │
       ┌────────────────────┘
       │
       ▼
┌─────────────┐      ┌──────────────┐
│  构建提示词 │◀─────│  对话历史    │
└──────┬──────┘      └──────────────┘
       │
       ▼
┌─────────────┐
│  大模型生成 │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  流式输出   │
└─────────────┘
```

---

## 🐛 常见问题

### 1. 启动报错：`missing ScriptRunContext`

**原因**：使用了 `python app_qa.py` 而不是 `streamlit run`

**解决**：
```bash
streamlit run app_qa.py  # ✅ 正确
```

### 2. 检索不到内容

**原因**：知识库为空或未上传文件

**解决**：先运行 `app_file_uploader.py` 上传知识文档

### 3. API 调用失败

**原因**：未配置 `DASHSCOPE_API_KEY` 或 API Key 无效

**解决**：检查环境变量配置，确保 API Key 有效

### 4. 向量库路径错误

**原因**：`chroma_db/` 目录不存在或权限不足

**解决**：项目会自动创建目录，检查文件系统权限

---

## 📝 开发说明

### 测试 RAG 功能（不启动 Web）

```bash
python rag.py
```

输出示例：
```
====================
System: 以我提供的已知参考资料为主...
参考资料: [文档片段：针织毛衣需要...]
User: 针织毛衣如何保养？
====================
针织毛衣建议手洗，使用中性洗涤剂...
```

### 清空对话历史

删除 `chat_history/user_001` 文件即可。

### 重置知识库

删除 `chroma_db/` 目录和 `md5.text` 文件，重新上传。

---

## 📦 依赖清单

```
streamlit>=1.56.0
langchain>=0.3.0
langchain-chroma>=1.1.0
langchain-community>=0.3.0
dashscope>=1.20.0
chromadb>=1.3.5
```

---

## 📄 许可证

本项目仅供学习交流使用。

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

## 📧 联系方式

如有问题，请通过 Issue 反馈。
