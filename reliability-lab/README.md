# Reliability lab: running a small service like production

[![reliability-lab](https://github.com/wriengxay/sre-capacity-suite/actions/workflows/reliability-lab.yml/badge.svg)](https://github.com/wriengxay/sre-capacity-suite/actions/workflows/reliability-lab.yml)

Part of [sre-capacity-suite](../README.md). All commands below run from this folder.

A hands-on lab where I practise Site Reliability Engineering on a small API: defining SLOs, alerting on error-budget burn, breaking things on purpose, and writing runbooks and postmortems. Everything runs locally for $0.

## What this shows

| SRE skill | Where to look |
|---|---|
| Instrumentation (RED metrics, histograms) | [`app/main.py`](app/main.py) |
| SLIs, SLOs, error budgets and budget policy | [`docs/SLO.md`](docs/SLO.md) |
| Multi-window, multi-burn-rate alerting | [`monitoring/rules/`](monitoring/rules) |
| Dashboards as code | [`monitoring/grafana/dashboards/`](monitoring/grafana/dashboards) |
| Kubernetes: probes, PDB, HPA, rolling updates, security context | [`k8s/`](k8s) |
| Load testing with SLO-based pass/fail | [`load/smoke.js`](load/smoke.js) |
| Chaos engineering and game days | [`chaos/`](chaos) |
| Incident response: runbooks and blameless postmortems | [`docs/runbooks/`](docs/runbooks), [`docs/postmortems/`](docs/postmortems) |
| CI: tests, lint, rule validation, manifest validation, load test | [`../.github/workflows/reliability-lab.yml`](../.github/workflows/reliability-lab.yml) |

## Architecture

```
            k6 load ──► items-api (FastAPI, 3 replicas) ──► /metrics
                              ▲                               │
              chaos/inject.sh │                               ▼
              chaos/kill-pods │                    Prometheus (SLO recording
                                                   + burn-rate alert rules)
                                                     │                 │
                                                     ▼                 ▼
                                                  Grafana         Alertmanager
                                               (SLO dashboard)   (page / ticket)
```

## Quick start (Docker Compose, 2 minutes)

```sh
make up                 # app :8000, Grafana :3000, Prometheus :9090, Alertmanager :9093
make load               # needs k6; drives traffic for ~5 minutes
make chaos-errors       # inject 10% errors, then watch the burn-rate panel and alerts
make chaos-reset
make down
```

## Full setup (Kubernetes on kind)

Prerequisites: Docker, [kind](https://kind.sigs.k8s.io/), kubectl, Helm, [k6](https://k6.io/).

```sh
make cluster            # 3-node kind cluster + kube-prometheus-stack
make deploy             # build image, load it into kind, apply k8s/
kubectl -n items port-forward svc/items-api 8000:80 &
make grafana            # http://localhost:3000 (admin / admin)
make load
chaos/kill-pods.sh 20 10   # does the SLO survive pods dying under load?
make capacity-report      # feed real load-test metrics to the capacity analyzer
make destroy
```

## Game days and postmortems

Experiments live in [`chaos/GAMEDAYS.md`](chaos/GAMEDAYS.md): each one starts with a hypothesis and ends with a recorded result. When an experiment burns real budget, it gets a postmortem in [`docs/postmortems/`](docs/postmortems).

## Roadmap

See [`docs/ROADMAP.md`](docs/ROADMAP.md): logs and tracing, GitOps, canary releases gated on SLOs, a stateful dependency with backup/restore drills, and Terraform for the cloud.

## License

MIT, see [`../LICENSE`](../LICENSE).
