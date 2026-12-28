$ErrorActionPreference = "Stop"
$root = Split-Path -Parent (Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path))
Set-Location $root
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
  Write-Host "Installing uv..."
  powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
  $env:Path = "$env:USERPROFILE\.local\bin;$env:Path"
}
Write-Host ("uv: " + (uv --version))
$pythonsOut = uv python list --only-installed 2>&1 | Out-String
if ($pythonsOut -notmatch "cpython-3.12") { uv python install 3.12 }
if (-not (Test-Path "$root\.venv")) { uv sync }
$expected = @(".napse/context", ".napse/tasks", ".napse/memory/episodes", ".napse/memory/manifests", ".napse/memory/quarantine")
foreach ($p in $expected) {
  if (-not (Test-Path "$root\$p")) { New-Item -ItemType Directory -Path "$root\$p" -Force | Out-Null }
}
if (-not (Test-Path "$root\.napse\README.md")) {
@'
# Implementation continuity cache

Rebuildable development-agent context only; not a product database or lifecycle authority.
'@ | Set-Content "$root\.napse\README.md"
}
if (-not (Test-Path "$root\.napse\context\project-state.md")) { "# Project state cache" | Set-Content "$root\.napse\context\project-state.md" }
if (-not (Test-Path "$root\.napse\context\sources.yaml")) {
@'
schema_version: 1
sources: []
'@ | Set-Content "$root\.napse\context\sources.yaml"
}
if (-not (Test-Path "$root\.napse\progress.md")) { "# Implementation handoff" | Set-Content "$root\.napse\progress.md" }
if (-not (Test-Path "$root\.napse\tasks\README.md")) { "# Local implementation notes" | Set-Content "$root\.napse\tasks\README.md" }
Write-Host "NAF SDK legacy development cache initialized."
