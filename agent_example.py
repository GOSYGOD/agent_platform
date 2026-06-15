"""最小 Agent 示例，使用 FakeListLLM 避免依赖真实 API Key。"""

from langchain_community.llms.fake import FakeListLLM
from langchain_core.prompts import PromptTemplate


def run_agent_demo(query: str = "你好") -> str:
    """运行一个最小 LLM Chain，返回响应。"""
    responses = ["这是一个模拟的 Agent 回复。", "Hello from the agent environment!"]
    llm = FakeListLLM(responses=responses)

    template = "用户说: {input}\nAgent 回复:"
    prompt = PromptTemplate.from_template(template)

    # 使用 LCEL 构建简单链
    chain = prompt | llm
    return chain.invoke({"input": query})


if __name__ == "__main__":
    print(run_agent_demo())
