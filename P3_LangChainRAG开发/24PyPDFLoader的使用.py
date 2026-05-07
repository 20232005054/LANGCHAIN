"""
PyPDFLoader 的使用示例

功能：
- 使用 PyPDFLoader 加载 PDF 文件
- 支持不同的加载模式
- 处理加密 PDF 文件
- 演示惰性加载方法

应用场景：
- 从 PDF 文档中提取文本内容
- 为 RAG 系统准备 PDF 文档数据
- 批量处理 PDF 文件
- 分析 PDF 文档内容
"""

from langchain_community.document_loaders import PyPDFLoader

# 创建 PDF 加载器
# 参数说明：
# - file_path: PDF 文件路径
# - mode: 加载模式
#   - "page": 默认模式，每个页面生成一个 Document 对象
#   - "single": 所有页面合并为一个 Document 对象
# - password: PDF 文件密码（如果有）
# - extract_images: 是否提取图片（默认为 False）
# - text_kwargs: 文本提取的额外参数
loader = PyPDFLoader(
    file_path="./P3_LangChainRAG开发/data/pdf2.pdf",
    mode="single",        # 合并所有页面为一个文档
    password="itheima"     # PDF 密码
)

# 使用惰性加载（lazy_load）
# 特点：返回生成器，每次只加载一个文档，适用于大文件，节省内存
i = 0
for doc in loader.lazy_load():
    i += 1
    print(doc)
    print("="*20, i)

"""
PyPDFLoader 总结

1. 核心功能：
   - 从 PDF 文件中提取文本内容
   - 支持加密 PDF 文件的处理
   - 提供两种加载模式（page 和 single）
   - 支持惰性加载，适合处理大文件

2. 加载方法：
   - lazy_load(): 返回生成器，按需加载文档，节省内存
   - load(): 一次性加载所有文档，返回文档列表

3. 适用场景：
   - RAG 系统：加载 PDF 文档并分割为片段
   - 文档分析：提取 PDF 中的文本进行分析
   - 内容提取：从 PDF 中提取特定信息
   - 批量处理：处理多个 PDF 文件

4. 最佳实践：
   - 对于大 PDF 文件，使用 lazy_load() 方法
   - 对于需要按页面处理的场景，使用 mode="page"
   - 对于需要整体分析的场景，使用 mode="single"
   - 处理加密 PDF 时，确保提供正确的密码

5. 注意事项：
   - 某些复杂布局的 PDF 可能会导致文本提取不准确
   - 大文件可能需要较长的处理时间
   - 密码错误会导致加载失败
"""

