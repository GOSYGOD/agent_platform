"""全局配置管理。"""

from pathlib import Path


class Config:
    """脚手架运行时配置。"""

    # 项目根目录
    PROJECT_ROOT: Path = Path(__file__).resolve().parent

    # 默认 LLM 模型（测试阶段会被 FakeListLLM 覆盖）
    DEFAULT_MODEL: str = "kimi-for-coding"

    # 日志与调试
    LOG_LEVEL: str = "INFO"

    # 最大追问轮次
    MAX_FOLLOW_UP_ROUNDS: int = 3

    # 最大子任务数
    MAX_SUBTASKS: int = 10
