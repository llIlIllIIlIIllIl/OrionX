#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

# Activate venv if exists
if [ -f "venv/bin/activate" ]; then
  source "venv/bin/activate"
fi

python - <<'PY'
from src.modules.ofac_workflow import OFACWorkflow
from loguru import logger

logger.add("data/logs/ofac_workflow_cli.log", rotation="10 MB")

wf = OFACWorkflow()
res = wf.run_full_workflow(validate_xsd=True)
wf.print_workflow_summary(res)

if res.get('status') != 'success':
    raise SystemExit(1)
PY

echo "\n✅ OFAC 导入流程完成，审计报告见 docs/OFAC_IMPORT_AUDIT_$(date +%F).md"

