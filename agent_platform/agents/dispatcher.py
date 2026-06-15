"""调度器：将子任务分发给对应的 Skill 或 Agent。"""

from typing import Any, Dict

from agent_platform.agents.base import BaseAgent
from agent_platform.schemas import AgentResult, SubTask, TaskStatus
from agent_platform.skills.registry import get_skill


class DispatcherAgent(BaseAgent):
    """子任务调度器。"""

    def __init__(self, evidence_chain=None, llm=None):
        super().__init__(name="dispatcher", evidence_chain=evidence_chain, llm=llm)

    def run(self, input_data: Dict[str, Any]) -> AgentResult:
        subtask = SubTask(**input_data.get("subtask", {}))
        task_context = input_data.get("context", {})

        subtask.status = TaskStatus.IN_PROGRESS

        # 根据 assigned_to 选择 Skill
        try:
            skill = get_skill(subtask.assigned_to)
            skill_input = {"expression": subtask.description} if "math" in subtask.assigned_to else {"topic": subtask.description}
            skill_result = skill.execute(skill_input, context=task_context)

            subtask.status = TaskStatus.COMPLETED if skill_result.success else TaskStatus.FAILED
            subtask.result = skill_result.output

            self._record(
                actor_name=self.name,
                input_data=input_data,
                output_data=subtask.model_dump(),
                reasoning=f"将子任务分配给 {subtask.assigned_to}",
            )

            return AgentResult(
                success=skill_result.success,
                output=subtask.model_dump(),
                message=f"子任务 {subtask.name} 已由 {subtask.assigned_to} 处理完成",
            )
        except KeyError as e:
            subtask.status = TaskStatus.FAILED
            return AgentResult(
                success=False,
                output=subtask.model_dump(),
                message=str(e),
            )
