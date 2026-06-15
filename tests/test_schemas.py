import pytest

from agent_platform.schemas import Evidence, SubTask, TaskStatus, WorkPlan


def test_evidence_creation():
    ev = Evidence(step_id="s1", actor_type="agent", actor_name="orchestrator", input_data={}, output_data={"intent": "execute"})
    assert ev.actor_name == "orchestrator"
    assert ev.output_data["intent"] == "execute"


def test_work_plan_creation():
    plan = WorkPlan(
        task_id="t1",
        goal="测试目标",
        subtasks=[SubTask(subtask_id="t1-0", name="子任务", description="描述", assigned_to="math_expert")],
    )
    assert plan.task_id == "t1"
    assert len(plan.subtasks) == 1
    assert plan.subtasks[0].assigned_to == "math_expert"
