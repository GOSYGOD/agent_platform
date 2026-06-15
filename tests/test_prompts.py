from agent_platform.prompts.templates import DECOMPOSER_PROMPT, FOLLOW_UP_PROMPT, ORCHESTRATOR_PROMPT, SYNTHESIZER_PROMPT


def test_orchestrator_prompt_render():
    text = ORCHESTRATOR_PROMPT.render(description="计算 1+1", context="{}", evidence="无")
    assert "计算 1+1" in text
    assert "intent" in text


def test_decomposer_prompt_render():
    text = DECOMPOSER_PROMPT.render(goal="计算 1+1")
    assert "计算 1+1" in text


def test_synthesizer_prompt_render():
    text = SYNTHESIZER_PROMPT.render(goal="总结", subtask_results="[]")
    assert "总结" in text


def test_follow_up_prompt_render():
    text = FOLLOW_UP_PROMPT.render(description="任务", missing="缺少表达式")
    assert "缺少表达式" in text
