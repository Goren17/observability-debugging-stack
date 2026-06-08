# Observability Debugging Stack

A compact DevOps portfolio lab: one intentionally fragile checkout API, Prometheus scraping, Grafana provisioning, container metrics, and incident runbooks.

The goal is not to show complex application code. The goal is to show that failures can be triggered, measured, investigated, and explained with an observable stack.

![Grafana dashboard overview](screenshots/grafana-dashboard-overview.png)

Focused dashboard captures:

![Latency panel](screenshots/grafana-latency-status.png)

![Restart uptime panel](screenshots/grafana-restart-uptime.png)

## What This Demonstrates

- Docker Compose service orchestration
- Prometheus scrape configuration
- Grafana datasource and dashboard provisioning
- RED metrics: rate, errors, duration
- Container-level metrics through cAdvisor
- Scenario-based incident debugging docs
- Screenshot evidence for portfolio and recruiter skimming

## Architecture

```text
checkout-api -> Prometheus -> Grafana
        |
        +-> cAdvisor container metrics
```

## Run

```bash
docker compose up --build
```

Open:

- App: http://localhost:8000
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000

Grafana login is `admin` / `admin`. Anonymous viewer access is also enabled for local demo use.

## Generate Traffic

```bash
chmod +x scripts/generate-load.sh
./scripts/generate-load.sh
```

## Trigger Scenarios

Latency spike:

```bash
curl -X POST http://localhost:8000/scenario/latency/enable
```

Error rate increase:

```bash
curl -X POST http://localhost:8000/scenario/errors/enable
```

Container restarts:

```bash
curl -X POST http://localhost:8000/scenario/crash/enable
```

Reset:

```bash
curl -X POST http://localhost:8000/scenario/reset
```

## Incident Runbooks

- [Latency spike](scenarios/latency-spike.md)
- [Error rate increase](scenarios/error-rate-increase.md)
- [Container restarts](scenarios/container-restarts.md)

## Portfolio Notes

The top dashboard row is designed for quick scanning: traffic, error rate, p95 latency, and crash triggers. The rows below show the investigation path from symptom to likely cause.
