#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "=== Backend tests ==="
cd "$ROOT_DIR/backend"
python -m pytest

echo "=== Frontend tests ==="
cd "$ROOT_DIR/frontend"
npm run test

echo "=== ML tests ==="
cd "$ROOT_DIR/machine-learning"
PYTHONPATH=src python -m pytest

echo "All tests passed."
