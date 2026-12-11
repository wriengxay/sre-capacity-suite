"""Record the lab's real metrics from Prometheus into a CSV for the capacity analyzer.

Output columns match analysis/analyze.py's CSV format, plus traffic and SLI columns:
timestamp, cpu_millicores_total, memory_mb_total, replicas, rps, error_ratio, p95_latency_ms

Usage:
  python3 scripts/record_metrics.py --prometheus http://localhost:9090 \
      --minutes 10 --step 15s --out ../data/lab_metrics.csv
"""
import argparse
import csv
import json
import time
import urllib.parse
import urllib.request
from datetime import UTC, datetime

JOB = 'job="items-api"'
API = 'route=~"/api/.*"'
QUERIES = {
    "cpu_millicores_total": f"sum(rate(process_cpu_seconds_total{{{JOB}}}[1m])) * 1000",
    "memory_mb_total": f"sum(process_resident_memory_bytes{{{JOB}}}) / 1e6",
    "replicas": f"count(up{{{JOB}}} == 1)",
    "rps": f"sum(rate(http_requests_total{{{API}}}[1m]))",
    # "or vector(0)": with no 5xx at all the numerator is empty, not zero.
    "error_ratio": f'(sum(rate(http_requests_total{{{API},code=~"5.."}}[1m])) or vector(0))'
    f" / sum(rate(http_requests_total{{{API}}}[1m]))",
    "p95_latency_ms": "histogram_quantile(0.95, sum by (le) "
    f"(rate(http_request_duration_seconds_bucket{{{API}}}[1m]))) * 1000",
}


def query_range(prom: str, query: str, start: float, end: float, step: str) -> dict:
    params = urllib.parse.urlencode({"query": query, "start": start, "end": end, "step": step})
    with urllib.request.urlopen(f"{prom.rstrip('/')}/api/v1/query_range?{params}", timeout=30) as r:
        body = json.load(r)
    if body.get("status") != "success":
        raise RuntimeError(f"query failed: {query}")
    out = {}
    for serie in body["data"]["result"]:
        for ts, val in serie["values"]:
            out[int(float(ts))] = out.get(int(float(ts)), 0.0) + float(val)
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--prometheus", default="http://localhost:9090")
    p.add_argument("--minutes", type=float, default=10)
    p.add_argument("--step", default="15s")
    p.add_argument("--out", default="../data/lab_metrics.csv")
    a = p.parse_args()

    end = time.time()
    start = end - a.minutes * 60
    series = {name: query_range(a.prometheus, q, start, end, a.step) for name, q in QUERIES.items()}

    # Keep only timestamps where the core capacity columns all have data.
    core = ("cpu_millicores_total", "memory_mb_total", "replicas")
    stamps = sorted(set.intersection(*(set(series[c]) for c in core)))
    if len(stamps) < 4:
        raise SystemExit(f"only {len(stamps)} samples recorded; run load for longer")

    with open(a.out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["timestamp", *QUERIES])
        for t in stamps:
            iso = datetime.fromtimestamp(t, tz=UTC).strftime("%Y-%m-%dT%H:%M:%S")
            row = [iso]
            for name in QUERIES:
                v = series[name].get(t)
                if v is None or v != v:  # missing or NaN (e.g. no traffic yet)
                    row.append("")
                elif name == "replicas":
                    row.append(int(v))
                else:
                    row.append(round(v, 3))
            w.writerow(row)
    print(f"wrote {len(stamps)} samples to {a.out}")


if __name__ == "__main__":
    main()
