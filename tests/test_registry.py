import pytest

from agent_platform.registry import Registry


def test_register_and_get():
    reg = Registry("test")
    reg.register("foo", 123)
    assert reg.get("foo") == 123


def test_get_missing_raises():
    reg = Registry("test")
    with pytest.raises(KeyError):
        reg.get("missing")


def test_list_keys():
    reg = Registry("test")
    reg.register("a", 1)
    reg.register("b", 2)
    assert set(reg.list_keys()) == {"a", "b"}
