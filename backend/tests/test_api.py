
import pytest
from fastapi.testclient import TestClient

from main import app
import services.escalation_service as escalation_service
import services.progress_service as progress_service


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_emergency_safety_alert(client):
    response = client.post(
        "/safety-alert",
        json={"message": "I have chest pain"}
    )

    assert response.status_code == 200
    assert response.json()["level"] == "emergency"


def test_empty_safety_message(client):
    response = client.post(
        "/safety-alert",
        json={"message": ""}
    )

    assert response.status_code == 400


def test_escalation_and_analytics(client, tmp_path, monkeypatch):
    database = tmp_path / "test_escalation.db"

    monkeypatch.setattr(
        escalation_service,
        "DATABASE",
        str(database)
    )

    response = client.post(
        "/escalate",
        json={
            "question": "I need help understanding my instructions.",
            "language": "English"
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "Pending review"

    analytics = client.get("/analytics/summary")

    assert analytics.status_code == 200
    assert analytics.json()["analytics"]["total_escalations"] == 1


def test_recovery_progress(client, tmp_path, monkeypatch):
    database = tmp_path / "test_progress.db"

    monkeypatch.setattr(
        progress_service,
        "DATABASE",
        str(database)
    )

    response = client.post(
        "/progress/tasks",
        json={
            "task_name": "Attend follow-up appointment",
            "description": "Attend the scheduled appointment."
        }
    )

    assert response.status_code == 200

    task_id = response.json()["task"]["task_id"]

    tasks = client.get("/progress/tasks")

    assert tasks.status_code == 200
    assert len(tasks.json()["tasks"]) == 1

    update = client.patch(
        f"/progress/tasks/{task_id}",
        json={"status": "Completed"}
    )

    assert update.status_code == 200

    summary = client.get("/progress/summary")

    assert summary.status_code == 200
    assert summary.json()["progress"]["completed_tasks"] == 1
    assert summary.json()["progress"]["completion_percentage"] == 100.0


def test_view_care_team_escalations(client, tmp_path, monkeypatch):
    database = tmp_path / "test_escalation_view.db"
    monkeypatch.setattr(escalation_service, "DATABASE", str(database))

    # Create a test ticket
    response = client.post(
        "/escalate",
        json={
            "question": "When should I take my medicine?",
            "language": "English"
        }
    )

    assert response.status_code == 200

    # View all tickets
    tickets_response = client.get("/care-team/escalations")

    assert tickets_response.status_code == 200
    assert tickets_response.json()["total_tickets"] == 1


def test_update_care_team_ticket_status(client, tmp_path, monkeypatch):
    database = tmp_path / "test_escalation_update.db"
    monkeypatch.setattr(escalation_service, "DATABASE", str(database))

    # Create a test ticket
    response = client.post(
        "/escalate",
        json={
            "question": "I have a question about recovery.",
            "language": "English"
        }
    )

    ticket_id = response.json()["ticket_id"]

    # Mark ticket as reviewed
    update_response = client.patch(
        f"/care-team/escalations/{ticket_id}",
        json={"status": "Reviewed"}
    )

    assert update_response.status_code == 200
    assert update_response.json()["status"] == "Reviewed"
