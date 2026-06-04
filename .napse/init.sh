#!/usr/bin/env bash
# NAF SDK — bootstrap script (Unix)
# Idempotente. Roda sem efeitos se já configurado.

set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

# 1. uv
if ! command -v uv >/dev/null 2>&1; then
    echo "Installing uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.local/bin:$PATH"
fi
echo "uv: $(uv --version)"

# 2. Python 3.12
if ! uv python list --only-installed 2>&1 | grep -q "cpython-3\.12"; then
    echo "Installing Python 3.12..."
    uv python install 3.12
fi

# 3. venv + lockfile
if [ ! -d "$root/.venv" ]; then
    uv sync
fi

# 4. confirma diretórios .napse esperados
for p in .napse .napse/context .napse/missions .napse/tasks .napse/memory .napse/decisions .napse/evals; do
    mkdir -p "$root/$p"
done

echo "NAF SDK bootstrap OK."
