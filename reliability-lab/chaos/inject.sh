#!/usr/bin/env bash
# Toggle app-level faults. Usage:
#   chaos/inject.sh errors 0.1     # 10% of requests return 503
#   chaos/inject.sh latency 800    # add ~800ms per request
#   chaos/inject.sh unready        # fail readiness probes
#   chaos/inject.sh reset
set -euo pipefail
BASE_URL="${BASE_URL:-http://localhost:8000}"
case "${1:-}" in
  errors)  q="error_rate=${2:?rate 0-1}" ;;
  latency) q="latency_ms=${2:?milliseconds}" ;;
  unready) q="is_ready=false" ;;
  reset)   q="error_rate=0&latency_ms=0&is_ready=true" ;;
  *) sed -n '2,7p' "$0"; exit 1 ;;
esac
curl -fsS -X POST "${BASE_URL}/chaos?${q}"; echo
