# 环境与配置说明

## 固定版本

| 组件 | 版本 | 用途 |
| --- | --- | --- |
| Python | 3.12 | 当前 AI 生态兼容性较稳定的解释器版本 |
| LangChain | 1.4.0 | Agent、Middleware 和模型编排 |
| FastMCP | 4.2.11 | MCP Server 与 `langchain.mcp.MCPAdapter` |
| langchain-deepseek | 1.1.0 | `ChatDeepSeek` 专用集成 |
| langchain-openai | 1.6.2 | OpenAI API 风格的 LangChain 基础适配 |
| OpenAI SDK | 3.14.1 | 直接调用 DeepSeek 的 OpenAI 兼容接口 |
| python-dotenv | 1.2.3 | 本地 `.env` 加载 |
| ipykernel | 7.3.0 | VS Code/Jupyter Kernel |

项目使用 uv 管理环境，并在 uv 0.14.0 下完成迁移验证。uv 是独立的命令行工具，由开发者安装并升级，
不作为项目依赖写入 `pyproject.toml`。

运行依赖固定在 `pyproject.toml` 的 `[project].dependencies`，开发工具固定在
`[dependency-groups].dev`。`uv.lock` 由 uv 根据这些直接依赖解析生成，锁定全部直接和间接依赖；
升级时只需修改 `pyproject.toml`、更新 `uv.lock` 并执行完整验证。

## 配置文件职责

| 文件 | 是否提交 | 职责 |
| --- | --- | --- |
| `pyproject.toml` | 是 | 声明项目元数据、直接依赖、`dev` 依赖组和 pytest/Ruff/mypy 配置 |
| `uv.lock` | 是 | 固定完整依赖图及其哈希，保证跨机器解析一致；由 uv 生成，不手工编辑 |
| `.python-version` | 是 | 声明项目使用 Python 3.12；uv 优先匹配该版本，缺失时自动下载 |
| `.venv/` | 否 | uv 在项目根目录创建的本机虚拟环境，由 `.gitignore` 排除 |
| `.env.example` | 是 | 环境变量模板，不包含密钥 |
| `.env` | 否 | 本机真实密钥，由 `.gitignore` 排除 |

## 环境变量

```dotenv
DEEPSEEK_API_KEY=
DEEPSEEK_API_BASE=https://api.deepseek.com
```

`ChatDeepSeek` 自动读取 `DEEPSEEK_API_KEY` 和 `DEEPSEEK_API_BASE`。不要使用容易混淆的
`DEEPSEEK_BASE_URL`；如果必须使用其他变量名，应在代码中显式传入 `base_url`。

配置优先级遵循：部署平台或当前进程注入的环境变量高于本地 `.env`。因此项目加载配置时默认使用
`override=False`，避免本地文件覆盖 CI/CD、容器或生产环境注入的值。

## 首次初始化与换电脑恢复

先安装 uv（Windows 安装命令见 [README](../README.md#首次初始化)），然后：

```powershell
git clone <repository-url> langchain_demo
Set-Location langchain_demo
Copy-Item .env.example .env
.\scripts\bootstrap.ps1
uv run pytest
```

`bootstrap.ps1` 执行 `uv sync --locked`：在项目根目录创建 `.venv`，按 `uv.lock` 安装运行依赖、
`dev` 依赖组（uv 默认启用）以及当前项目，并注册 `langchain-demo` Jupyter Kernel。如果本机没有
Python 3.12，uv 会自动下载匹配的解释器。需要重新安装环境内的全部包时，可使用
`.\scripts\bootstrap.ps1 -Recreate`。

## 常用 uv 命令

在项目根目录执行，无需手动激活 `.venv`：

```powershell
uv sync --locked            # 按锁文件创建或同步 .venv，包含 dev 依赖组
uv run pytest               # 在项目环境中执行命令
uv run python               # 启动项目环境中的 Python 交互解释器
uv add <包名>               # 新增运行依赖，同时更新 pyproject.toml 与 uv.lock
uv add --dev <包名>         # 新增开发依赖到 [dependency-groups].dev
uv remove <包名>            # 移除依赖并更新锁文件
uv lock --check             # 检查 uv.lock 是否与 pyproject.toml 一致
```

如果使用 IDE，可将解释器指向 `.venv\Scripts\python.exe`；Notebook 选择 `Python 3.12 (langchain-demo)` Kernel。

## 依赖升级流程

1. 在独立分支操作，不要直接编辑 `uv.lock`。
2. 升级直接依赖：用 `uv add <包名>==<新版本>` 更新运行依赖，或用 `uv add --dev <包名>==<新版本>`
   更新开发工具；也可修改 `pyproject.toml` 中的版本约束后执行 `uv lock`。
3. 执行 `uv sync --locked` 同步环境。若只需在现有约束内升级间接依赖，先运行
   `uv lock --upgrade-package <包名>`，再同步环境；直接依赖使用 `==` 固定，仍需显式指定新版本。
4. 依次执行 `uv lock --check`、`uv run ruff format --check .`、`uv run ruff check .`、
   `uv run mypy`、`uv run pytest`。如需在线验证，显式使用测试账号和费用限额执行。
5. 检查 `pyproject.toml` 与 `uv.lock` 的差异，确认后一并提交。
