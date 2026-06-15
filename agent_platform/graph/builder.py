"""LangGraph 工作流构建器。"""

from typing import Any, Dict

from langgraph.graph import END, StateGraph

from agent_platform.agents.decomposer import DecomposerAgent
from agent_platform.agents.dispatcher import DispatcherAgent
from agent_platform.agents.follow_up import FollowUpAgent
from agent_platform.agents.orchestrator import OrchestratorAgent
from agent_platform.agents.synthesizer import SynthesizerAgent
from agent_platform.evidence_chain import EvidenceChain
from agent_platform.graph.state import AgentState
from agent_platform.schemas import TaskStatus, TaskResult
from agent_platform.skills.registry import register_default_skills
from agent_platform.tools.registry import register_default_tools


def build_agent_graph(llm=None):
    """构建 Agent 编排图。"""
    # 注册默认工具和技能
    register_default_tools()
    register_default_skills()

    # 创建共享证据链（实际运行时会按 task_id 重新创建）
    workflow = StateGraph(AgentState)

    def orchestrator_node(state: AgentState) -> Dict[str, Any]:
        evidence = EvidenceChain(state["task_id"])
        agent = OrchestratorAgent(evidence_chain=evidence, llm=llm)
        decision = agent.run({
            "description": state["description"],
            "context": state["context"],
            "evidence_summary": f"已有 {len(state.get('evidence_chain', []))} 条证据",
        })
        return {
            "intent": decision.intent,
            "reasoning": decision.reasoning,
            "clarification_question": decision.clarification_question,
            "evidence_chain": [e.model_dump() for e in evidence.get_chain()],
        }

    def decomposer_node(state: AgentState) -> Dict[str, Any]:
        evidence = EvidenceChain(state["task_id"])
        agent = DecomposerAgent(evidence_chain=evidence, llm=llm)
        result = agent.run({"goal": state["description"], "task_id": state["task_id"]})
        return {
            "work_plan": result.output,
            "evidence_chain": state.get("evidence_chain", []) + [e.model_dump() for e in evidence.get_chain()],
        }

    def dispatcher_node(state: AgentState) -> Dict[str, Any]:
        evidence = EvidenceChain(state["task_id"])
        agent = DispatcherAgent(evidence_chain=evidence, llm=llm)
        work_plan = state.get("work_plan") or {}
        subtasks = work_plan.get("subtasks", [])

        # 如果 Orchestrator 决定直接执行但没有 work_plan，生成默认子任务
        if not subtasks:
            subtasks = [{
                "subtask_id": f"{state['task_id']}-sub-0",
                "name": "直接执行",
                "description": state["description"],
                "assigned_to": "writing_expert",
                "required_tools": [],
            }]

        results = []
        for subtask in subtasks:
            result = agent.run({"subtask": subtask, "context": state["context"]})
            results.append(result.output)
        return {
            "subtask_results": results,
            "evidence_chain": state.get("evidence_chain", []) + [e.model_dump() for e in evidence.get_chain()],
        }

    def synthesizer_node(state: AgentState) -> Dict[str, Any]:
        evidence = EvidenceChain(state["task_id"])
        agent = SynthesizerAgent(evidence_chain=evidence, llm=llm)
        result = agent.run({
            "goal": state["description"],
            "subtask_results": state.get("subtask_results", []),
        })
        return {
            "final_result": result.output,
            "evidence_chain": state.get("evidence_chain", []) + [e.model_dump() for e in evidence.get_chain()],
        }

    def follow_up_node(state: AgentState) -> Dict[str, Any]:
        evidence = EvidenceChain(state["task_id"])
        agent = FollowUpAgent(evidence_chain=evidence, llm=llm)
        result = agent.run({
            "description": state["description"],
            "missing": state.get("reasoning", "关键信息"),
        })
        return {
            "clarification_question": result.output.get("question", ""),
            "follow_up_count": state.get("follow_up_count", 0) + 1,
            "evidence_chain": state.get("evidence_chain", []) + [e.model_dump() for e in evidence.get_chain()],
        }

    def router(state: AgentState) -> str:
        intent = state.get("intent", "execute")
        follow_up_count = state.get("follow_up_count", 0)
        if intent == "follow_up" and follow_up_count >= 2:
            return "synthesize"
        return intent

    workflow.add_node("orchestrator", orchestrator_node)
    workflow.add_node("decomposer", decomposer_node)
    workflow.add_node("dispatcher", dispatcher_node)
    workflow.add_node("synthesizer", synthesizer_node)
    workflow.add_node("follow_up", follow_up_node)

    workflow.set_entry_point("orchestrator")
    workflow.add_conditional_edges(
        "orchestrator",
        router,
        {
            "decompose": "decomposer",
            "execute": "dispatcher",
            "summarize": "synthesizer",
            "follow_up": "follow_up",
        },
    )
    workflow.add_edge("decomposer", "dispatcher")
    workflow.add_edge("dispatcher", "synthesizer")
    workflow.add_edge("follow_up", END)
    workflow.add_edge("synthesizer", END)

    return workflow.compile()


def run_task(task_id: str, description: str, context: Dict[str, Any] = None, llm=None) -> TaskResult:
    """运行一个完整任务。"""
    graph = build_agent_graph(llm=llm)
    state = {
        "task_id": task_id,
        "description": description,
        "context": context or {},
        "intent": "",
        "reasoning": "",
        "clarification_question": "",
        "work_plan": None,
        "subtask_results": [],
        "final_result": None,
        "evidence_chain": [],
        "follow_up_count": 0,
    }
    final_state = graph.invoke(state)

    if final_state.get("clarification_question"):
        status = TaskStatus.NEEDS_CLARIFICATION
        message = final_state["clarification_question"]
    else:
        status = TaskStatus.COMPLETED
        message = final_state.get("final_result", {}).get("summary", "任务完成")

    return TaskResult(
        task_id=task_id,
        status=status,
        result=final_state.get("final_result", {}),
        message=message,
        evidence_chain=final_state.get("evidence_chain", []),
    )
