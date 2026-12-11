# Requires: docker, kind, kubectl, helm, k6 (see README "Prerequisites")
CLUSTER := sre-portfolio
IMAGE   := items-api:local

CAPACITY_WINDOW ?= 30
.PHONY: capacity-report help test lint up down cluster deploy rules load chaos-errors chaos-latency chaos-reset grafana prometheus destroy

help:  ## Show targets
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-15s %s\n", $$1, $$2}'

test:  ## Run unit tests
	cd app && pip install -q -r requirements-dev.txt && pytest -q

lint:  ## Lint Python and validate Prometheus rules
	cd app && ruff check .
	docker run --rm -v $(PWD)/monitoring:/m --entrypoint promtool prom/prometheus:v3.5.0 check rules /m/rules/slo-recording.yml /m/rules/slo-alerts.yml

up:  ## Docker Compose stack (app, Prometheus, Alertmanager, Grafana)
	docker compose up -d --build
	@echo "App http://localhost:8000  Grafana http://localhost:3000  Prometheus http://localhost:9090"

down:  ## Stop the Compose stack
	docker compose down

rules:  ## Regenerate k8s PrometheusRule from monitoring/rules
	@python3 scripts/gen_prometheusrule.py > k8s/prometheusrule.generated.yaml
	@echo "wrote k8s/prometheusrule.generated.yaml"

cluster:  ## Create kind cluster and install kube-prometheus-stack
	kind create cluster --config k8s/kind-config.yaml
	helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
	helm upgrade --install kps prometheus-community/kube-prometheus-stack -n monitoring --create-namespace -f k8s/kps-values.yaml --wait
	kubectl -n monitoring create configmap items-api-dashboard --from-file=monitoring/grafana/dashboards/ --dry-run=client -o yaml \
	  | kubectl label --local -f - grafana_dashboard=1 -o yaml | kubectl apply -f -

deploy: rules  ## Build image, load into kind, apply manifests
	docker build -t $(IMAGE) app
	kind load docker-image $(IMAGE) --name $(CLUSTER)
	kubectl apply -k k8s
	kubectl -n items rollout status deploy/items-api

load:  ## Run k6 load test against BASE_URL (default localhost:8000)
	k6 run load/smoke.js

chaos-errors:  ## Inject 10% errors
	chaos/inject.sh errors 0.1
chaos-latency:  ## Inject ~800ms latency
	chaos/inject.sh latency 800
chaos-reset:  ## Clear injected faults
	chaos/inject.sh reset

grafana:  ## Port-forward Grafana from the cluster (admin/admin)
	kubectl -n monitoring port-forward svc/kps-grafana 3000:80
prometheus:  ## Port-forward Prometheus from the cluster
	kubectl -n monitoring port-forward svc/kps-kube-prometheus-stack-prometheus 9090

destroy:  ## Delete the kind cluster
	kind delete cluster --name $(CLUSTER)

capacity-report:  ## Run ../analysis on the lab's real metrics (needs `make prometheus` running)
	python3 ../analysis/analyze.py \
	  --prometheus-url http://localhost:9090 \
	  --cpu-query 'sum by (pod) (rate(container_cpu_usage_seconds_total{namespace="items",container="app"}[2m])) * 1000' \
	  --replica-query 'kube_deployment_status_replicas{namespace="items",deployment="items-api"}' \
	  --vpa-deployment items-api --namespace items \
	  --report ../output/lab-report.html
