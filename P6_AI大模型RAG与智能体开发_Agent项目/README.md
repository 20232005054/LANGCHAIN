# 智扫通机器人智能客服系统

基于 LangChain Agent + RAG 的扫地机器人智能客服系统，支持 ReAct 推理、多工具调用、动态提示词切换、个性化使用报告生成。

---

## 📋 项目简介

本项目是一个**生产级 Agent 应用**，实现了：

- **ReAct Agent**：思考 → 行动 → 观察 → 再思考的自主推理流程
- **RAG 知识检索**：从向量库检索扫地机器人专业知识
- **多工具调用**：天气查询、用户定位、外部数据获取等 7 个工具
- **动态提示词切换**：根据场景自动切换主客服/报告生成提示词
- **中间件机制**：工具监控、日志记录、上下文注入
- **流式输出**：实时展示 Agent 思考过程

---

## 🏗️ 项目架构

```
P6_AI大模型RAG与智能体开发_Agent项目/
├── app.py                          # Streamlit Web 主入口
├── agent/                          # Agent 模块
│   ├── react_agent.py              # ReAct Agent 核心实现
│   └── tools/
│       ├── agent_tools.py          # 7 个工具函数定义
│       └── middleware.py           # 中间件（监控、日志、提示词切换）
├── rag/                            # RAG 模块
│   ├── rag_service.py              # RAG 总结服务
│   └── vector_store.py             # 向量存储服务
├── model/                          # 模型工厂
│   └── factory.py                  # 统一模型实例化（Chat + Embedding）
├── config/                         # 配置文件（YAML）
│   ├── agent.yml                   # Agent 配置
│   ├── rag.yml                     # RAG 模型配置
│   ├── chroma.yml                  # 向量库配置
│   └── prompts.yml                 # 提示词路径配置
├── prompts/                        # 提示词模板
│   ├── main_prompt.txt             # 主客服提示词
│   ├── report_prompt.txt           # 报告生成提示词
│   └── rag_summarize.txt           # RAG 总结提示词
├── data/                           # 知识库文档
│   ├── 扫地机器人100问.pdf
│   ├── 故障排除.txt
│   ├── 维护保养.txt
│   ├── 选购指南.txt
│   └── external/
│       └── records.csv             # 用户使用记录（外部数据）
├── utils/                          # 工具类
│   ├── config_handler.py           # YAML 配置加载
│   ├── prompt_loader.py            # 提示词加载
│   ├── logger_handler.py           # 日志管理
│   ├── file_handler.py             # 文件处理
│   └── path_tool.py                # 路径工具
├── chroma_db/                      # 向量数据库存储
├── logs/                           # 日志文件
└── md5.text                        # MD5 去重记录

```

---

## 🚀 快速开始

### 1. 环境准备

确保已安装 Python 3.8+ 和虚拟环境：

```bash
# 激活虚拟环境
venv\Scripts\activate

# 安装依赖
pip install streamlit langchain langchain-chroma langchain-community dashscope chromadb pyyaml pypdf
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

### 3. 启动服务

```bash
# 方式一：使用 streamlit 命令
streamlit run P6_AI大模型RAG与智能体开发_Agent项目/app.py

# 方式二：使用虚拟环境完整路径
venv/Scripts/streamlit run P6_AI大模型RAG与智能体开发_Agent项目/app.py
```

访问 `http://localhost:8501` 开始使用。

---

## 💡 功能演示

### 场景 1：知识问答（RAG）

**用户提问**：
```
小户型适合哪些扫地机器人？
```

**Agent 执行流程**：
```
思考：用户询问小户型适配问题，需要从知识库检索专业建议
行动：调用 rag_summarize("小户型扫地机器人推荐")
观察：获取到专业资料...
回答：小户型建议选择紧凑型扫地机器人，推荐以下型号...
```

---

### 场景 2：天气适配查询

**用户提问**：
```
今天适合用扫地机器人吗？
```

**Agent 执行流程**：
```
思考：需要获取用户所在城市和天气信息
行动：调用 get_user_location()
观察：用户位于深圳
行动：调用 get_weather("深圳")
观察：深圳晴天，湿度50%，降雨概率低
思考：需要检索天气对机器人使用的影响
行动：调用 rag_summarize("天气湿度对扫地机器人的影响")
观察：获取专业建议...
回答：今天深圳天气晴朗，湿度适中，非常适合使用扫地机器人...
```

---

### 场景 3：个性化使用报告生成

**用户提问**：
```
生成我的6月使用报告
```

**Agent 执行流程**：
```
思考：用户需要生成报告，需先调用 fill_context_for_report 触发提示词切换
行动：调用 fill_context_for_report()
观察：上下文已注入，提示词已切换为报告生成模式
行动：调用 get_user_id()
观察：用户ID为1005
行动：调用 fetch_external_data("1005", "2025-06")
观察：获取到用户6月使用记录...
行动：调用 rag_summarize("扫地机器人保养建议")
观察：获取保养知识...
回答：生成 Markdown 格式的使用报告...
```

**报告示例**：
```markdown
# 黑马程序员扫地机器人使用情况报告与保养建议

## 使用概况
- 用户ID：1005
- 统计月份：2025年6月
- 清洁效率：92%
- 耗材状态：滤网需更换

## 使用建议
1. 建议每周清理尘盒...
2. 滤网已使用3个月，建议更换...
```

---

## ⚙️ 核心技术

### 1. ReAct Agent 推理模式

```python
# agent/react_agent.py
agent = create_agent(
    model=chat_model,
    system_prompt=load_system_prompts(),  # 动态加载提示词
    tools=[...],                          # 7个工具
    middleware=[...]                      # 3个中间件
)
```

**ReAct 流程**：
```
用户提问
    ↓
思考（Thought）：分析需要什么信息
    ↓
行动（Action）：调用工具获取信息
    ↓
观察（Observation）：查看工具返回结果
    ↓
再思考：判断信息是否足够
    ├─ 足够 → 生成最终回答
    └─ 不足 → 继续调用工具（最多5次）
```

---

### 2. 动态提示词切换

通过中间件实现场景感知的提示词切换：

```python
# agent/tools/middleware.py
@dynamic_prompt
def report_prompt_switch(request: ModelRequest):
    is_report = request.runtime.context.get("report", False)
    if is_report:
        return load_report_prompts()  # 报告生成提示词
    return load_system_prompts()      # 主客服提示词
```

**切换触发**：
```
用户提问"生成报告"
    ↓
Agent 调用 fill_context_for_report()
    ↓
中间件监听到该工具调用
    ↓
设置 context["report"] = True
    ↓
下次模型调用时，dynamic_prompt 检测到 report=True
    ↓
自动切换为 report_prompt.txt
```

---

### 3. 7 个工具函数

| 工具名 | 功能 | 入参 | 出参 |
|--------|------|------|------|
| `rag_summarize` | 从向量库检索知识 | query: str | 专业资料（str） |
| `get_weather` | 查询城市天气 | city: str | 天气信息（str） |
| `get_user_location` | 获取用户城市 | 无 | 城市名（str） |
| `get_user_id` | 获取用户ID | 无 | 用户ID（str） |
| `get_current_month` | 获取当前月份 | 无 | 月份（YYYY-MM） |
| `fetch_external_data` | 查询用户使用记录 | user_id, month | 使用记录（dict） |
| `fill_context_for_report` | 触发提示词切换 | 无 | 无 |

---

### 4. 中间件机制

```python
# 3 个中间件
middleware=[
    monitor_tool,           # 工具调用监控 + 上下文注入
    log_before_model,       # 模型调用前日志
    report_prompt_switch    # 动态提示词切换
]
```

**执行顺序**：
```
用户提问
    ↓
log_before_model（记录消息数）
    ↓
report_prompt_switch（选择提示词）
    ↓
模型生成 → 决定调用工具
    ↓
monitor_tool（监控工具调用 + 注入上下文）
    ↓
工具执行 → 返回结果
    ↓
log_before_model（再次调用模型）
    ↓
生成最终回答
```

---

## 📊 配置说明

### config/rag.yml

```yaml
chat_model_name: qwen3-max              # 对话模型
embedding_model_name: text-embedding-v4 # 向量化模型
```

### config/agent.yml

```yaml
external_data_path: data/external/records.csv  # 外部数据路径
```

### config/chroma.yml

```yaml
collection_name: robot_knowledge
persist_directory: ./chroma_db
chunk_size: 1000
chunk_overlap: 100
```

---

## 🔧 开发说明

### 测试 Agent（不启动 Web）

```bash
python P6_AI大模型RAG与智能体开发_Agent项目/agent/react_agent.py
```

### 查看日志

```bash
# 日志文件按日期自动生成
tail -f logs/agent_20260507.log
```

### 添加新工具

1. 在 `agent/tools/agent_tools.py` 中定义工具函数：

```python
@tool(description="工具描述")
def my_new_tool(param: str) -> str:
    return "result"
```

2. 在 `agent/react_agent.py` 中注册工具：

```python
tools=[..., my_new_tool]
```

3. 在 `prompts/main_prompt.txt` 中添加工具说明。

---

## 🐛 常见问题

### 1. 启动报错：`missing ScriptRunContext`

**原因**：使用了 `python app.py` 而不是 `streamlit run`

**解决**：
```bash
streamlit run P6_AI大模型RAG与智能体开发_Agent项目/app.py
```

### 2. 工具调用失败

**原因**：提示词中工具描述与实际定义不一致

**解决**：检查 `prompts/main_prompt.txt` 和 `agent/tools/agent_tools.py` 的一致性

### 3. 向量库检索不到内容

**原因**：`chroma_db/` 为空或未初始化

**解决**：运行向量库初始化脚本（需要先实现文档上传功能）

### 4. 提示词切换不生效

**原因**：`fill_context_for_report` 未被调用

**解决**：检查 Agent 是否正确识别报告生成意图，查看日志确认工具调用链

---

## 📦 依赖清单

```
streamlit>=1.56.0
langchain>=1.2.17
langchain-chroma>=1.1.0
langchain-community>=0.4.1
dashscope>=1.25.0
chromadb>=1.5.5
pyyaml>=6.0.0
pypdf>=6.8.0
```

---

## 🎯 项目亮点

1. **生产级架构**：模块化设计，配置与代码分离
2. **动态提示词**：根据场景自动切换，无需硬编码
3. **中间件扩展**：易于添加日志、监控、权限控制
4. **ReAct 推理**：透明的思考过程，可解释性强
5. **流式输出**：实时展示 Agent 工作状态
6. **工具可组合**：7 个工具可灵活组合应对复杂场景

---

## 📄 许可证

本项目仅供学习交流使用。

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

## 📧 联系方式

如有问题，请通过 Issue 反馈。
