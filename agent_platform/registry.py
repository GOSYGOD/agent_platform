"""统一的 Agent / Tool / Skill 注册表。"""

from typing import Any, Dict, Generic, Type, TypeVar

T = TypeVar("T")


class Registry(Generic[T]):
    """通用注册表。"""

    def __init__(self, name: str):
        self.name = name
        self._items: Dict[str, T] = {}

    def register(self, key: str, item: T) -> None:
        """注册一个条目。"""
        self._items[key] = item

    def get(self, key: str) -> T:
        """获取条目。"""
        if key not in self._items:
            raise KeyError(f"{self.name} '{key}' not found. Available: {list(self._items.keys())}")
        return self._items[key]

    def has(self, key: str) -> bool:
        """是否存在该条目。"""
        return key in self._items

    def list_keys(self) -> list[str]:
        """列出所有已注册 key。"""
        return list(self._items.keys())

    def unregister(self, key: str) -> None:
        """注销条目。"""
        self._items.pop(key, None)


# 全局注册表实例
agent_registry: Registry[Any] = Registry("agent")
tool_registry: Registry[Any] = Registry("tool")
skill_registry: Registry[Any] = Registry("skill")
