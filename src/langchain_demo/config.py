"""集中管理本地环境变量的加载与校验。"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_ENV_FILE = PROJECT_ROOT / ".env"


def load_project_environment(
        env_file: Path = DEFAULT_ENV_FILE,
        *,
        override: bool = False,
) -> bool:
    """加载明确指定的环境文件，避免 Notebook 工作目录影响查找结果。"""
    return load_dotenv(dotenv_path=env_file, override=override)


def require_environment_variable(name: str) -> str:
    """读取必需环境变量；缺失时返回不含敏感信息的明确错误。"""
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"缺少环境变量 {name}，请根据 .env.example 配置项目根目录 .env")
    return value


# *之前，参数传递位置和关键字都可以
# *是分隔符。本身不接收任何值
# *之后，只能通过关键字传参
def get_deepseek_api(*, override: bool = False) -> tuple[str, str]:
    load_project_environment(override=override)  # 为true是env会覆盖os环境变量
    return (
        require_environment_variable("DEEPSEEK_API_KEY"),
        require_environment_variable("DEEPSEEK_API_BASE"),
    )


def get_opencode_api(*, override: bool = False) -> tuple[str, str]:
    load_project_environment(override=override)
    return (
        require_environment_variable("OPENCODE_API_KEY"),
        require_environment_variable("OPENCODE_API_URL"),
    )


if __name__ == '__main__':
    api_key, api_url = get_opencode_api(override=True)
    print(api_key, api_url)
