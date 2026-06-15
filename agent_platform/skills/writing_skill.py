"""文案写作 Skill 示例。"""

from typing import Any, Dict

from agent_platform.schemas import AgentResult
from agent_platform.skills.base import BaseSkill, SkillProfile


class WritingSkill(BaseSkill):
    """文案写作专家 Skill。"""

    def __init__(self):
        profile = SkillProfile(
            name="writing_expert",
            description="撰写专业文案的专家",
            goal_template="根据主题撰写文案：{topic}",
            output_format='{"title": string, "content": string}',
            required_tools=[],
            system_prompt="你是一位文案专家。请围绕主题 '{topic}' 撰写一段简洁专业的文案。",
        )
        super().__init__(profile)

    def execute(self, input_data: Dict[str, Any], context: Dict[str, Any] = None) -> AgentResult:
        topic = input_data.get("topic", "")
        # 模拟生成结果；真实场景可接入 LLM
        content = f"关于「{topic}」的专业文案：这是一个结构化、有证据支撑的示例内容。"
        return AgentResult(
            success=True,
            output={"title": topic, "content": content},
            message=f"已生成主题「{topic}」的文案",
        )
