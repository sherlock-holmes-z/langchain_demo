[CmdletBinding()]
param(
    [switch]$Recreate
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$projectRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
$environmentName = "langchain-demo"

$uv = Get-Command uv -ErrorAction SilentlyContinue
if (-not $uv) {
    throw "未找到 uv，请先安装 uv 并重新打开终端。"
}

Push-Location -LiteralPath $projectRoot
try {
    # --locked 要求现有 uv.lock 无需改动；dev 依赖组默认随项目一起安装。
    $syncArguments = @("sync", "--locked")
    if ($Recreate) {
        $syncArguments += "--reinstall"
    }

    & $uv.Source @syncArguments
    if ($LASTEXITCODE -ne 0) {
        throw "uv sync 失败"
    }

    $pythonExecutable = Join-Path $projectRoot ".venv\Scripts\python.exe"
    if (-not (Test-Path -LiteralPath $pythonExecutable)) {
        throw "项目环境 .venv 中未找到 python.exe"
    }

    & $pythonExecutable -m ipykernel install `
        --user `
        --name $environmentName `
        --display-name "Python 3.12 (langchain-demo)"
    if ($LASTEXITCODE -ne 0) {
        throw "Jupyter Kernel 注册失败"
    }
}
finally {
    Pop-Location
}

Write-Host "环境初始化完成。在项目目录执行: uv run pytest"
