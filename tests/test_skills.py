from agent_platform.skills.math_skill import MathSkill
from agent_platform.skills.registry import get_skill, list_skills, register_default_skills
from agent_platform.skills.writing_skill import WritingSkill
from agent_platform.tools.registry import register_default_tools


def test_math_skill():
    register_default_tools()
    skill = MathSkill()
    result = skill.execute({"expression": "10 / 2"})
    assert result.success
    assert result.output["result"] == 5.0


def test_writing_skill():
    skill = WritingSkill()
    result = skill.execute({"topic": "AI Agent"})
    assert result.success
    assert "AI Agent" in result.output["content"]


def test_skill_registry():
    register_default_tools()
    register_default_skills()
    assert "math_expert" in list_skills()
    assert "writing_expert" in list_skills()
    assert isinstance(get_skill("math_expert"), MathSkill)
