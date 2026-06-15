"""计算工具示例。"""

import operator
from typing import Any, Dict

from pydantic import BaseModel

from agent_platform.tools.base import BaseTool, ToolOutput


class CalculatorInput(BaseModel):
    """计算器输入。"""

    expression: str = ""


class CalculatorTool(BaseTool):
    """支持四则运算的计算器工具。"""

    name = "calculator"
    description = "执行基础数学表达式计算，支持 + - * / 和括号。"
    input_schema = CalculatorInput

    def run(self, input_data: Dict[str, Any]) -> ToolOutput:
        expression = input_data.get("expression", "")
        try:
            # 安全求值：仅允许数字和四则运算符
            allowed_chars = set("0123456789+-*/(). ")
            if not all(c in allowed_chars for c in expression):
                return ToolOutput(success=False, error=f"非法字符: {expression}")
            result = eval(expression, {"__builtins__": {}}, operator.__dict__)
            return ToolOutput(success=True, data={"expression": expression, "result": result})
        except Exception as e:
            return ToolOutput(success=False, error=str(e))
