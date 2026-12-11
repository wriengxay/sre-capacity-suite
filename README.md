# SRE Suite: capacity planning, SLOs and reliability practice

[![CI](https://github.com/wriengxay/sre-capacity-suite/actions/workflows/ci.yml/badge.svg)](https://github.com/wriengxay/sre-capacity-suite/actions)
[![reliability-lab](https://github.com/wriengxay/sre-capacity-suite/actions/workflows/reliability-lab.yml/badge.svg)](https://github.com/wriengxay/sre-capacity-suite/actions/workflows/reliability-lab.yml)
[![Release](https://img.shields.io/github/v/release/wriengxay/sre-capacity-suite)](https://github.com/wriengxay/sre-capacity-suite/releases/latest)
[![Pages](https://img.shields.io/badge/pages-published-blue)](https://wriengxay.github.io/sre-capacity-suite/output/report.html)

My hands-on Site Reliability Engineering portfolio. It has two parts that work together:

| Part | What it shows | Start here |
|---|---|---|
| **Reliability lab** | A small API on Kubernetes with Prometheus and Grafana, SLOs and error budgets, burn-rate alerts, load and chaos testing, runbooks and postmortems | [`reliability-lab/`](reliability-lab/README.md) |
| **Capacity analyzer** | Reads CPU metrics (real data recorded from the lab, or live Prometheus), finds p95 usage, recommends HPA replica counts and estimates cost | [`analysis/`](analysis/), below |

**How they connect:** run a load test against the lab, then point the analyzer at the lab's Prometheus (`make -C reliability-lab capacity-report`), so the capacity report runs on real load-test data.

## Capacity analyzer

Contents
- `analysis/`: sample metric generator and analyzer that suggests HPA/VPA sizing and a cost estimate. `prometheus_agg.py` groups pod series by deployment.
- `k8s/`: example HPA manifest template.
- `scripts/`: convenience run script.

### Quick start (macOS)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
./scripts/run_demo.sh
```

### What this demo does
- Loads `data/lab_metrics.csv`: real CPU, memory, traffic and latency recorded from the reliability lab under a k6 load test (see "Data" below). `./scripts/run_demo.sh --synthetic` uses random sample data instead.
- Runs a simple analyzer that computes 95th percentile usage and recommends replica counts for a target CPU utilization.
- Outputs a tiny cost estimate comparing current vs recommended sizing.

## Data

`data/lab_metrics.csv` comes from the `record` job in [`reliability-lab.yml`](.github/workflows/reliability-lab.yml): it starts the lab, runs the full k6 load test, and saves 15-second samples from Prometheus with [`record_metrics.py`](reliability-lab/scripts/record_metrics.py). To refresh it, download the `lab-metrics` artifact from a run and commit it, or run the lab yourself and call the script.

| Column | Source |
|---|---|
| `cpu_millicores_total` | `rate(process_cpu_seconds_total)` × 1000 |
| `memory_mb_total` | `process_resident_memory_bytes` |
| `replicas` | healthy scrape targets |
| `rps`, `error_ratio`, `p95_latency_ms` | the lab's request metrics |

## Next steps
- Done: real Prometheus metrics from the reliability lab (`make -C reliability-lab capacity-report`).
- Extend analyzer to use VPA recommendations and historical trends.

## License
This project is released under the MIT License — see the `LICENSE` file for details.

See also the reliability lab's [learning roadmap](reliability-lab/docs/ROADMAP.md).
