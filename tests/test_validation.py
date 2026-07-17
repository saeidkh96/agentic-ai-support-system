from fastapi.testclient import TestClient

from app.api.main import app


client = TestClient(app)


def test_missing_ticket_text():
    response = client.post(
        "/api/v1/tickets",
        json={
            "ticket_id": "1"
        },
    )

    assert response.status_code == 422


def test_missing_ticket_id():
    response = client.post(
        "/api/v1/tickets",
        json={
            "ticket_text": "My app crashes"
        },
    )

    assert response.status_code == 422


def test_empty_request():
    response = client.post(
        "/api/v1/tickets",
        json={},
    )

    assert response.status_code == 422