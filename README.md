# LangChain AI 项目集合

这是一个包含多个 LangChain 和 AI 大模型开发项目的代码仓库。

## 项目结构

### P2_OpenAI库
OpenAI 库的基础使用示例，包括：
- DashScope SDK 调用
- 提示词优化案例（金融文本分类、信息抽取、文本匹配）
- 流式输出
- 历史消息管理

### P3_LangChainRAG开发
LangChain RAG（检索增强生成）开发教程，包括：
- LangChain 访问阿里云通义千问和 Ollama 本地模型
- 流式输出和聊天模型
- 嵌入模型使用
- 提示词模板（通用模板、FewShot 模板）
- Chain 和 Runnable 接口
- 输出解析器
- 会话记忆（临时和长期）
- 文档加载器（CSV、JSON、PDF、Text）
- 向量存储和检索

### P4_RAG项目案例
完整的 RAG 项目实现，包括：
- 文件上传功能
- 问答系统
- 知识库管理
- 向量存储
- 聊天历史管理

### P5_Agent智能体
Agent 智能体开发示例：
- Agent 基础使用
- 流式输出
- ReAct 模式
- 中间件（Middleware）

### P6_AI大模型RAG与智能体开发_Agent项目
综合性的 Agent 项目，包括：
- ReAct Agent 实现
- 自定义工具
- 中间件
- 配置管理（YAML）
- 向量数据库集成

### AgentScope
AgentScope 相关测试和示例

## 技术栈

- Python
- LangChain
- OpenAI API
- 阿里云通义千问（DashScope）
- Ollama
- ChromaDB（向量数据库）
- Streamlit（Web 界面）

## 开始使用

1. 安装依赖：
```bash
pip install -r requirements.txt
```

2. 配置 API 密钥（根据需要）：
   - OpenAI API Key
   - 阿里云 DashScope API Key

3. 运行示例代码或启动应用

## 注意事项

- 请确保已正确配置 API 密钥
- 某些示例需要本地运行 Ollama
- 向量数据库文件已在 `.gitignore` 中排除

## 许可证

请根据实际情况添加许可证信息
