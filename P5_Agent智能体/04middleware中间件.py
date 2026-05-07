"""
Agent 中间件（Middleware）机制
中间件允许在 Agent 执行的关键节点插入自定义逻辑，用于日志记录、监控、调试、权限控制等。

中间件执行顺序：
    before_agent → before_model → wrap_model_call → after_model → 
    wrap_tool_call → before_model → wrap_model_call → after_model → after_agent
"""
from langchain.agents import create_agent, AgentState
from langchain.agents.middleware import (
    before_agent, after_agent,      # Agent 级别钩子
    before_model, after_model,      # Model 调用前后钩子
    wrap_model_call,                # Model 调用包装器
    wrap_tool_call                  # Tool 调用包装器
)
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.tools import tool
from langgraph.runtime import Runtime


# ── 1. 定义工具 ────────────────────────────────────────────────────────────────
@tool(description="查询天气，传入城市名称字符串，返回字符串天气信息")
def get_weather(city: str) -> str:
    """模拟天气查询工具"""
    return f"{city}天气：晴天"


# ── 2. 中间件类型说明 ──────────────────────────────────────────────────────────
"""
LangChain Agent 提供 6 种中间件钩子：

1. @before_agent  - Agent 开始执行前（整个流程最开始）
2. @after_agent   - Agent 执行完成后（整个流程最后）
3. @before_model  - 每次调用大模型前
4. @after_model   - 每次调用大模型后
5. @wrap_model_call  - 包装大模型调用（可以修改请求/响应）
6. @wrap_tool_call   - 包装工具调用（可以修改工具执行）

典型执行流程：
┌─────────────────────────────────────────────────────────────┐
│ before_agent（Agent 启动）                                   │
├─────────────────────────────────────────────────────────────┤
│   before_model（准备调用模型）                               │
│   wrap_model_call（模型调用中...）                           │
│   after_model（模型返回，决定调用工具）                      │
├─────────────────────────────────────────────────────────────┤
│   wrap_tool_call（执行工具：get_weather）                    │
├─────────────────────────────────────────────────────────────┤
│   before_model（再次调用模型，生成最终回答）                 │
│   wrap_model_call（模型调用中...）                           │
│   after_model（模型返回最终回答）                            │
├─────────────────────────────────────────────────────────────┤
│ after_agent（Agent 结束）                                    │
└─────────────────────────────────────────────────────────────┘
"""


# ── 3. Agent 级别中间件 ────────────────────────────────────────────────────────
@before_agent
def log_before_agent(state: AgentState, runtime: Runtime) -> None:
    """
    Agent 执行前触发（整个流程最开始）
    
    参数：
        state: AgentState - 包含当前的消息列表、配置等
        runtime: Runtime - 运行时环境对象
    """
    print(f"[before agent] Agent 启动，当前消息数：{len(state['messages'])}")


@after_agent
def log_after_agent(state: AgentState, runtime: Runtime) -> None:
    """
    Agent 执行后触发（整个流程最后）
    此时所有工具调用和模型生成都已完成
    """
    print(f"[after agent] Agent 结束，最终消息数：{len(state['messages'])}")


# ── 4. Model 调用级别中间件 ────────────────────────────────────────────────────
@before_model
def log_before_model(state: AgentState, runtime: Runtime) -> None:
    """
    每次调用大模型前触发
    注意：一次 Agent 执行可能多次调用模型（思考 → 工具 → 再思考）
    """
    print(f"[before_model] 准备调用模型，当前消息数：{len(state['messages'])}")


@after_model
def log_after_model(state: AgentState, runtime: Runtime) -> None:
    """
    每次大模型返回后触发
    可以在这里检查模型是否决定调用工具
    """
    print(f"[after_model] 模型调用完成，当前消息数：{len(state['messages'])}")


# ── 5. Model 调用包装器 ────────────────────────────────────────────────────────
@wrap_model_call
def model_call_hook(request, handler):
    """
    包装大模型调用，可以：
    - 修改请求参数（如添加额外的 system prompt）
    - 记录请求/响应日志
    - 实现重试逻辑
    - 计算调用耗时
    
    参数：
        request: 模型请求对象
        handler: 原始的模型调用函数
    
    返回：
        必须调用 handler(request) 并返回结果
    """
    print("[wrap_model_call] 模型调用中...")
    # 这里可以修改 request 或添加额外逻辑
    response = handler(request)  # 执行实际的模型调用
    # 这里可以处理 response
    return response


# ── 6. Tool 调用包装器 ─────────────────────────────────────────────────────────
@wrap_tool_call
def monitor_tool(request, handler):
    """
    包装工具调用，可以：
    - 记录工具调用日志
    - 验证工具参数
    - 实现权限控制
    - 缓存工具结果
    - 模拟工具执行（测试用）
    
    参数：
        request: 工具调用请求对象
            - request.tool_call['name']: 工具名称
            - request.tool_call['args']: 工具参数字典
            - request.tool_call['id']: 调用 ID
        handler: 原始的工具执行函数
    
    返回：
        必须调用 handler(request) 并返回结果
    """
    print(f"[wrap_tool_call] 工具执行：{request.tool_call['name']}")
    print(f"[wrap_tool_call] 传入参数：{request.tool_call['args']}")
    
    # 这里可以添加权限检查、参数验证等
    # if not has_permission(request.tool_call['name']):
    #     raise PermissionError("无权限调用该工具")
    
    result = handler(request)  # 执行实际的工具调用
    
    # 这里可以记录结果、缓存等
    # print(f"[wrap_tool_call] 工具返回：{result}")
    
    return result


# ── 7. 创建带中间件的 Agent ────────────────────────────────────────────────────
agent = create_agent(
    model=ChatTongyi(model="qwen3-max"),
    tools=[get_weather],
    # 中间件列表：按顺序注册所有中间件
    middleware=[
        log_before_agent,   # Agent 启动前
        log_after_agent,    # Agent 结束后
        log_before_model,   # 模型调用前
        log_after_model,    # 模型调用后
        model_call_hook,    # 模型调用包装
        monitor_tool        # 工具调用包装
    ]
)

# ── 8. 执行 Agent ──────────────────────────────────────────────────────────────
res = agent.invoke({
    "messages": [
        {"role": "user", "content": "深圳今天的天气如何呀，如何穿衣"}
    ]
})

print("\n" + "="*60)
print("最终结果：")
print("="*60)
for msg in res['messages']:
    print(f"{type(msg).__name__}: {msg.content}")

"""
典型输出示例：
──────────────────────────────────────────────────────────────────
[before agent] Agent 启动，当前消息数：1
[before_model] 准备调用模型，当前消息数：1
[wrap_model_call] 模型调用中...
[after_model] 模型调用完成，当前消息数：2
[wrap_tool_call] 工具执行：get_weather
[wrap_tool_call] 传入参数：{'city': '深圳'}
[before_model] 准备调用模型，当前消息数：3
[wrap_model_call] 模型调用中...
[after_model] 模型调用完成，当前消息数：4
[after agent] Agent 结束，最终消息数：4
──────────────────────────────────────────────────────────────────

中间件的实际应用场景：
1. 日志记录：记录所有工具调用和模型请求
2. 性能监控：统计每个环节的耗时
3. 权限控制：在工具调用前检查用户权限
4. 成本控制：统计 token 使用量，超限时中断
5. 调试辅助：打印中间状态，方便排查问题
6. 缓存优化：对相同的工具调用返回缓存结果
7. 错误处理：捕获异常并实现重试逻辑
"""
