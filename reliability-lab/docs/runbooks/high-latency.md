# Runbook: high latency

**Alerts:** `LatencyBudgetBurnFast` (page), `LatencyBudgetBurnSlow` (ticket)

## 1. Check the impact
- "Latency p50 / p95 / p99": is it everyone (p50 up) or the tail (only p99)?

## 2. Saturation?
```sh
kubectl -n items top pods
kubectl -n items get hpa items-api
```
CPU pinned and HPA at max replicas → raise `maxReplicas` or the CPU request.
Memory near 128Mi → look for OOMKills: `kubectl -n items describe pods | grep -A3 OOM`.

## 3. Recent changes
Same as the error runbook: check `rollout history`, roll back if it lines up.

## 4. Injected latency
`fault_latency_seconds` above 0 → `chaos/inject.sh reset`.

## 5. After
Resolve once the 30m burn rate is under 1. Write a postmortem if more than 5% of the budget was used.
