# LLM Inference Platform

Production-grade LLM inference platform on Kubernetes using vLLM, with KEDA autoscaling on queue depth, Prometheus metrics, and GitOps delivery via Helm.

## Architecture

```
Client Requests ──▶ NGINX Ingress ──▶ vLLM Service
                                           │
                                      vLLM Pods (GPU nodes)
                                           │
                                   Prometheus Metrics
                                   (tokens/s, latency, queue)
                                           │
                                    KEDA ScaledObject
                                   (scales on queue depth)
```

## Features

- vLLM serving with OpenAI-compatible REST API
- KEDA autoscaling triggered by Prometheus queue depth metric
- Prometheus + Grafana dashboards for token throughput, p50/p95/p99 latency, GPU utilization
- Helm chart for standardized multi-environment deployment
- GitHub Actions CI/CD with Trivy image scanning and Helm lint gate
- Multi-model support via configurable values

## Quick Start

```bash
# Install KEDA
helm repo add kedacore https://kedacore.github.io/charts
helm install keda kedacore/keda --namespace keda --create-namespace

# Deploy the platform
helm install llm-serving ./helm/llm-serving \
  --namespace llm-inference --create-namespace \
  -f helm/llm-serving/values/dev.yaml

# Test inference
curl http://llm-inference.your-domain.com/v1/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "mistralai/Mistral-7B-Instruct-v0.2", "prompt": "Hello!", "max_tokens": 100}'
```

## Autoscaling Behaviour

KEDA scales pods based on `vllm:num_requests_waiting` from Prometheus.

| Metric | Threshold |
|--------|-----------|
| Queue depth | > 10 pending requests |
| Token latency p99 | > 2000ms alert |
| GPU utilization | > 90% alert |

## Directory Structure

```
helm/llm-serving/       Helm chart (Deployment, Service, Ingress, KEDA ScaledObject)
kubernetes/             Raw manifests for reference
monitoring/             Prometheus alerting rules + Grafana dashboard JSON
scripts/                Operational scripts (model swap, drain, health check)
.github/workflows/      CI pipeline (lint, scan, release)
```
