# Agent 应用脚手架

这是一个基于 Python + LangChain/LangGraph 的 Agent 应用脚手架，支持多类型专业 Agent 的创建与编排，包含总控 Agent 负责任务理解、流程拆解、调度、汇总与追问。

## 设计原则

- **模型做判断与表达**：LLM 负责理解、拆解、追问、汇总等需要判断和表达的环节。
- **程序做确定性处理**：调度、状态流转、Tool 调用、Skill 加载、证据链记录由 Python 代码显式控制。
- **结构化数据 + 证据链**：所有 Agent、Tool、Skill 的输入输出均为 Pydantic 模型，每一步操作留下可追溯的证据。

## 项目结构

```
agent_platform/
├── config.py               # 全局配置
├── schemas.py              # Pydantic 数据模型
├── evidence_chain.py       # 证据链追踪器
├── registry.py             # Agent / Tool / Skill 通用注册表
├── prompts/                # 提示词模板
├── tools/                  # 工具层（Calculator、Search 等）
├── skills/                 # 技能层（Math、Writing 等可复用 Agent 模板）
├── agents/                 # Agent 节点
│   ├── orchestrator.py     # 总控 Agent
│   ├── decomposer.py       # 任务拆解
│   ├── dispatcher.py       # 子任务调度
│   ├── synthesizer.py      # 结果汇总
│   └── follow_up.py        # 追问生成
└── graph/                  # LangGraph 编排
    ├── state.py
    └── builder.py

tests/                      # 单元测试
```

## 快速开始

### 1. 激活虚拟环境

```bash
source .venv/Scripts/activate
```

### 2. 运行测试

```bash
pytest tests/ -v
```

### 3. 运行一个任务

```python
from agent_platform.graph.builder import run_task

result = run_task(
    task_id="task-001",
    description="计算 1 + 2 * 3",
    context={}
)
print(result.status)
print(result.message)
print(result.evidence_chain)
```

### 4. 启动 Web 服务

```bash
uvicorn app:app --reload
```

## 核心模块说明

### Tools（工具）

位于 `agent_platform/tools/`，是 Agent 可调用的外部能力。示例：

- `CalculatorTool`：安全执行数学表达式
- `SearchTool`：模拟搜索（可注入 mock 数据）

### Skills（技能）

位于 `agent_platform/skills/`，是可复用的 Agent 能力模板。示例：

- `MathSkill`：调用 Calculator 解决数学问题
- `WritingSkill`：生成文案内容

### Agents（Agent 节点）

- **OrchestratorAgent**：理解任务，决策下一步（拆解 / 执行 / 汇总 / 追问）
- **DecomposerAgent**：将任务拆解为子任务
- **DispatcherAgent**：将子任务分发给对应 Skill
- **SynthesizerAgent**：汇总子任务结果
- **FollowUpAgent**：信息不足时生成追问

### Graph（编排）

`graph/builder.py` 使用 LangGraph 将上述节点编排为工作流：

```
orchestrator
    ├── decompose → dispatcher → synthesizer → END
    ├── execute   → dispatcher → synthesizer → END
    ├── summarize → synthesizer → END
    └── follow_up → END
```

## 扩展指南

### 添加新 Tool

1. 在 `agent_platform/tools/` 创建新文件，继承 `BaseTool`
2. 在 `agent_platform/tools/registry.py` 中注册

### 添加新 Skill

1. 在 `agent_platform/skills/` 创建新文件，继承 `BaseSkill`
2. 在 `agent_platform/skills/registry.py` 中注册

### 接入真实 LLM

在 `run_task()` 或 `build_agent_graph()` 中传入 LLM 实例：

```python
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="gpt-4")
result = run_task("task-002", "分析市场趋势", llm=llm)
```

## 测试覆盖

当前包含 37 个单元测试，覆盖：

- 环境与依赖
- Schema 与证据链
- Registry
- Tool / Skill
- Prompt 模板
- 各 Agent 节点
- LangGraph 端到端编排
