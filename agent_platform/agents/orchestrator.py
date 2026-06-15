"""总控 Agent：理解任务、判断下一步动作。"""

import json
from typing import Any, Dict, Optional

from agent_platform.agents.base import BaseAgent
from agent_platform.prompts.templates import ORCHESTRATOR_PROMPT
from agent_platform.schemas import AgentResult


class OrchestratorDecision(AgentResult):
    """总控 Agent 决策结果。"""

    intent: str = "execute"  # decompose | summarize | follow_up | execute
    reasoning: str = ""
    clarification_question: str = ""


class OrchestratorAgent(BaseAgent):
    """总控 Agent。"""

    def __init__(self, evidence_chain=None, llm=None):
        super().__init__(name="orchestrator", evidence_chain=evidence_chain, llm=llm)

    def run(self, input_data: Dict[str, Any]) -> OrchestratorDecision:
        description = input_data.get("description", "")
        context = input_data.get("context", {})
        evidence_summary = input_data.get("evidence_summary", "暂无")

        # 使用 LLM 进行判断
        if self.llm:
            prompt = ORCHESTRATOR_PROMPT.render(
                description=description,
                context=json.dumps(context, ensure_ascii=False),
                evidence=evidence_summary,
            )
            raw = self.llm.invoke(prompt)
            try:
                parsed = json.loads(raw)
            except json.JSONDecodeError:
                # 兜底：尝试从文本中提取 JSON
                parsed = self._extract_json(raw)
        else:
            # 无 LLM 时做简单规则判断
            parsed = self._rule_based_decision(description, context)

        decision = OrchestratorDecision(
            success=True,
            output=parsed,
            message=parsed.get("reasoning", "已做出调度决策"),
            intent=parsed.get("intent", "execute"),
            reasoning=parsed.get("reasoning", ""),
            clarification_question=parsed.get("clarification_question", ""),
        )

        self._record(
            actor_name=self.name,
            input_data=input_data,
            output_data=decision.model_dump(),
            reasoning=decision.reasoning,
        )
        return decision

    def _rule_based_decision(self, description: str, context: Dict[str, Any]) -> Dict[str, str]:
        """规则兜底：当无 LLM 时使用。"""
        if "计算" in description or "算" in description:
            return {"intent": "decompose", "reasoning": "任务涉及计算，需要拆解", "clarification_question": ""}
        if not context and len(description) < 10:
            return {"intent": "follow_up", "reasoning": "任务描述过短且缺少上下文", "clarification_question": "请提供更多背景信息。"}
        return {"intent": "execute", "reasoning": "任务描述清晰，直接执行", "clarification_question": ""}

    def _extract_json(self, text: str) -> Dict[str, str]:
        """从文本中提取 JSON。"""
        try:
            start = text.index("{")
            end = text.rindex("}") + 1
            return json.loads(text[start:end])
        except ValueError:
            return {"intent": "execute", "reasoning": "无法解析 LLM 输出", "clarification_question": ""}
