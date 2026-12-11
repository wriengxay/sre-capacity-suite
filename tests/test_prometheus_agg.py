import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from analysis.prometheus_agg import deployment_from_labels, group_results_by_deployment  # noqa: E402


def test_deployment_from_pod_name():
    assert deployment_from_labels({"pod": "items-api-7d9f8b6c5d-x2k4p"}) == "items-api"
    assert deployment_from_labels({"deployment": "web"}) == "web"
    assert deployment_from_labels({}) == "unknown"


def test_group_sums_pods_per_deployment():
    results = [
        {"metric": {"pod": "items-api-7d9f8b6c5d-aaaaa"}, "values": [[100, "50"], [160, "60"]]},
        {"metric": {"pod": "items-api-7d9f8b6c5d-bbbbb"}, "values": [[100, "25"]]},
        {"metric": {"pod": "other-5c6b7d8e9f-ccccc"}, "values": [[100, "10"]]},
    ]
    out = group_results_by_deployment(results)
    assert set(out) == {"items-api", "other"}
    assert out["items-api"]["value"].tolist() == [75.0, 60.0]
