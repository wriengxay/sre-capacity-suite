# Items API: SLOs

| | Availability | Latency |
|---|---|---|
| **SLI** | Share of `/api/*` requests that don't return 5xx | Share of `/api/*` requests served in under 300 ms |
| **SLO** | 99.5% over a rolling 28 days | 95% over a rolling 28 days |
| **Error budget** | 0.5% of requests (about 3.4 hours of full outage per 28 days) | 5% of requests may be slow |
| **Measured at** | Server side, Prometheus `http_requests_total` | Server side, `http_request_duration_seconds` histogram |

## Why these numbers
- It's a demo service with no paying users, so 99.5% is honest. Picking 99.99% for a single-region hobby app would be a vanity target.
- 404s count as good events: the service answered correctly.
- 300 ms is a bucket boundary in the histogram, so the SLI is exact rather than interpolated.

## Alerting policy
Multi-window, multi-burn-rate alerts, from the Google SRE Workbook (chapter 5):

| Severity | Burn rate | Long window | Short window | Budget used when it fires |
|---|---|---|---|---|
| page | 14.4x | 1h | 5m | 2% |
| page | 6x | 6h | 30m | 5% |
| ticket | 3x | 1d | 2h | 10% |
| ticket | 1x | 3d | 6h | 10% |

The short window makes the alert reset quickly once the problem is fixed. Rules: `monitoring/rules/`.

## Error budget policy
- **Budget above 50%:** ship freely, run chaos experiments.
- **Budget 0–50%:** each deploy needs a rollback plan; no risky experiments.
- **Budget exhausted:** feature work freezes; reliability work only until the budget recovers.
