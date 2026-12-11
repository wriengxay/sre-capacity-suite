# Runbook: high error rate

**Alerts:** `AvailabilityBudgetBurnFast` (page), `AvailabilityBudgetBurnSlow` (ticket)
**Dashboard:** Grafana, "Items API - SLOs"

## 1. Check the impact (2 min)
- "Request rate by status" panel: how much of the traffic is 5xx? All routes, or one?
- "Availability burn rate": is it still rising, or recovering?

## 2. Look for recent changes
```sh
kubectl -n items rollout history deploy/items-api
kubectl -n items get events --sort-by=.lastTimestamp | tail -20
```
If a deploy lines up with when errors started, **roll back first, debug after**:
```sh
kubectl -n items rollout undo deploy/items-api
```

## 3. Check the pods
```sh
kubectl -n items get pods -o wide            # restarts? not ready?
kubectl -n items logs deploy/items-api --since=15m | grep -v ' 200 '
```

## 4. Check injected faults (this is a lab, after all)
The "Injected faults" panel shows `fault_error_rate`. If it's above 0, clear it:
```sh
BASE_URL=http://localhost:8000 chaos/inject.sh reset
```

## 5. After
- Errors back under budget burn of 1 for 30 min → resolve.
- More than 5% of the monthly budget used → write a postmortem (`docs/postmortems/TEMPLATE.md`).
