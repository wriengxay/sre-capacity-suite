# Runbook: items-api down

**Alert:** `ItemsApiDown`: Prometheus could not scrape a target for 2 minutes.

1. Is it one pod or all? `kubectl -n items get pods`
2. One pod: `kubectl -n items describe pod <pod>` and check events (CrashLoopBackOff, image pull, probes). Deleting it is fine: the Deployment replaces it and the PDB protects the rest.
3. All pods: check the node (`kubectl get nodes`) and the latest rollout. Roll back if a deploy just happened.
4. Pods are fine but still alerting: it's the monitoring path. Check the ServiceMonitor and the target in Prometheus → Status → Targets.
