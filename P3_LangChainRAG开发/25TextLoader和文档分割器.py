"""
TextLoader 和文档分割器的使用示例

功能：
1. 使用 TextLoader 加载文本文件
2. 使用 RecursiveCharacterTextSplitter 对文本进行分段处理
3. 输出分段结果

应用场景：
- 处理长文本文件，将其分割成适合模型处理的小块
- 为 RAG 系统准备文档片段
- 提高文本处理的效率和准确性
"""

from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

# 安装必要的依赖包
# pip install langchain_text_splitters

# 1. 使用 TextLoader 加载文本文件
# 参数说明：
# - file_path: 文本文件路径
# - encoding: 文件编码格式，默认为 utf-8
loader = TextLoader("./P3_LangChainRAG开发/data/Python基础语法.txt", encoding="utf-8")

# 2. 加载文档
# load() 方法返回一个 Document 对象列表
# 每个 Document 对象包含 page_content（文本内容）和 metadata（元数据）
docs = loader.load()        # [Document]
print(f"原始文档数量: {len(docs)}")
print(f"原始文档内容长度: {len(docs[0].page_content)} 字符")

# 3. 创建文档分割器
# RecursiveCharacterTextSplitter 是一种递归式的文本分割器
# 它会根据指定的分隔符列表，递归地将文本分割成小块

# 分割器参数说明：
# - chunk_size: 每个分段的最大字符数
# - chunk_overlap: 分段之间的重叠字符数，用于保持上下文连续性
# - separators: 文本分割的分隔符列表，按照优先级从高到低排列
# - length_function: 用于计算文本长度的函数，默认为 len()
splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,         # 分段的最大字符数
    chunk_overlap=50,       # 分段之间允许重叠字符数
    # 文本自然段落分隔的依据符号（按优先级排序）
    separators=["\n\n", "\n", "。", "！", "？", ".", "!", "?", " ", ""],
    length_function=len,    # 统计字符的依据函数
)

# 4. 执行文档分割
# split_documents() 方法将 Document 对象列表分割成多个小的 Document 对象
split_docs = splitter.split_documents(docs)

# 5. 输出分割结果
print(f"\n分割后的文档数量: {len(split_docs)}")

# 遍历输出每个分段的内容
for i, doc in enumerate(split_docs):
    print(f"\n=== 分段 {i+1} ===")
    print(f"分段长度: {len(doc.page_content)} 字符")
    print("="*20)
    print(doc.page_content)
    print("="*10)

# 6. 分割器的工作原理
"""
RecursiveCharacterTextSplitter 的工作原理：
1. 尝试使用第一个分隔符（优先级最高）分割文本
2. 检查每个分段的长度是否超过 chunk_size
3. 如果超过，使用下一个分隔符继续分割
4. 重复此过程，直到所有分段都不超过 chunk_size
5. 确保分段之间有 chunk_overlap 的重叠部分，保持上下文连续性

这种方法的优点：
- 能够根据文本的自然结构进行分割
- 避免在单词或句子中间分割
- 保持段落的完整性
"""

