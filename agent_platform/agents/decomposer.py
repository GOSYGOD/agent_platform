"""任务拆解器。"""

import json
import uuid
from typing import Any, Dict, List

from agent_platform.agents.base import BaseAgent
from agent_platform.prompts.templates import DECOMPOSER_PROMPT
from agent_platform.schemas import AgentResult, SubTask, WorkPlan


class DecomposerAgent(BaseAgent):
    """将任务拆解为子任务。"""

    def __init__(self, evidence_chain=None, llm=None):
        super().__init__(name="decomposer", evidence_chain=evidence_chain, llm=llm)

    def run(self, input_data: Dict[str, Any]) -> AgentResult:
        goal = input_data.get("goal", "")
        task_id = input_data.get("task_id", f"task-{uuid.uuid4().hex[:8]}")

        if self.llm:
            prompt = DECOMPOSER_PROMPT.render(goal=goal)
            raw = self.llm.invoke(prompt)
            try:
                parsed = json.loads(raw)
            except json.JSONDecodeError:
                parsed = self._extract_json(raw)
            subtasks_data = parsed.get("subtasks", [])
        else:
            subtasks_data = self._rule_based_decompose(goal)

        subtasks = [
            SubTask(
                subtask_id=f"{task_id}-sub-{i}",
                name=st.get("name", f"subtask-{i}"),
                description=st.get("description", ""),
                assigned_to=st.get("assigned_to", "writing_expert"),
                required_tools=st.get("required_tools", []),
            )
            for i, st in enumerate(subtasks_data)
        ]

        plan = WorkPlan(
            task_id=task_id,
            goal=goal,
            subtasks=subtasks,
        )

        self._record(
            actor_name=self.name,
            input_data=input_data,
            output_data=plan.model_dump(),
            reasoning=f"将任务拆解为 {len(subtasks)} 个子任务",
        )

        return AgentResult(
            success=True,
            output=plan.model_dump(),
            message=f"已拆解为 {len(subtasks)} 个子任务",
        )

    def _rule_based_decompose(self, goal: str) -> List[Dict[str, Any]]:
        """无 LLM 时的兜底拆解规则。"""
        if "计算" in goal or "算" in goal:
            return [
                {"name": "提取表达式", "description": "从任务中提取数学表达式", "assigned_to": "math_expert", "required_tools": ["calculator"]},
                {"name": "执行计算", "description": "调用计算器得到结果", "assigned_to": "math_expert", "required_tools": ["calculator"]},
            ]
        return [
            {"name": "分析需求", "description": "理解任务核心需求", "assigned_to": "writing_expert", "required_tools": []},
            {"name": "生成内容", "description": "根据需求生成专业内容", "assigned_to": "writing_expert", "required_tools": []},
        ]

    def _extract_json(self, text: str) -> Dict[str, Any]:
        """从文本中提取 JSON。"""
        try:
            start = text.index("{")
            end = text.rindex("}") + 1
            return json.loads(text[start:end])
        except ValueError:
            return {"subtasks": []}
