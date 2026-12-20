# LangChain Demo

这是一个独立的 LangChain 学习仓库。项目固定使用 Python 3.12 和 LangChain 1.4.0，实验代码先在
Notebook 中验证，可复用逻辑再沉淀到 `src/langchain_demo`，测试统一放入 `tests`。

## 环境职责

- uv：创建项目级 `.venv`，按锁文件安装、同步依赖，并通过 `uv run` 执行项目命令。
- `pyproject.toml`：声明直接运行依赖、`dev` 开发依赖组（`[dependency-groups]`）和质量工具配置。
- `uv.lock`：由 uv 生成并提交的完整依赖锁，固定直接、间接依赖及其版本。
- `.python-version`：固定项目使用的 Python 3.12，uv 在需要时可据此自动下载解释器。
- `.env`：仅保存本机密钥，不进入 Git。
- `.env.example`：记录团队需要配置的变量名称和非敏感默认值。

详细说明见 [环境与配置说明](docs/environment.md)。

## 首次初始化

需要先安装 [uv](https://docs.astral.sh/uv/getting-started/installation/)，并保证 PowerShell 中可以执行 `uv --version`。Windows 可使用：

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

重新打开终端后初始化项目：

```powershell
Set-Location langchain_demo
Copy-Item .env.example .env
.\scripts\bootstrap.ps1
```

随后在 `.env` 中填写自己的 `DEEPSEEK_API_KEY`。初始化脚本会：

1. 执行 `uv sync --locked`，按 `uv.lock` 在项目根目录创建 `.venv`（缺少 Python 3.12 时由 uv 自动下载）；
2. 安装运行依赖、`dev` 组开发工具和当前项目；
3. 注册名为 `langchain-demo` 的 Jupyter Kernel。

不需要手动激活虚拟环境。在项目目录中用 `uv run <命令>` 即可在项目环境中执行命令，uv 会按需先同步环境。

## 日常验证

```powershell
uv run ruff format --check .
uv run ruff check .
uv run mypy
uv run pytest
```

这些检查不会调用真实模型 API，也不会产生模型费用。

Notebook 选择 `Python 3.12 (langchain-demo)` Kernel；IDE 可将项目解释器指向 `.venv\Scripts\python.exe`。

## 项目结构

```text
langchain_demo/
├── docs/                       # 环境说明和重要设计决策
├── notebooks/                  # 按学习主题组织的交互式实验
├── scripts/                    # 环境初始化脚本
├── src/langchain_demo/         # 可复用的正式 Python 代码
├── tests/                      # 不依赖真实外部服务的自动化测试
├── .env.example               # 环境变量模板
├── .python-version            # Python 版本
├── pyproject.toml             # 项目元数据、依赖与工具配置
└── uv.lock                    # uv 锁文件
```

## 学习代码约定

1. Notebook 只承担探索和讲解，不存放真实密钥。
2. 成熟逻辑迁移到 `src/langchain_demo` 后补充测试。
3. 默认不提交 Notebook 执行输出，避免错误日志、机器路径和大对象污染 Git。
4. 测试默认禁止真实 API 调用；需要在线测试时必须显式执行并控制费用。
