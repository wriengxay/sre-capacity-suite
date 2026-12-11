#!/usr/bin/env bash
# Kubernetes chaos: delete a random items-api pod every N seconds.
# Watch the dashboard: with 3 replicas, a PDB and readiness probes, the SLO should hold.
set -euo pipefail
INTERVAL="${1:-30}"; ROUNDS="${2:-10}"
for i in $(seq "$ROUNDS"); do
  pod=$(kubectl -n items get pods -l app=items-api -o name | shuf -n1)
  echo "$(date +%T) round $i: deleting $pod"
  kubectl -n items delete "$pod" --wait=false
  sleep "$INTERVAL"
done
