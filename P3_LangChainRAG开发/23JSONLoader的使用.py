from langchain_community.document_loaders import JSONLoader

"""
JSONLoader 使用技巧扩展

JSONLoader 支持三种类型的 JSON 文件：
1. 单个 JSON 对象文件 (stu.json)
2. JSON 数组文件 (stus.json)
3. JSON Lines 文件 (stu_json_lines.json)

jq_schema 参数用于指定要提取的数据路径
"""

# 示例 1: 处理 JSON Lines 文件（每行一个 JSON 对象）
print("=== 示例 1: 处理 JSON Lines 文件 ===")
loader1 = JSONLoader(
    file_path="./P3_LangChainRAG开发/data/stu_json_lines.json",
    jq_schema=".name",  # 提取每个对象的 name 字段
    text_content=False,     # 告知JSONLoader 抽取的内容不是字符串
    json_lines=True         # 告知JSONLoader 这是一个JSONLines文件
)
documents1 = loader1.load()
print("提取 name 字段:", documents1)

# 示例 2: 处理单个 JSON 对象文件
print("\n=== 示例 2: 处理单个 JSON 对象文件 ===")
loader2 = JSONLoader(
    file_path="./P3_LangChainRAG开发/data/stu.json",
    jq_schema=".",  # 提取整个对象
    text_content=False
)
documents2 = loader2.load()
print("提取整个对象:", documents2)

# 示例 3: 提取单个 JSON 对象的嵌套字段
print("\n=== 示例 3: 提取单个 JSON 对象的嵌套字段 ===")
loader3 = JSONLoader(
    file_path="./P3_LangChainRAG开发/data/stu.json",
    jq_schema=".other.addr",  # 提取嵌套的 addr 字段
    text_content=False
)
documents3 = loader3.load()
print("提取嵌套的 addr 字段:", documents3)

# 示例 4: 提取单个 JSON 对象的数组字段
print("\n=== 示例 4: 提取单个 JSON 对象的数组字段 ===")
loader4 = JSONLoader(
    file_path="./P3_LangChainRAG开发/data/stu.json",
    jq_schema=".hobby",  # 提取 hobby 数组
    text_content=False
)
documents4 = loader4.load()
print("提取 hobby 数组:", documents4)

# 示例 5: 处理 JSON 数组文件
print("\n=== 示例 5: 处理 JSON 数组文件 ===")
loader5 = JSONLoader(
    file_path="./P3_LangChainRAG开发/data/stus.json",
    jq_schema=".[]",  # 提取数组中的每个元素
    text_content=False
)
documents5 = loader5.load()
print("提取数组中的每个元素:", documents5)

# 示例 6: 提取 JSON 数组中每个对象的特定字段
print("\n=== 示例 6: 提取 JSON 数组中每个对象的特定字段 ===")
loader6 = JSONLoader(
    file_path="./P3_LangChainRAG开发/data/stus.json",
    jq_schema=".[] | {name: .name, age: .age}",  # 提取每个对象的 name 和 age 字段
    text_content=False
)
documents6 = loader6.load()
print("提取每个对象的 name 和 age 字段:", documents6)

# 示例 7: 提取 JSON 数组中满足条件的对象
print("\n=== 示例 7: 提取 JSON 数组中满足条件的对象 ===")
loader7 = JSONLoader(
    file_path="./P3_LangChainRAG开发/data/stus.json",
    jq_schema=".[] | select(.age == 11)",  # 提取 age 为 11 的对象
    text_content=False
)
documents7 = loader7.load()
print("提取 age 为 11 的对象:", documents7)

# 示例 8: 将提取的内容作为文本处理（提取特定字符串字段）
print("\n=== 示例 8: 将提取的内容作为文本处理 ===")
loader8 = JSONLoader(
    file_path="./P3_LangChainRAG开发/data/stu.json",
    jq_schema=".name",  # 提取 name 字段（字符串）
    text_content=True  # 将提取的内容作为文本处理
)
documents8 = loader8.load()
print("将提取的内容作为文本处理:", documents8)
print("文本内容:", documents8[0].page_content)
