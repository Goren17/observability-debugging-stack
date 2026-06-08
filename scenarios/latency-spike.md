# Scenario: Latency Spike

## Symptom

The API is still responding, but checkout and inventory calls become slow. Traffic remains steady while p95 latency rises.

## Trigger

```bash
curl -X POST http://localhost:8000/scenario/latency/enable
./scripts/generate-load.sh
```

## What To Watch

- `p95 Latency` stat turns warning or red
- `Request Latency by Endpoint` shows checkout and inventory degradation
- `Status Codes` stays mostly HTTP 200, separating slowness from outright failure

## Useful PromQL

```promql
histogram_quantile(
  0.95,
  sum by (le, endpoint) (rate(checkout_http_request_duration_seconds_bucket[1m]))
)
```

## Likely Root Cause

The simulated inventory dependency is slow. The user-facing symptom appears on checkout because checkout waits on inventory-like work.

## Remediation

- Add timeout and retry budgets around dependency calls
- Cache inventory reads where correctness allows
- Add a latency SLO alert on p95 or p99 duration
- Trace checkout spans to isolate the slow dependency in a real service
