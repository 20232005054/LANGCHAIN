"""
RunnablePassthrough 的使用
核心思路：构建一个 RAG Chain，将用户提问 + 向量库检索到的参考资料一起送入提示词，再交给模型回答。
"""
from langchain_community.chat_models import ChatTongyi
from langchain_core.documents import Document
from langchain_core.runnables import RunnablePassthrough
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


def print_prompt(prompt):
    """调试用中间件：打印最终拼好的提示词，然后原样返回，不影响 chain 的流转"""
    print(prompt.to_string())
    print("=" * 20)
    return prompt


# ── 1. 初始化模型 ──────────────────────────────────────────────────────────────
model = ChatTongyi(model="qwen3-max")

# ── 2. 定义提示词模板 ──────────────────────────────────────────────────────────
# 模板有两个占位符：
#   {context}  → 从向量库检索到的参考资料（字符串）
#   {input}    → 用户的原始提问（字符串）
prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "以我提供的已知参考资料为主，简洁和专业的回答用户问题。参考资料:{context}。"),
        ("user", "用户提问：{input}")
    ]
)

# ── 3. 初始化内存向量库 ────────────────────────────────────────────────────────
# InMemoryVectorStore：数据存在内存中，进程结束即消失，适合演示/测试
# DashScopeEmbeddings：调用阿里云 text-embedding-v4 将文本转成向量
vector_store = InMemoryVectorStore(embedding=DashScopeEmbeddings(model="text-embedding-v4"))

# ── 4. 向向量库写入知识文档 ────────────────────────────────────────────────────
# add_texts 接收 list[str]，内部会自动调用 embedding 模型将每条文本向量化后存储
vector_store.add_texts(
    ["减肥就是要少吃多练", "在减脂期间吃东西很重要,清淡少油控制卡路里摄入并运动起来", "跑步是很好的运动哦"])

# ── 5. 用户提问 ────────────────────────────────────────────────────────────────
input_text = "怎么减肥？"

# ── 6. 创建检索器 ──────────────────────────────────────────────────────────────
# as_retriever() 将向量库包装成 Runnable 接口的检索器
# search_kwargs={"k": 2} 表示每次检索返回相似度最高的 2 条文档
retriever = vector_store.as_retriever(search_kwargs={"k": 2})


# ── 7. 文档格式化函数 ──────────────────────────────────────────────────────────
# retriever 输出 list[Document]，prompt 需要的是字符串
# 这个函数负责把文档列表拼接成一段字符串，作为 {context} 填入提示词
def format_func(docs: list[Document]):
    if not docs:
        return "无相关参考资料"

    formatted_str = "["
    for doc in docs:
        formatted_str += doc.page_content   # 取文档的纯文本内容
    formatted_str += "]"

    return formatted_str


# ── 8. 构建 RAG Chain ──────────────────────────────────────────────────────────
#
# 数据流示意：
#
#   input_text (str)
#       │
#       ├─── RunnablePassthrough() ──────────────────────────► input  (str)   ┐
#       │                                                                      ├─► prompt ─► print_prompt ─► model ─► StrOutputParser
#       └─── retriever ──► format_func ──────────────────────► context (str)  ┘
#
# RunnablePassthrough()：
#   将输入原封不动地传递出去，这里用于把 input_text 同时送给 {input} 占位符。
#   如果不用它，chain 的输入只会流向 retriever，{input} 就拿不到原始提问了。
#
# {"input": ..., "context": ...} 这个 dict 结构：
#   LangChain 会并行执行 dict 中的每个 value，然后把结果合并成一个 dict 传给下一步（prompt）。
#
chain = (
    {"input": RunnablePassthrough(), "context": retriever | format_func}
    | prompt          # 将 dict 填入模板，生成 PromptValue
    | print_prompt    # 打印提示词（调试用），原样返回
    | model           # 调用大模型，返回 AIMessage
    | StrOutputParser()  # 从 AIMessage 中提取纯文本字符串
)

# ── 9. 执行 Chain ──────────────────────────────────────────────────────────────
res = chain.invoke(input_text)
print(res)

"""
各节点输入输出总结：
┌─────────────────────┬──────────────────────────┬──────────────────────────────┐
│ 节点                │ 输入                     │ 输出                         │
├─────────────────────┼──────────────────────────┼──────────────────────────────┤
│ RunnablePassthrough │ str（用户提问）           │ str（原样透传）              │
│ retriever           │ str（用户提问）           │ list[Document]（检索结果）   │
│ format_func         │ list[Document]           │ str（拼接后的参考资料）      │
│ prompt              │ dict{input, context}     │ PromptValue（完整提示词）    │
│ model               │ PromptValue              │ AIMessage                    │
│ StrOutputParser     │ AIMessage                │ str（最终回答）              │
└─────────────────────┴──────────────────────────┴──────────────────────────────┘
"""
