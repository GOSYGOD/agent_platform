"""LangGraph 共享状态定义。"""

from typing import Annotated, Any, Dict, List, Optional

from langgraph.graph import MessagesState
from typing_extensions import TypedDict


class AgentState(TypedDict):
    """LangGraph 工作流状态。"""

    task_id: str
    description: str
    context: Dict[str, Any]
    intent: str  # decompose | summarize | follow_up | execute
    reasoning: str
    clarification_question: str
    work_plan: Optional[Dict[str, Any]]
    subtask_results: List[Dict[str, Any]]
    final_result: Optional[Dict[str, Any]]
    evidence_chain: List[Dict[str, Any]]
    follow_up_count: int


def merge_lists(left: list, right: list) -> list:
    """合并列表（用于状态更新）。"""
    return left + right


class AgentStateWithMessages(MessagesState):
    """带消息历史的 Agent 状态（未来扩展用）。"""

    task_id: str
    description: str
