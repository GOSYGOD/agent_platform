"""Skill 注册与发现。"""

from agent_platform.registry import skill_registry
from agent_platform.skills.base import BaseSkill
from agent_platform.skills.math_skill import MathSkill
from agent_platform.skills.writing_skill import WritingSkill


def register_skill(skill: BaseSkill) -> None:
    """注册一个 Skill 实例。"""
    skill_registry.register(skill.profile.name, skill)


def get_skill(name: str) -> BaseSkill:
    """获取 Skill 实例。"""
    return skill_registry.get(name)


def list_skills() -> list[str]:
    """列出所有已注册技能。"""
    return skill_registry.list_keys()


def register_default_skills() -> None:
    """注册默认技能。"""
    register_skill(MathSkill())
    register_skill(WritingSkill())
