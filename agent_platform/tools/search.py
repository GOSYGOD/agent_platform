"""搜索工具示例（模拟实现）。"""

from typing import Any, Dict

from pydantic import BaseModel

from agent_platform.tools.base import BaseTool, ToolOutput


class SearchInput(BaseModel):
    """搜索输入。"""

    query: str = ""
    top_k: int = 3


class SearchTool(BaseTool):
    """模拟搜索工具，用于离线测试。"""

    name = "search"
    description = "根据查询词返回模拟搜索结果。"
    input_schema = SearchInput

    # 可注入的模拟数据，便于测试
    _mock_results: Dict[str, list] = {}

    def run(self, input_data: Dict[str, Any]) -> ToolOutput:
        query = input_data.get("query", "")
        top_k = input_data.get("top_k", 3)

        results = self._mock_results.get(query, [f"Result for '{query}' #{i + 1}" for i in range(top_k)])
        return ToolOutput(success=True, data={"query": query, "results": results[:top_k]})

    @classmethod
    def register_mock(cls, query: str, results: list) -> None:
        """注册模拟搜索结果。"""
        cls._mock_results[query] = results
