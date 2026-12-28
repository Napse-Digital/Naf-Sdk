# NAF SDK — bootstrap script (Windows PowerShell)
# Idempotente. Roda sem efeitos se já configurado.

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $root

# 1. uv
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Write-Host "Installing uv..."
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
    $env:Path = "$env:USERPROFILE\.local\bin;$env:Path"
}
Write-Host ("uv: " + (uv --version))

# 2. Python 3.12
$pythonsOut = uv python list --only-installed 2>&1 | Out-String
if ($pythonsOut -notmatch "cpython-3\.12") {
    Write-Host "Installing Python 3.12..."
    uv python install 3.12
}

# 3. venv + lockfile
if (-not (Test-Path "$root\.venv")) {
    uv sync
}

# 4. confirma diretórios .napse esperados
$expected = @(
    ".napse",
    ".napse/context",
    ".napse/missions",
    ".napse/tasks",
    ".napse/memory",
    ".napse/decisions",
    ".napse/evals"
)
foreach ($p in $expected) {
    if (-not (Test-Path "$root\$p")) {
        New-Item -ItemType Directory -Path "$root\$p" -Force | Out-Null
    }
}

Write-Host "NAF SDK bootstrap OK."
