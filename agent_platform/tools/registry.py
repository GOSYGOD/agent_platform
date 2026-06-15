"""Tool 注册与发现。"""

from agent_platform.registry import tool_registry
from agent_platform.tools.base import BaseTool
from agent_platform.tools.calculator import CalculatorTool
from agent_platform.tools.search import SearchTool


def register_tool(tool: BaseTool) -> None:
    """注册一个 Tool 实例。"""
    tool_registry.register(tool.name, tool)


def get_tool(name: str) -> BaseTool:
    """获取 Tool 实例。"""
    return tool_registry.get(name)


def list_tools() -> list[str]:
    """列出所有已注册工具。"""
    return tool_registry.list_keys()


def register_default_tools() -> None:
    """注册默认工具。"""
    register_tool(CalculatorTool())
    register_tool(SearchTool())
