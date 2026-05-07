# 核心依赖：先安装工具包
# pip install langchain langchain-community numexpr

from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import Tool
from langchain_community.llms import DashScope, Ollama
from langchain.memory import ConversationBufferMemory

# ---------------------- 步骤1：选择LLM（云端/本地二选一） ----------------------
# 选项A：使用阿里云DashScope（云端）
llm = DashScope(
    model="qwen-turbo",
    api_key="你的DashScope API Key",
    temperature=0.1
)

# 选项B：使用本地Ollama（注释上面，打开下面）
# llm = Ollama(model="qwen:7b", base_url="http://localhost:11434")

# ---------------------- 步骤2：定义工具（扩展模型能力） ----------------------
# 工具1：计算器（解决模型计算不准的问题）
def calculate(expr):
    """用于执行数学计算的工具，输入合法的数学表达式"""
    try:
        return str(eval(expr))  # 简易实现，生产环境用numexpr更安全
    except Exception as e:
        return f"计算失败：{str(e)}"

# 工具2：自定义问答（示例工具）
def custom_qa(question):
    """回答关于阿里云模型和Ollama的基础问题"""
    qa_map = {
        "DashScope是什么": "阿里云的模型即服务平台，提供通义千问等大模型API",
        "Ollama是什么": "轻量级本地大模型部署工具，支持一键部署Qwen/Llama等"
    }
    return qa_map.get(question, "暂无相关答案")

# 封装工具列表
tools = [
    Tool(
        name="Calculator",
        func=calculate,
        description="用于执行数学计算，输入必须是合法的数学表达式，如'100*2+30'"
    ),
    Tool(
        name="CustomQA",
        func=custom_qa,
        description="回答关于阿里云DashScope和Ollama的基础问题"
    )
]

# ---------------------- 步骤3：配置记忆（多轮对话） ----------------------
memory = ConversationBufferMemory(
    memory_key="chat_history",  # 记忆变量名，需和Prompt对应
    return_messages=True        # 返回消息对象，适配Agent
)

# ---------------------- 步骤4：构建Prompt（智能体指令） ----------------------
prompt = ChatPromptTemplate.from_messages([
    ("system", "你是一个智能助手，能使用工具解决问题。优先用工具回答，工具无法解决时再用自身知识。"),
    MessagesPlaceholder(variable_name="chat_history"),  # 插入对话记忆
    ("user", "{input}"),                                # 用户输入
    MessagesPlaceholder(variable_name="agent_scratchpad")  # 智能体思考过程
])

# ---------------------- 步骤5：创建并运行智能体 ----------------------
# 创建工具调用型智能体
agent = create_tool_calling_agent(llm, tools, prompt)
# 启动智能体执行器（整合记忆）
agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    memory=memory,
    verbose=True  # 开启详细日志，可看到智能体的思考/调用工具过程
)

# 测试智能体（多轮对话+工具调用）
if __name__ == "__main__":
    # 第一轮：调用计算器工具
    print("===== 第一轮对话 =====")
    agent_executor.invoke({"input": "计算100*5+20的结果"})
    
    # 第二轮：调用自定义问答工具
    print("\n===== 第二轮对话 =====")
    agent_executor.invoke({"input": "DashScope是什么"})
    
    # 第三轮：利用记忆（上下文）
    print("\n===== 第三轮对话 =====")
    agent_executor.invoke({"input": "刚才的计算结果是多少？"})