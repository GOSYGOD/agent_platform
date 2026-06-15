"""数学处理 Skill 示例。"""

from typing import Any, Dict

from agent_platform.schemas import AgentResult
from agent_platform.skills.base import BaseSkill, SkillProfile
from agent_platform.tools.registry import get_tool


class MathSkill(BaseSkill):
    """数学专家 Skill，调用 calculator 工具完成计算。"""

    def __init__(self):
        profile = SkillProfile(
            name="math_expert",
            description="解决数学问题的专家",
            goal_template="计算并解释数学表达式：{expression}",
            output_format='{"result": number, "explanation": string}',
            required_tools=["calculator"],
            system_prompt="你是一个数学专家。请使用 calculator 工具计算表达式 {expression}，并给出解释。",
        )
        super().__init__(profile)

    def execute(self, input_data: Dict[str, Any], context: Dict[str, Any] = None) -> AgentResult:
        expression = input_data.get("expression", "")
        tool = get_tool("calculator")
        output = tool(expression=expression)

        if output.success:
            return AgentResult(
                success=True,
                output={
                    "expression": output.data["expression"],
                    "result": output.data["result"],
                },
                message=f"计算结果：{output.data['result']}",
            )
        return AgentResult(success=False, output={}, message=f"计算失败：{output.error}")
