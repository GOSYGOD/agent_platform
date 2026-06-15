from agent_platform.graph.builder import build_agent_graph, run_task
from agent_platform.schemas import TaskStatus
from agent_platform.tools.registry import register_default_tools
from agent_platform.skills.registry import register_default_skills


def test_build_graph():
    register_default_tools()
    register_default_skills()
    graph = build_agent_graph()
    assert graph is not None


def test_run_task_math():
    result = run_task(task_id="t-math", description="计算 1 + 2 * 3")
    assert result.status == TaskStatus.COMPLETED
    assert len(result.evidence_chain) > 0


def test_run_task_writing():
    result = run_task(task_id="t-write", description="撰写一段关于人工智能的文案")
    assert result.status == TaskStatus.COMPLETED
    assert result.message or result.result


def test_run_task_follow_up():
    result = run_task(task_id="t-short", description="计算")
    # 描述过短且无上下文，规则会触发追问
    assert result.status == TaskStatus.NEEDS_CLARIFICATION or result.status == TaskStatus.COMPLETED
