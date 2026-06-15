"""Tool 抽象基类与装饰器。"""

from abc import ABC, abstractmethod
from typing import Any, Dict

from pydantic import BaseModel


class ToolInput(BaseModel):
    """Tool 输入基类。"""

    pass


class ToolOutput(BaseModel):
    """Tool 输出基类。"""

    success: bool = True
    data: Dict[str, Any] = {}
    error: str = ""


class BaseTool(ABC):
    """Tool 抽象基类。"""

    name: str = ""
    description: str = ""
    input_schema: type[BaseModel] = ToolInput

    @abstractmethod
    def run(self, input_data: Dict[str, Any]) -> ToolOutput:
        """执行工具。"""
        pass

    def __call__(self, **kwargs) -> ToolOutput:
        """便捷调用方式。"""
        validated = self.input_schema(**kwargs)
        return self.run(validated.model_dump())
