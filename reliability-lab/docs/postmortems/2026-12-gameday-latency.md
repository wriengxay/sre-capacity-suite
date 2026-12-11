# Postmortem: latency SLO breach during game day 3 (EXAMPLE)

> This is an example written against a planned game-day exercise, to show the format.
> Replace the numbers with what you see when you run experiment 3 in `chaos/GAMEDAYS.md`.

**Date:** 2026-12-__ · **Authors:** Winston · **Status:** draft

## Summary
During a planned chaos experiment, about 800 ms of latency was injected into the items API for 20 minutes. The latency SLI fell to __%, `LatencyBudgetBurnFast` fired after __ minutes, and the runbook led to the fix in __ minutes.

## Impact
- Duration: 20 min
- Slow requests: __% of `/api/*` traffic
- Error budget used: __% of the 28-day latency budget

## Timeline (UTC)
| Time | Event |
|---|---|
| __:__ | `chaos/inject.sh latency 800` started under k6 load |
| __:__ | p95 crossed 300 ms on the dashboard |
| __:__ | `LatencyBudgetBurnFast` fired in Alertmanager |
| __:__ | Followed `runbooks/high-latency.md`; found `fault_latency_seconds` > 0 |
| __:__ | `chaos/inject.sh reset`; p95 back under 300 ms |
| __:__ | Alert resolved |

## Root cause and trigger
Deliberate fault injection. The question was whether detection and response worked.

## Detection
Fill in: how long from the first slow request to the page? The 1h/5m window needs the 5m ratio above 72% slow, so smaller slowdowns are only caught by the 6h/30m window or the ticket alerts.

## What went well / poorly / lucky
- Well: _e.g. runbook step 4 pointed straight at the cause_
- Poorly: _e.g. no alert on p99 only regressions_
- Lucky: _e.g. low traffic_

## Action items
| Action | Type | Owner | Issue |
|---|---|---|---|
| _e.g. add a p99 panel annotation for deploys_ | detect | Winston | #__ |
