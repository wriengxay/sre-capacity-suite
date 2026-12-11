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

## Phase 7: Homelab host (Dell tower, Proxmox VE)

The Dell runs Proxmox VE, with two VMs kept apart so lab experiments can never break personal services:

| VM | OS | Runs | Rule |
|----|----|------|------|
| `personal` | Ubuntu Server 24.04 | Docker: Jellyfin, Immich | Never used for experiments |
| `lab` | Ubuntu Server 24.04 | k3s + this reliability lab | Can be wiped and rebuilt at any time |

- [ ] Install Proxmox VE 9 on the Dell; SSH keys, no-subscription repo, updates
- [ ] Create the `personal` and `lab` VMs with fixed CPU/RAM caps so the lab can't starve personal services
- [ ] Proxmox firewall: the lab VM cannot reach the personal VM, except the probe ports Prometheus needs
- [ ] Harden each VM: SSH keys only, `ufw`, unattended security upgrades
- [ ] Install k3s in the `lab` VM and run the lab there instead of kind; same manifests and SLOs
- [ ] Snapshot the `lab` VM before every game day; practise a rollback
- [ ] Monitor the host: node_exporter + prometheus-pve-exporter, disk/CPU/temperature alerts
- [ ] Scheduled Proxmox backups (vzdump) of both VMs to the NAS
- [ ] Remote access without opening ports (e.g. Tailscale)
- [ ] Write a "host down" runbook, then test it by rebooting the `lab` VM mid-load

## Phase 8: NAS and persistent storage

Separate shares and accounts: `media` and `photos` are mounted only by the `personal` VM; `lab` is mounted only by the `lab` VM. Each NFS export is limited to that VM's IP.

- [ ] Create the `media`, `photos` and `lab` shares with per-VM NFS exports
- [ ] Mount the `lab` share in k3s with csi-driver-nfs (PersistentVolumes)
- [ ] Monitor storage: free space, SMART health (smartctl_exporter), NFS latency; alert before disks fill
- [ ] Backups with restic (or Velero for cluster state) to a second disk and an off-site copy (3-2-1)
- [ ] Monthly restore drill: restore to a scratch folder, verify, record RTO/RPO
- [ ] Chaos: cut the `lab` VM off from its share under load (never the personal shares), write a postmortem

## Phase 9: Self-hosted services (media and phone backup, `personal` VM)
- [ ] Jellyfin (or Plex) for media streaming, library on the `media` share
- [ ] Immich for phone photo/video backup on the `photos` share (optionally Nextcloud for files)
- [ ] SLOs for each, e.g. "99% of streams start in under 5 s", "phone backups complete daily"; probe them read-only with blackbox_exporter from the lab
- [ ] Alert when the phone hasn't backed up in 48 h
- [ ] Both included in the 3-2-1 backups and the restore drill
- [ ] Runbooks plus a capacity plan for disk growth (feed the numbers to `analysis/`)
