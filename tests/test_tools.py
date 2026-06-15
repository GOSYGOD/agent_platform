from agent_platform.tools.calculator import CalculatorTool
from agent_platform.tools.registry import get_tool, list_tools, register_default_tools
from agent_platform.tools.search import SearchTool


def test_calculator_success():
    tool = CalculatorTool()
    out = tool(expression="1 + 2 * 3")
    assert out.success
    assert out.data["result"] == 7


def test_calculator_invalid_char():
    tool = CalculatorTool()
    out = tool(expression="__import__('os')")
    assert not out.success


def test_search_mock():
    tool = SearchTool()
    SearchTool.register_mock("hello", ["hello world", "hello python"])
    out = tool(query="hello", top_k=2)
    assert out.success
    assert out.data["results"] == ["hello world", "hello python"]


def test_tool_registry():
    register_default_tools()
    assert "calculator" in list_tools()
    assert "search" in list_tools()
    calc = get_tool("calculator")
    assert isinstance(calc, CalculatorTool)
