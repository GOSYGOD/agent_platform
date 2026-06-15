import json

from langchain_community.llms.fake import FakeListLLM

from agent_platform.agents.decomposer import DecomposerAgent
from agent_platform.agents.dispatcher import DispatcherAgent
from agent_platform.agents.follow_up import FollowUpAgent
from agent_platform.agents.orchestrator import OrchestratorAgent
from agent_platform.agents.synthesizer import SynthesizerAgent
from agent_platform.skills.registry import register_default_skills
from agent_platform.tools.registry import register_default_tools


def test_orchestrator_rule_based():
    agent = OrchestratorAgent()
    result = agent.run({"description": "计算 1+1", "context": {}})
    assert result.success
    assert result.intent == "decompose"


def test_orchestrator_with_llm():
    llm = FakeListLLM(responses=[json.dumps({"intent": "execute", "reasoning": "直接执行", "clarification_question": ""})])
    agent = OrchestratorAgent(llm=llm)
    result = agent.run({"description": "测试", "context": {}})
    assert result.intent == "execute"


def test_decomposer_rule_based():
    agent = DecomposerAgent()
    result = agent.run({"goal": "计算 1+1", "task_id": "t1"})
    assert result.success
    assert len(result.output["subtasks"]) == 2


def test_decomposer_with_llm():
    llm = FakeListLLM(responses=[json.dumps({"subtasks": [{"name": "n1", "description": "d1", "assigned_to": "math_expert", "required_tools": ["calculator"]}]})])
    agent = DecomposerAgent(llm=llm)
    result = agent.run({"goal": "算 2+2", "task_id": "t2"})
    assert result.success
    assert result.output["subtasks"][0]["assigned_to"] == "math_expert"


def test_dispatcher_math():
    register_default_tools()
    register_default_skills()
    agent = DispatcherAgent()
    subtask = {
        "subtask_id": "t1-0",
        "name": "计算",
        "description": "1 + 2",
        "assigned_to": "math_expert",
        "required_tools": ["calculator"],
    }
    result = agent.run({"subtask": subtask, "context": {}})
    assert result.success
    assert result.output["result"]["result"] == 3


def test_synthesizer_rule_based():
    agent = SynthesizerAgent()
    result = agent.run({"goal": "总结", "subtask_results": [{"result": 42}]})
    assert result.success
    assert "42" in result.output["key_points"][0]


def test_follow_up_rule_based():
    agent = FollowUpAgent()
    result = agent.run({"description": "计算", "missing": "表达式"})
    assert result.success
    assert "表达式" in result.output["question"]
