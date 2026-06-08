import os
import random
import time
from typing import Literal

from fastapi import FastAPI, HTTPException, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest

APP_NAME = os.getenv("APP_NAME", "checkout-api")
CRASH_AFTER_REQUESTS = int(os.getenv("CRASH_AFTER_REQUESTS", "0"))

app = FastAPI(title="Checkout API Observability Lab")

REQUESTS = Counter(
    "checkout_http_requests_total",
    "Total HTTP requests served by the lab app.",
    ["method", "endpoint", "status"],
)
LATENCY = Histogram(
    "checkout_http_request_duration_seconds",
    "HTTP request latency by endpoint.",
    ["endpoint"],
    buckets=(0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10),
)
SCENARIO_STATE = Gauge(
    "checkout_scenario_enabled",
    "Whether a specific failure scenario is enabled.",
    ["scenario"],
)
CRASH_TRIGGERS = Counter(
    "checkout_intentional_crashes_total",
    "Number of intentional crash paths triggered.",
)
PROCESS_START = Gauge(
    "checkout_process_start_time_seconds",
    "Unix timestamp for the current app process start.",
)
REQUEST_SEQUENCE = Gauge(
    "checkout_request_sequence",
    "Monotonic request count inside the current process.",
)

ScenarioName = Literal["latency", "errors", "crash"]
scenarios = {"latency": False, "errors": False, "crash": False}
request_count = 0
PROCESS_START.set(time.time())
for scenario in scenarios:
    SCENARIO_STATE.labels(scenario=scenario).set(0)


def record(endpoint: str, status: int, started: float) -> None:
    REQUESTS.labels(method="GET", endpoint=endpoint, status=str(status)).inc()
    LATENCY.labels(endpoint=endpoint).observe(time.time() - started)


def maybe_latency() -> None:
    if scenarios["latency"]:
        time.sleep(random.uniform(1.2, 3.8))
    else:
        time.sleep(random.uniform(0.03, 0.16))


def maybe_fail() -> None:
    if scenarios["errors"] and random.random() < 0.38:
        raise HTTPException(status_code=503, detail="payment provider timeout")


def maybe_crash() -> None:
    global request_count
    request_count += 1
    REQUEST_SEQUENCE.set(request_count)
    crash_limit = CRASH_AFTER_REQUESTS or 18
    if scenarios["crash"] and request_count >= crash_limit:
        CRASH_TRIGGERS.inc()
        time.sleep(2)
        os._exit(1)


@app.get("/")
def root():
    return {
        "service": APP_NAME,
        "purpose": "Intentional observability debugging lab",
        "dashboards": "http://localhost:3000",
        "metrics": "http://localhost:8000/metrics",
        "scenarios": scenarios,
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/checkout")
def checkout():
    started = time.time()
    status = 200
    try:
        maybe_crash()
        maybe_latency()
        maybe_fail()
        return {"order_id": random.randint(10000, 99999), "status": "approved"}
    except HTTPException as exc:
        status = exc.status_code
        raise
    finally:
        record("/checkout", status, started)


@app.get("/inventory")
def inventory():
    started = time.time()
    status = 200
    try:
        maybe_crash()
        maybe_latency()
        return {"sku": "portfolio-observability-lab", "available": random.randint(4, 20)}
    finally:
        record("/inventory", status, started)


@app.get("/payment")
def payment():
    started = time.time()
    status = 200
    try:
        maybe_crash()
        maybe_fail()
        return {"provider": "demo-payments", "status": "captured"}
    except HTTPException as exc:
        status = exc.status_code
        raise
    finally:
        record("/payment", status, started)


@app.post("/scenario/{name}/enable")
def enable_scenario(name: ScenarioName):
    scenarios[name] = True
    SCENARIO_STATE.labels(scenario=name).set(1)
    return {"scenario": name, "enabled": True}


@app.post("/scenario/{name}/disable")
def disable_scenario(name: ScenarioName):
    scenarios[name] = False
    SCENARIO_STATE.labels(scenario=name).set(0)
    return {"scenario": name, "enabled": False}


@app.post("/scenario/reset")
def reset_scenarios():
    global request_count
    request_count = 0
    REQUEST_SEQUENCE.set(0)
    for scenario in scenarios:
        scenarios[scenario] = False
        SCENARIO_STATE.labels(scenario=scenario).set(0)
    return {"scenarios": scenarios}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
