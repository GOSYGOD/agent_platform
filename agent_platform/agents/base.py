"""Agent 抽象基类。"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

from agent_platform.evidence_chain import EvidenceChain
from agent_platform.schemas import AgentResult


class BaseAgent(ABC):
    """Agent 抽象基类。"""

    def __init__(self, name: str, evidence_chain: Optional[EvidenceChain] = None, llm=None):
        self.name = name
        self.evidence_chain = evidence_chain if evidence_chain is not None else EvidenceChain(task_id=f"agent-{name}")
        self.llm = llm

    @abstractmethod
    def run(self, input_data: Dict[str, Any]) -> AgentResult:
        """执行 Agent 逻辑。"""
        pass

    def _record(
        self,
        actor_name: str,
        input_data: Dict[str, Any],
        output_data: Dict[str, Any],
        reasoning: Optional[str] = None,
    ) -> None:
        """记录证据。"""
        self.evidence_chain.record(
            actor_type="agent",
            actor_name=actor_name,
            input_data=input_data,
            output_data=output_data,
            reasoning=reasoning,
        )
