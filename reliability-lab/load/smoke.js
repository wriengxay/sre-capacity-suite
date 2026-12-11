// k6 load test. Thresholds mirror the SLOs, so a failing run = SLO at risk.
// Run: k6 run load/smoke.js  (BASE_URL defaults to http://localhost:8000)
import http from "k6/http";
import { check, sleep } from "k6";

const BASE = __ENV.BASE_URL || "http://localhost:8000";

export const options = {
  scenarios: {
    steady: {
      executor: "ramping-arrival-rate",
      startRate: 5,
      timeUnit: "1s",
      preAllocatedVUs: 20,
      maxVUs: 100,
      // QUICK=1 gives a 1-minute run for CI.
      stages: __ENV.QUICK
        ? [{ target: 20, duration: "20s" }, { target: 20, duration: "40s" }]
        : [
            { target: 20, duration: "1m" },
            { target: 50, duration: "3m" },
            { target: 0, duration: "30s" },
          ],
    },
  },
  thresholds: {
    http_req_failed: ["rate<0.005"],          // availability SLO 99.5%
    http_req_duration: ["p(95)<300"],         // latency SLO: 95% < 300ms
  },
};

export default function () {
  const id = Math.floor(Math.random() * 60) + 1; // ~1 in 6 hit a 404 on purpose
  const res = http.get(`${BASE}/api/items/${id}`, {
    responseCallback: http.expectedStatuses(200, 404),
  });
  check(res, { "status is 200 or 404": (r) => r.status === 200 || r.status === 404 });
  sleep(0.1);
}
