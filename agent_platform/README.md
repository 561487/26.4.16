# Multi-Agent Platform

一个生产级的**Multi-Agent 智能工作流平台**，支持多个 AI Agent 协作完成复杂任务。

## 🎯 项目亮点

- 🔥 **Agent 编排引擎** - 定义不同角色 Agent，可视化配置工作流
- 🔥 **Function Calling** - 完整的工具生态系统，动态 schema 生成  
- 🔥 **记忆管理** - 短期/长期记忆，向量化存储 (RAG)
- 🔥 **异步架构** - FastAPI + asyncio，高并发处理
- 🔥 **实时调试** - WebSocket 流式响应，可视化思考过程

## 📋 技术栈

| 模块 | 技术选型 |
|------|----------|
| Web 框架 | FastAPI |
| 类型校验 | Pydantic V2 |
| 向量数据库 | ChromaDB |
| 缓存 | Redis |
| HTTP 客户端 | httpx |

## 🚀 快速开始

### 安装依赖

```bash
cd agent_platform
pip install -e ".[dev]"
```

### 运行服务

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### API 文档

访问 http://localhost:8000/docs 查看交互式 API 文档。

## 📝 API 示例

### 发送消息给 Agent 系统

```bash
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "搜索 Python 最佳实践", "use_agents": true}'
```

### Python 示例

```python
import httpx

async def main():
    async with httpx.AsyncClient() as client:
        response = await client.post("http://localhost:8000/api/chat", json={
            "message": "帮我研究一下 FastAPI 的优缺点",
            "use_agents": True,
        })
        print(response.json())

```

## 🏗️ 项目结构

```
agent_platform/
├── agents/           # Agent 实现
│   ├── base_agent.py  # Agent 基类
│   ├── researcher.py  # 研究员 Agent
│   └── writer.py      # 写作 Agent
├── tools/            # 工具系统
│   ├── base.py        # Tool 基类 & Registry
│   ├── search.py      # 搜索工具
│   └── knowledge_base.py  # 知识库工具
├── memory/           # 记忆管理 (待实现)
├── orchestration/    # 工作流编排 (待实现)
├── routers/          # API 路由
├── core/             # 核心类型 & 配置
└── utils/            # 工具函数
```

## 🧪 运行测试

```bash
pytest tests/ -v --cov=.
```

## 📈 后续迭代计划

- [x] 基础架构 & Agent 核心引擎
- [ ] Function Calling 完整实现
- [ ] 记忆与上下文管理系统
- [ ] Agent 编排引擎
- [ ] 实时调试面板

## 👨‍💻 作者

Built for job hunting portfolio - demonstrating Python backend + LLM application skills.
