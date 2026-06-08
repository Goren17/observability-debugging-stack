# Scenario: Error Rate Increase

## Symptom

Payment and checkout requests intermittently fail with HTTP 503 responses. Latency may look acceptable, but the error budget burns quickly.

## Trigger

```bash
curl -X POST http://localhost:8000/scenario/errors/enable
./scripts/generate-load.sh
```

## What To Watch

- `Error Rate` stat rises above the red threshold
- `Status Codes` shows HTTP 503 alongside HTTP 200 traffic
- `Request Latency by Endpoint` helps confirm this is a failure spike, not just slow requests

## Useful PromQL

```promql
100 *
sum(rate(checkout_http_requests_total{status=~"5.."}[1m]))
/
clamp_min(sum(rate(checkout_http_requests_total[1m])), 0.001)
```

## Likely Root Cause

The simulated payment provider starts timing out or rejecting calls. The app converts those failures into HTTP 503 responses.

## Remediation

- Alert on multi-window burn rate instead of raw error count
- Add circuit breaking for payment provider failures
- Return graceful fallback messaging where business rules allow
- Correlate provider logs with the HTTP 503 spike
