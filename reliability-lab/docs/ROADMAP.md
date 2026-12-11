# Learning roadmap

Tick items off as you go and link the PR. Reviewers like seeing the history.

## Phase 1: Observe (week 1–2)
- [ ] Run the Compose stack, read every panel, explain each PromQL query in your own words
- [ ] Bring up kind + kube-prometheus-stack (`make cluster deploy`)
- [ ] Add structured JSON logs; ship them to Loki
- [ ] Add OpenTelemetry tracing (Tempo or Jaeger)

## Phase 2: SLOs and alerting (week 3)
- [ ] Run game days 2 and 3; confirm each alert fires and record how long it took
- [ ] Route `severity=page` alerts to a real channel (Discord/Slack webhook)
- [ ] Write one real postmortem from a game day

## Phase 3: Reliable delivery (week 4–5)
- [ ] Push images to GHCR from CI, sign them (cosign)
- [ ] GitOps with Argo CD
- [ ] Canary releases with Argo Rollouts, gated on the SLO burn rate

## Phase 4: Resilience (week 6)
- [ ] Game days 1, 4, 5
- [ ] Add a Postgres dependency; practise backup/restore and measure RTO/RPO
- [ ] Chaos Mesh or Litmus for network faults

## Phase 5: Infrastructure as code (optional, cloud)
- [ ] Terraform for a free-tier cluster (watch costs: set a budget alert first)
- [ ] Same manifests, same SLOs, now in the cloud

## Phase 6: Toil and capacity
- [ ] Load test to find the breaking point; write a capacity plan
- [ ] Automate one runbook step (e.g. a script or a Kubernetes Job)
