"""汇总器：整合子任务结果。"""

import json
from typing import Any, Dict

from agent_platform.agents.base import BaseAgent
from agent_platform.prompts.templates import SYNTHESIZER_PROMPT
from agent_platform.schemas import AgentResult


class SynthesizerAgent(BaseAgent):
    """结果汇总 Agent。"""

    def __init__(self, evidence_chain=None, llm=None):
        super().__init__(name="synthesizer", evidence_chain=evidence_chain, llm=llm)

    def run(self, input_data: Dict[str, Any]) -> AgentResult:
        goal = input_data.get("goal", "")
        subtask_results = input_data.get("subtask_results", [])

        if self.llm:
            prompt = SYNTHESIZER_PROMPT.render(
                goal=goal,
                subtask_results=json.dumps(subtask_results, ensure_ascii=False, indent=2),
            )
            raw = self.llm.invoke(prompt)
            try:
                parsed = json.loads(raw)
            except json.JSONDecodeError:
                parsed = self._extract_json(raw)
        else:
            parsed = self._rule_based_synthesize(goal, subtask_results)

        self._record(
            actor_name=self.name,
            input_data=input_data,
            output_data=parsed,
            reasoning="整合子任务结果生成最终答案",
        )

        return AgentResult(
            success=True,
            output=parsed,
            message=parsed.get("summary", "已生成汇总结果"),
        )

    def _rule_based_synthesize(self, goal: str, subtask_results: list) -> Dict[str, Any]:
        """无 LLM 时的兜底汇总。"""
        key_points = [str(r.get("result", r)) for r in subtask_results]
        return {
            "summary": f"针对「{goal}」的汇总结果。",
            "key_points": key_points,
            "recommendation": "基于以上结果，建议进一步验证关键数据。",
        }

    def _extract_json(self, text: str) -> Dict[str, Any]:
        """从文本中提取 JSON。"""
        try:
            start = text.index("{")
            end = text.rindex("}") + 1
            return json.loads(text[start:end])
        except ValueError:
            return {"summary": text, "key_points": [], "recommendation": ""}
