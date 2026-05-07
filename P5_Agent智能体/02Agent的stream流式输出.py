"""
Agent 的流式输出
演示如何实时监控 Agent 的思考过程、工具调用和最终回答。
"""
from langchain.agents import create_agent
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.tools import tool


# ── 1. 定义工具函数 ────────────────────────────────────────────────────────────
# @tool 装饰器将普通函数转换为 LangChain 工具
# description 参数会被 Agent 用来判断何时调用该工具

@tool(description="获取股价，传入股票名称，返回字符串信息")
def get_price(name: str) -> str:
    """模拟查询股票价格"""
    return f"股票{name}的价格是20元"


@tool(description="获取股票信息，传入股票名称，返回字符串信息")
def get_info(name: str) -> str:
    """模拟查询股票基本信息"""
    return f"股票{name}，是一家A股上市公司，专注于IT职业教育。"


# ── 2. 创建 Agent ──────────────────────────────────────────────────────────────
agent = create_agent(
    model=ChatTongyi(model="qwen3-max"),        # Agent 的"大脑"
    tools=[get_price, get_info],                # 提供给 Agent 的工具箱
    system_prompt="你是一个智能助手，可以回答股票相关问题，记住请告知我思考过程，让我知道你为什么调用某个工具"
)

# ── 3. 流式执行 Agent ──────────────────────────────────────────────────────────
# stream() 方法会实时返回 Agent 执行过程中的每一步状态
# stream_mode="values" 表示返回完整的状态快照（包含所有历史消息）
#
# Agent 执行流程：
#   用户提问 → Agent 思考 → 调用工具 → 获取结果 → 继续思考 → 生成最终回答
#
# 每一步都会产生一个 chunk，包含当前的消息列表

for chunk in agent.stream(
    {"messages": [{"role": "user", "content": "传智教育股价多少，并介绍一下"}]},
    stream_mode="values"
):
    # chunk 结构：{"messages": [HumanMessage, AIMessage, ToolMessage, ...]}
    # 每次迭代，messages 列表会追加新消息
    
    # 获取最新的一条消息（列表最后一个元素）
    latest_message = chunk['messages'][-1]

    # ── 4. 打印消息内容 ────────────────────────────────────────────────────────
    # 消息类型可能是：
    #   - HumanMessage：用户输入
    #   - AIMessage：Agent 的思考或回答
    #   - ToolMessage：工具执行结果
    if latest_message.content:
        print(type(latest_message).__name__, latest_message.content)

    # ── 5. 检测工具调用 ────────────────────────────────────────────────────────
    # AIMessage 可能包含 tool_calls 属性，表示 Agent 决定调用哪些工具
    # tool_calls 是一个列表，每个元素包含：
    #   - name: 工具名称
    #   - args: 工具参数
    #   - id: 调用 ID
    try:
        if latest_message.tool_calls:
            # 提取所有被调用的工具名称
            tool_names = [tc['name'] for tc in latest_message.tool_calls]
            print(f"工具调用： {tool_names}")
    except AttributeError:
        # 某些消息类型（如 HumanMessage、ToolMessage）没有 tool_calls 属性
        pass

"""
典型输出示例：
──────────────────────────────────────────────────────────────────
HumanMessage 传智教育股价多少，并介绍一下
AIMessage 我需要先查询传智教育的股价和基本信息
工具调用： ['get_price', 'get_info']
ToolMessage 股票传智教育的价格是20元
ToolMessage 股票传智教育，是一家A股上市公司，专注于IT职业教育。
AIMessage 传智教育目前股价为20元。该公司是一家A股上市公司，主要专注于IT职业教育领域。
──────────────────────────────────────────────────────────────────

流式输出的优势：
1. 实时反馈：用户可以看到 Agent 的思考过程，不用等待最终结果
2. 调试友好：开发者可以观察每一步的工具调用和中间结果
3. 用户体验：类似 ChatGPT 的打字效果，降低等待焦虑
"""
