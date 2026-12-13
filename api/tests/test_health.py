from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    body = client.get("/api/v1/healthz").json()
    assert body["statusCode"] == 200 and body["data"]["status"] == "ok"


def test_unknown_route():
    r = client.get("/api/v1/nope")
    assert r.status_code == 404 and r.json() == {"statusCode": 404, "message": "NOT_FOUND"}
