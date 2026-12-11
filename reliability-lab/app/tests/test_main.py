from fastapi.testclient import TestClient

import main

client = TestClient(main.app)


def test_list_items():
    r = client.get("/api/items")
    assert r.status_code == 200
    assert len(r.json()) == 50


def test_missing_item_is_404():
    assert client.get("/api/items/999").status_code == 404


def test_health_and_ready():
    assert client.get("/healthz").status_code == 200
    assert client.get("/readyz").status_code == 200


def test_metrics_recorded():
    client.get("/api/items/1")
    body = client.get("/metrics").text
    assert 'http_requests_total{code="200",method="GET",route="/api/items/{item_id}"}' in body


def test_chaos_disabled_by_default(monkeypatch):
    monkeypatch.delenv("CHAOS_ENABLED", raising=False)
    assert client.post("/chaos?error_rate=1").status_code == 403


def test_chaos_injects_errors(monkeypatch):
    monkeypatch.setenv("CHAOS_ENABLED", "true")
    assert client.post("/chaos?error_rate=1").status_code == 200
    assert client.get("/api/items").status_code == 503
    client.post("/chaos?error_rate=0")
    assert client.get("/api/items").status_code == 200
