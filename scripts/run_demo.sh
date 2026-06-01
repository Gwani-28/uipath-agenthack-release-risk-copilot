#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

python3 -m unittest discover -s tests
python3 src/release_risk_copilot/cli.py \
  --output out/demo-report.json \
  --markdown out/demo-report.md

echo "Wrote out/demo-report.json and out/demo-report.md"
