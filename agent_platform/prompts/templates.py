"""提示词模板管理。"""

from string import Template


class PromptTemplate:
    """简单提示词模板。"""

    def __init__(self, template: str):
        self.template = Template(template)

    def render(self, **kwargs) -> str:
        """渲染模板。"""
        return self.template.safe_substitute(**kwargs)


# 总控 Agent 提示词
ORCHESTRATOR_PROMPT = PromptTemplate(
    """你是一个任务总控 Agent。请理解用户任务并判断下一步动作。

用户任务：
$description

上下文：
$context

已有证据：
$evidence

请输出 JSON：
{
  "intent": "decompose | summarize | follow_up | execute",
  "reasoning": "判断理由",
  "clarification_question": "若需要追问则填写，否则为空字符串"
}
"""
)

# 任务拆解提示词
DECOMPOSER_PROMPT = PromptTemplate(
    """请将用户任务拆解为可执行的子任务。

任务目标：
$goal

请输出 JSON：
{
  "subtasks": [
    {"name": "子任务名称", "description": "子任务描述", "assigned_to": "skill_name", "required_tools": ["tool_name"]}
  ]
}
"""
)

# 汇总提示词
SYNTHESIZER_PROMPT = PromptTemplate(
    """请汇总以下子任务结果，形成最终答案。

原始任务：
$goal

子任务结果：
$subtask_results

请输出 JSON：
{
  "summary": "总结",
  "key_points": ["要点1", "要点2"],
  "recommendation": "建议"
}
"""
)

# 追问提示词
FOLLOW_UP_PROMPT = PromptTemplate(
    """用户任务信息不足，请生成一个清晰的追问问题。

任务描述：
$description

缺失信息：
$missing

请只输出一个问题字符串，不要有多余内容。
"""
)
