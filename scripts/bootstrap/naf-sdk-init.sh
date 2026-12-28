#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$root"
if ! command -v uv >/dev/null 2>&1; then
  echo "Installing uv..."
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
fi
echo "uv: $(uv --version)"
if ! uv python list --only-installed 2>&1 | grep -q "cpython-3.12"; then
  echo "Installing Python 3.12..."
  uv python install 3.12
fi
if [ ! -d "$root/.venv" ]; then uv sync; fi
mkdir -p .napse/context .napse/tasks .napse/memory/episodes .napse/memory/manifests .napse/memory/quarantine
[ -f .napse/README.md ] || printf '# Implementation continuity cache\n\nRebuildable development-agent context only; not a product database or lifecycle authority.\n' > .napse/README.md
[ -f .napse/context/project-state.md ] || printf '# Project state cache\n\nRevalidate the repository before continuing.\n' > .napse/context/project-state.md
[ -f .napse/context/sources.yaml ] || printf 'schema_version: 1\nsources: []\n' > .napse/context/sources.yaml
[ -f .napse/progress.md ] || printf '# Implementation handoff\n\nUpdate after each material work session.\n' > .napse/progress.md
[ -f .napse/tasks/README.md ] || printf '# Local implementation notes\n\nNot canonical task/lifecycle records.\n' > .napse/tasks/README.md
echo "NAF SDK legacy development cache initialized."
