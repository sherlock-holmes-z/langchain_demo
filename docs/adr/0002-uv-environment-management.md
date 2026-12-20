---
status: accepted
---

# 使用 uv 管理项目环境

项目需要同时维护 `pyproject.toml` 中的项目依赖和 `environment.yml` 中的 Conda 依赖，两处清单容易产生版本漂移，也增加了初始化和升级成本。现改为由 uv 统一管理项目环境：`pyproject.toml` 是直接依赖、`dev` 依赖组和工具配置的唯一来源，`uv.lock` 锁定完整解析结果并随仓库提交，`.python-version` 固定 Python 3.12，uv 在项目根目录创建 `.venv`。移除 `environment.yml`，初始化脚本改用 `uv sync --locked`，不再要求安装或激活 Conda 环境。仓库继续保持独立，不在其他学习项目中共用运行环境。
