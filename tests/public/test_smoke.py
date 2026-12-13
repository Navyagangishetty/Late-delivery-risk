"""
Smoke tests for the running stack.

    docker compose up --build -d
    pip install -r tests/requirements.txt
    pytest tests/public -q

To also check that every route in your contract.json exists in your API:

    CONTRACT=path/to/contract.json pytest tests/public -q
"""
import json
import os
import re
import time

import httpx
import pytest

ROOT_URL = os.environ.get("BASE_URL", "http://localhost:8080")
BASE = ROOT_URL + "/api/v1"


@pytest.fixture(scope="session", autouse=True)
def wait_for_api():
    for _ in range(90):
        try:
            if httpx.get(BASE + "/healthz", timeout=2).status_code == 200:
                return
        except httpx.HTTPError:
            pass
        time.sleep(2)
    pytest.fail("API did not answer GET /api/v1/healthz on port 8080 within 3 minutes")


def test_health_envelope():
    body = httpx.get(BASE + "/healthz").json()
    assert body["statusCode"] == 200 and body["message"] == "SUCCESS"
    assert body["data"]["status"] == "ok"


def test_canary_is_set():
    canary = httpx.get(BASE + "/healthz").json()["data"]["canary"]
    assert canary, "healthz returned no canary"
    if canary == "change-me":
        pytest.skip("canary in api/app/core/config.py is still the default 'change-me'")


def test_unknown_route_uses_error_envelope():
    r = httpx.get(BASE + "/this-route-does-not-exist")
    assert r.status_code == 404 and r.json() == {"statusCode": 404, "message": "NOT_FOUND"}


@pytest.mark.skipif(not os.environ.get("CONTRACT"), reason="set CONTRACT=path/to/contract.json to check routes")
def test_every_contract_route_exists():
    contract = json.load(open(os.environ["CONTRACT"], encoding="utf-8"))
    norm = lambda p: re.sub(r"\{[^}]+\}", "{}", p)  # noqa: E731
    mine = {norm(p): {m.lower() for m in ms} for p, ms in httpx.get(ROOT_URL + "/openapi.json").json()["paths"].items()}
    missing = [f"{m.upper()} /api/v1{p}" for p, ms in contract["paths"].items() for m in ms
               if m.lower() not in mine.get(norm("/api/v1" + p), set())]
    assert not missing, "Routes missing from the API:\n  " + "\n  ".join(missing)
