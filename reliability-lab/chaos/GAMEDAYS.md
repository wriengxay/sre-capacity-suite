# Game days

Each experiment: write the hypothesis first, run it, then record what really happened.
Results feed `docs/postmortems/`.

| # | Experiment | Hypothesis | How | Result |
|---|------------|-----------|-----|--------|
| 1 | Kill pods during load | SLOs hold: 3 replicas + PDB + readiness | `make load` + `chaos/kill-pods.sh 20 10` | _todo_ |
| 2 | 10% errors | `AvailabilityBudgetBurnFast` fires within ~5 min | `chaos/inject.sh errors 0.1` | _todo_ |
| 3 | +800ms latency | `LatencyBudgetBurnFast` fires; p95 panel goes red | `chaos/inject.sh latency 800` | _todo_ |
| 4 | Bad deploy | Rolling update with `maxUnavailable: 0` + readiness stops a broken image taking traffic | deploy an image whose `/readyz` fails | _todo_ |
| 5 | Node loss | Pods reschedule; topology spread kept replicas on both workers | `docker stop sre-portfolio-worker` | _todo_ |
