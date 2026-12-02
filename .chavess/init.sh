#!/bin/sh
set -eu

ROOT="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
HARNESS="$ROOT/tooling/chavess"

if [ ! -f "$HARNESS/package.json" ]; then
  echo "Chavess submodule missing. Run: git submodule update --init --recursive"
  exit 1
fi

cd "$HARNESS"
pnpm install
pnpm chavess init --cwd "$ROOT" --name "Napse Platform" --description "Local-first agent platform and desktop control plane"
pnpm chavess audit --cwd "$ROOT" --json
