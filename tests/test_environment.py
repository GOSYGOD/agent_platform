import sys
import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# 确保能导入项目根目录模块
sys.path.insert(0, str(Path(__file__).parent.parent))

from app import app
from agent_example import run_agent_demo


class TestPythonEnvironment:
    """验证 Python 虚拟环境基础能力。"""

    def test_python_runs(self):
        result = subprocess.run(
            [sys.executable, "-c", "print('hello venv')"],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        assert "hello venv" in result.stdout

    def test_venv_python_is_used(self):
        result = subprocess.run(
            [sys.executable, "-c", "import sys; print(sys.executable)"],
            capture_output=True,
            text=True,
        )
        executable = result.stdout.strip()
        assert ".venv" in executable.replace("\\", "/")


class TestWebApplication:
    """验证 FastAPI Web 应用可正常启动和响应。"""

    def test_root_endpoint(self):
        client = TestClient(app)
        response = client.get("/")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"

    def test_health_endpoint(self):
        client = TestClient(app)
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


class TestAgentFramework:
    """验证 LangChain / LangGraph 环境可用。"""

    def test_agent_chain_runs(self):
        result = run_agent_demo("测试")
        assert isinstance(result, str)
        assert len(result) > 0

    def test_langchain_importable(self):
        import langchain
        import langgraph.graph

        assert langchain.__version__ is not None
        # 验证 langgraph 核心子模块可导入
        assert langgraph.graph.StateGraph is not None


class TestEnvironmentIsolation:
    """验证虚拟环境与主机环境隔离。"""

    def test_site_packages_in_venv(self):
        result = subprocess.run(
            [sys.executable, "-c", "import site; print(site.getsitepackages())"],
            capture_output=True,
            text=True,
        )
        site_packages = result.stdout.strip()
        assert ".venv" in site_packages.replace("\\", "/")

    def test_fastapi_only_in_venv(self):
        # 验证当前解释器能导入 fastapi，且可执行路径在 venv 内
        result = subprocess.run(
            [sys.executable, "-c", "import fastapi; print(fastapi.__file__)"],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        fastapi_path = result.stdout.strip()
        assert ".venv" in fastapi_path.replace("\\", "/")
