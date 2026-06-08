# Scenario: Container Restarts

## Symptom

The service briefly disappears and then returns because Docker restarts the container. User impact may show up as failed requests, dropped in-flight requests, or gaps in metrics.

## Trigger

```bash
curl -X POST http://localhost:8000/scenario/crash/enable
./scripts/generate-load.sh
```

The app intentionally exits after enough requests when the crash scenario is enabled. Compose uses `restart: unless-stopped`, so the container comes back.

## What To Watch

- `Crash Triggers` increments before the process exits
- `Process Uptime Resets on Restart` drops back near zero
- `Status Codes` may show errors or gaps around the restart
- cAdvisor panels continue to show container resource activity

## Useful PromQL

```promql
increase(checkout_intentional_crashes_total[10m])
```

```promql
time() - checkout_process_start_time_seconds
```

## Likely Root Cause

The simulated service process terminates unexpectedly. In production this might map to unhandled exceptions, OOM kills, bad startup config, or failed dependency initialization.

## Remediation

- Inspect container logs around the restart window
- Add crash-loop alerts based on uptime resets or restart counters
- Capture structured fatal errors before process exit
- Add readiness checks so restarted containers do not receive traffic too early
