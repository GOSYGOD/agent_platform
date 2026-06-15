"""结构化数据模型。所有 Agent、Tool、Skill 的输入输出均使用 Pydantic 建模。"""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    NEEDS_CLARIFICATION = "needs_clarification"


class Evidence(BaseModel):
    """单条证据记录。"""

    step_id: str = Field(..., description="步骤唯一标识")
    actor_type: str = Field(..., description="执行者类型：agent / tool / skill / system")
    actor_name: str = Field(..., description="执行者名称")
    input_data: Dict[str, Any] = Field(default_factory=dict, description="输入数据")
    output_data: Dict[str, Any] = Field(default_factory=dict, description="输出数据")
    reasoning: Optional[str] = Field(None, description="判断理由或说明")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="UTC 时间戳")


class SubTask(BaseModel):
    """子任务。"""

    subtask_id: str = Field(..., description="子任务 ID")
    name: str = Field(..., description="子任务名称")
    description: str = Field(..., description="子任务描述")
    assigned_to: str = Field(..., description="分配给哪个 Agent/Skill 处理")
    status: TaskStatus = Field(default=TaskStatus.PENDING, description="子任务状态")
    result: Optional[Dict[str, Any]] = Field(None, description="子任务执行结果")
    required_tools: List[str] = Field(default_factory=list, description="该子任务需要使用的工具")


class WorkPlan(BaseModel):
    """任务执行计划。"""

    task_id: str = Field(..., description="任务 ID")
    goal: str = Field(..., description="任务目标")
    subtasks: List[SubTask] = Field(default_factory=list, description="拆解后的子任务列表")
    needs_clarification: bool = Field(default=False, description="是否需要用户澄清")
    clarification_question: Optional[str] = Field(None, description="追问内容")


class AgentResult(BaseModel):
    """Agent 执行结果。"""

    success: bool = Field(..., description="是否成功")
    output: Dict[str, Any] = Field(default_factory=dict, description="结构化输出")
    message: str = Field(..., description="人类可读摘要")


class TaskRequest(BaseModel):
    """用户提交的任务请求。"""

    task_id: str = Field(..., description="任务唯一 ID")
    description: str = Field(..., description="用户原始任务描述")
    context: Dict[str, Any] = Field(default_factory=dict, description="额外上下文")


class TaskResult(BaseModel):
    """任务最终结果。"""

    task_id: str = Field(..., description="任务 ID")
    status: TaskStatus = Field(..., description="任务状态")
    result: Dict[str, Any] = Field(default_factory=dict, description="结构化结果")
    message: str = Field(..., description="人类可读总结")
    evidence_chain: List[Evidence] = Field(default_factory=list, description="完整证据链")
