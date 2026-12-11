#!/usr/bin/env bash
# Run the capacity analyzer on real metrics recorded from the reliability lab.
# Pass --synthetic to use randomly generated sample data instead.
set -euo pipefail
cd "$(dirname "$0")/.."
echo "Creating virtualenv if missing..."
python3 -m venv .venv || true
source .venv/bin/activate
pip install -q -r requirements.txt

DATA=data/lab_metrics.csv
if [[ "${1:-}" == "--synthetic" ]]; then
  echo "Generating synthetic sample metrics..."
  python3 analysis/generate_sample_metrics.py
  DATA=sample_metrics.csv
fi
echo "Analyzing $DATA..."
python3 analysis/analyze.py "$DATA" --report output/report.html
