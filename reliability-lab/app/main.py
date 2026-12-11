"""Tiny "items" API instrumented for SRE practice.

Exposes Prometheus metrics and has built-in fault injection so you can
practise alerting, debugging and incident response against it.
"""
import asyncio
import os
import random
import time

from fastapi import FastAPI, HTTPException, Request, Response
from prometheus_client import (
    CONTENT_TYPE_LATEST,
    Counter,
    Gauge,
    Histogram,
    generate_latest,
)

app = FastAPI(title="sre-portfolio items API")

REQUESTS = Counter(
    "http_requests_total", "HTTP requests", ["method", "route", "code"]
)
LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency",
    ["method", "route"],
    buckets=(0.025, 0.05, 0.1, 0.2, 0.3, 0.5, 1, 2.5, 5),
)
FAULT_ERROR_RATE = Gauge("fault_error_rate", "Injected error ratio (0-1)")
FAULT_LATENCY = Gauge("fault_latency_seconds", "Injected extra latency")

# Fault injection state, set from env at startup and changeable at runtime.
faults = {
    "error_rate": float(os.getenv("FAULT_ERROR_RATE", "0")),
    "latency_ms": int(os.getenv("FAULT_LATENCY_MS", "0")),
}
ready = {"value": True}
ITEMS = {i: {"id": i, "name": f"item-{i}"} for i in range(1, 51)}


def _sync_fault_gauges() -> None:
    FAULT_ERROR_RATE.set(faults["error_rate"])
    FAULT_LATENCY.set(faults["latency_ms"] / 1000)


_sync_fault_gauges()


@app.middleware("http")
async def observe(request: Request, call_next):
    start = time.perf_counter()
    code = 500
    try:
        response = await call_next(request)
        code = response.status_code
        return response
    finally:
        route = request.scope.get("route")
        path = route.path if route else "unmatched"
        if path != "/metrics":
            LATENCY.labels(request.method, path).observe(time.perf_counter() - start)
            REQUESTS.labels(request.method, path, str(code)).inc()


async def _maybe_fail() -> None:
    if faults["latency_ms"]:
        await asyncio.sleep(faults["latency_ms"] / 1000 * random.uniform(0.5, 1.5))
    if random.random() < faults["error_rate"]:
        raise HTTPException(status_code=503, detail="injected fault")


@app.get("/")
async def root():
    return {"service": "items-api", "docs": "/docs"}


@app.get("/api/items")
async def list_items():
    await _maybe_fail()
    return list(ITEMS.values())


@app.get("/api/items/{item_id}")
async def get_item(item_id: int):
    await _maybe_fail()
    if item_id not in ITEMS:
        raise HTTPException(status_code=404, detail="not found")
    return ITEMS[item_id]


@app.get("/healthz")
async def healthz():
    """Liveness: the process is up."""
    return {"status": "ok"}


@app.get("/readyz")
async def readyz():
    """Readiness: the instance should receive traffic."""
    if not ready["value"]:
        raise HTTPException(status_code=503, detail="not ready")
    return {"status": "ready"}


@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/chaos")
async def set_chaos(error_rate: float = 0.0, latency_ms: int = 0, is_ready: bool = True):
    """Change injected faults at runtime. Disabled unless CHAOS_ENABLED=true."""
    if os.getenv("CHAOS_ENABLED", "false").lower() != "true":
        raise HTTPException(status_code=403, detail="chaos endpoint disabled")
    if not 0 <= error_rate <= 1 or latency_ms < 0:
        raise HTTPException(status_code=400, detail="bad fault values")
    faults.update(error_rate=error_rate, latency_ms=latency_ms)
    ready["value"] = is_ready
    _sync_fault_gauges()
    return {**faults, "ready": ready["value"]}
