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

## Phase 7: Homelab host (Dell tower, Ubuntu Server 24.04)
- [ ] Harden the host: SSH keys only, `ufw`, unattended security upgrades
- [ ] Install k3s and run the lab there instead of kind; same manifests and SLOs
- [ ] Monitor the host itself: node_exporter, disk/CPU/temperature alerts
- [ ] Remote access without opening ports (e.g. Tailscale)
- [ ] Write a "host down" runbook, then test it by rebooting mid-load

## Phase 8: NAS and persistent storage
- [ ] Export NFS from the NAS; mount it in k3s with csi-driver-nfs (PersistentVolumes)
- [ ] Monitor storage: free space, SMART health (smartctl_exporter), NFS latency; alert before disks fill
- [ ] Backups with restic (or Velero for cluster state) to a second disk and an off-site copy (3-2-1)
- [ ] Monthly restore drill: restore to a scratch folder, verify, record RTO/RPO
- [ ] Chaos: unplug the NAS under load, see what breaks, write a postmortem

## Phase 9: Self-hosted services (media and phone backup)
- [ ] Jellyfin (or Plex) for media streaming, library on the NAS
- [ ] Immich for phone photo/video backup (optionally Nextcloud for files)
- [ ] SLOs for each, e.g. "99% of streams start in under 5 s", "phone backups complete daily"; probe them with blackbox_exporter
- [ ] Alert when the phone hasn't backed up in 48 h
- [ ] Both included in the 3-2-1 backups and the restore drill
- [ ] Runbooks plus a capacity plan for disk growth (feed the numbers to `analysis/`)
