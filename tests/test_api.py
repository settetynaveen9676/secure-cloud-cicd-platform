import pytest
from app.main import app
from app.security import generate_token

@pytest.fixture
def client():
    app.config["TESTING"] = True
    return app.test_client()

@pytest.fixture
def headers():
    token = generate_token("test-user")
    return {"Authorization": f"Bearer {token}"}

def test_home(client):
    assert client.get("/").status_code == 200

def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["database"] == "connected"

def test_unauthorized(client):
    assert client.get("/incidents").status_code == 401

def test_invalid_token(client):
    response = client.get(
        "/incidents",
        headers={"Authorization": "Bearer invalid-token"}
    )
    assert response.status_code == 401

def test_authorized(client, headers):
    response = client.get("/incidents", headers=headers)
    assert response.status_code == 200

def test_missing_title(client, headers):
    response = client.post(
        "/incidents", headers=headers, json={}
    )
    assert response.status_code == 400

def test_invalid_severity(client, headers):
    response = client.post(
        "/incidents",
        headers=headers,
        json={"title": "Test", "severity": "unknown"}
    )
    assert response.status_code == 400

def test_invalid_id(client, headers):
    response = client.delete(
        "/incidents/invalid-id", headers=headers
    )
    assert response.status_code == 400

def test_crud_lifecycle(client, headers):
    response = client.post(
        "/incidents",
        headers=headers,
        json={"title": "Automated test", "severity": "high"}
    )
    assert response.status_code == 201
    incident_id = response.json["id"]

    try:
        response = client.get("/incidents", headers=headers)
        assert response.status_code == 200
        assert any(
            item["_id"] == incident_id
            for item in response.json
        )

        response = client.put(
            f"/incidents/{incident_id}",
            headers=headers,
            json={"status": "resolved"}
        )
        assert response.status_code == 200

        response = client.get("/incidents", headers=headers)
        assert any(
            item["_id"] == incident_id
            and item["status"] == "resolved"
            for item in response.json
        )
    finally:
        response = client.delete(
            f"/incidents/{incident_id}", headers=headers
        )
        assert response.status_code == 200

    response = client.delete(
        f"/incidents/{incident_id}", headers=headers
    )
    assert response.status_code == 404
