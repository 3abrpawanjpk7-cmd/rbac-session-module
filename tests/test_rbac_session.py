from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_admin_flow_and_rotation():
    r = client.post("/login", json={"email": "admin@example.com", "password": "secret"})
    assert r.status_code == 200
    assert client.get("/me").status_code == 200
    assert client.get("/reports").status_code == 200
    assert client.delete("/users/1").status_code == 200
    assert client.post("/rotate").status_code == 200
    assert client.post("/logout").status_code == 200
    assert client.get("/me").status_code == 401


def test_viewer_denied_delete():
    client.cookies.clear()
    r = client.post("/login", json={"email": "viewer@example.com", "password": "secret"})
    assert r.status_code == 200
    assert client.get("/reports").status_code == 200
    assert client.delete("/users/1").status_code == 403

