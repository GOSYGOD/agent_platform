"""Skill 抽象基类。Skill 是可复用的 Agent 能力模板。"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List

from pydantic import BaseModel

from agent_platform.schemas import AgentResult


class SkillProfile(BaseModel):
    """Skill 配置档案。"""

    name: str
    description: str
    goal_template: str
    output_format: str
    required_tools: List[str] = []
    system_prompt: str = ""


class BaseSkill(ABC):
    """Skill 抽象基类。"""

    profile: SkillProfile

    def __init__(self, profile: SkillProfile):
        self.profile = profile

    @abstractmethod
    def execute(self, input_data: Dict[str, Any], context: Dict[str, Any] = None) -> AgentResult:
        """执行 Skill。"""
        pass

    def get_prompt(self, input_data: Dict[str, Any]) -> str:
        """渲染提示词。"""
        return self.profile.system_prompt.format(**input_data)
