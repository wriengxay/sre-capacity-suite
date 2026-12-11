"""Group pod-level Prometheus series into per-deployment time series."""
import re
from datetime import datetime, timezone
from typing import Dict

import pandas as pd
import requests

# ReplicaSet pods are named <deployment>-<pod-template-hash>-<suffix>
_POD_RE = re.compile(r"^(?P<deploy>.+)-[a-z0-9]{5,10}-[a-z0-9]{5}$")


def deployment_from_labels(metric: Dict[str, str]) -> str:
    """Best-effort deployment name from a series' labels."""
    if metric.get("deployment"):
        return metric["deployment"]
    pod = metric.get("pod", "")
    m = _POD_RE.match(pod)
    if m:
        return m.group("deploy")
    return pod or "unknown"


def group_results_by_deployment(results: list) -> Dict[str, pd.DataFrame]:
    """Sum values per timestamp for every deployment in a query_range result."""
    per_deploy: Dict[str, Dict[int, float]] = {}
    for serie in results:
        name = deployment_from_labels(serie.get("metric", {}))
        bucket = per_deploy.setdefault(name, {})
        for ts, val in serie.get("values", []):
            t = int(float(ts))
            bucket[t] = bucket.get(t, 0.0) + float(val)

    out = {}
    for name, ts_map in per_deploy.items():
        rows = [
            (datetime.fromtimestamp(t, tz=timezone.utc).replace(tzinfo=None), v)
            for t, v in sorted(ts_map.items())
        ]
        out[name] = pd.DataFrame(rows, columns=["timestamp", "value"])
    return out


def aggregate_prometheus_by_deployment(
    prom_url: str, query: str, start: datetime, end: datetime, step: str = "60s"
) -> Dict[str, pd.DataFrame]:
    url = prom_url.rstrip("/") + "/api/v1/query_range"
    params = {
        "query": query,
        "start": int(start.timestamp()),
        "end": int(end.timestamp()),
        "step": step,
    }
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()
    if data.get("status") != "success":
        raise RuntimeError("Prometheus query failed")
    return group_results_by_deployment(data["data"]["result"])
