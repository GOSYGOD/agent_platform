"""追问生成器。"""

from typing import Any, Dict

from agent_platform.agents.base import BaseAgent
from agent_platform.prompts.templates import FOLLOW_UP_PROMPT
from agent_platform.schemas import AgentResult


class FollowUpAgent(BaseAgent):
    """追问生成 Agent。"""

    def __init__(self, evidence_chain=None, llm=None):
        super().__init__(name="follow_up", evidence_chain=evidence_chain, llm=llm)

    def run(self, input_data: Dict[str, Any]) -> AgentResult:
        description = input_data.get("description", "")
        missing = input_data.get("missing", "关键信息缺失")

        if self.llm:
            prompt = FOLLOW_UP_PROMPT.render(description=description, missing=missing)
            question = self.llm.invoke(prompt).strip()
        else:
            question = self._rule_based_question(description, missing)

        self._record(
            actor_name=self.name,
            input_data=input_data,
            output_data={"question": question},
            reasoning=f"因 {missing} 生成追问",
        )

        return AgentResult(
            success=True,
            output={"question": question},
            message=question,
        )

    def _rule_based_question(self, description: str, missing: str) -> str:
        """无 LLM 时的兜底追问。"""
        return f"为了更好地完成「{description}」，请补充以下信息：{missing}。"
