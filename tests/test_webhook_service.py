
import hashlib
import hmac
import json

from fastapi.testclient import TestClient
from app.main import app

from app import webhook_service


def test_valid_signature(mocker):
    secret = "test-secret"
    mocker.patch.object(
        webhook_service,
        "GITHUB_WEBHOOK_SECRET",
        secret
    )

    body = b'{"action":"opened"}'

    signature = "sha256=" + hmac.new(
        secret.encode(),
        body,
        hashlib.sha256
    ).hexdigest()

    assert webhook_service.verify_signature(body, signature) is True


def test_invalid_signature(mocker):
    mocker.patch.object(
        webhook_service,
        "GITHUB_WEBHOOK_SECRET",
        "test-secret"
    )

    assert webhook_service.verify_signature(
        b'{"action":"opened"}',
        "sha256=invalid"
    ) is False


def test_missing_secret(mocker):
    mocker.patch.object(
        webhook_service,
        "GITHUB_WEBHOOK_SECRET",
        None
    )

    assert webhook_service.verify_signature(
        b'{"action":"opened"}',
        "sha256=anything"
    ) is False


def test_process_issue_event():
    payload = {
        "action": "opened",
        "repository": {
            "full_name": "owner/repo"
        },
        "issue": {
            "number": 5,
            "title": "Test issue"
        }
    }

    result = webhook_service.process_webhook("issues", payload)

    assert result["action"] == "opened"
    assert result["repository"] == "owner/repo"
    assert result["issue_number"] == 5


def test_process_push_event():
    payload = {
        "repository": {
            "full_name": "owner/repo"
        },
        "ref": "refs/heads/main"
    }

    result = webhook_service.process_webhook("push", payload)

    assert result["event"] == "push"
    assert result["repository"] == "owner/repo"


def test_ignore_unsupported_event():
    result = webhook_service.process_webhook(
        "pull_request",
        {}
    )

    assert result["message"] == "Event received but not processed"






client = TestClient(app)


def test_webhook_endpoint_valid_signature(mocker):
    secret = "test-secret"
    mocker.patch(
        "app.webhook_service.GITHUB_WEBHOOK_SECRET",
        secret
    )

    mocker.patch.dict(
        "app.main.user_tokens",
        {
              "anuannmariya708": {
                   "access_token": "fake-token",
                   "refresh_token": None
               }
        }
    )

    mock_backup = mocker.patch(
        "app.main.create_backup",
        return_value={
            "message": "Backup uploaded successfully",
            "backup_id": 1
        }
    )

    payload = {
        "action": "opened",
        "repository": {"full_name": "owner/repo"},
        "issue": {"number": 5, "title": "Test issue"}
    }

    body = json.dumps(payload).encode()

    signature = "sha256=" + hmac.new(
        secret.encode(),
        body,
        hashlib.sha256
    ).hexdigest()

    response = client.post(
        "/webhooks/github",
        content=body,
        headers={
            "x-hub-signature-256": signature,
            "x-github-event": "issues"
        }
    )

    assert response.status_code == 200
    assert response.json()["action"] == "opened"
    assert response.json()["backup"]["backup_id"] == 1

    mock_backup.assert_called_once_with(
         "fake-token",
         "owner",
         "repo"
    )


def test_webhook_endpoint_invalid_signature(mocker):
    mocker.patch(
        "app.webhook_service.GITHUB_WEBHOOK_SECRET",
        "test-secret"
    )

    response = client.post(
        "/webhooks/github",
        content=b'{"action":"opened"}',
        headers={
            "x-hub-signature-256": "sha256=invalid",
            "x-github-event": "issues"
        }
    )

    assert response.status_code == 401


def test_push_webhook_triggers_backup(mocker):
    secret = "test-secret"

    mocker.patch(
        "app.webhook_service.GITHUB_WEBHOOK_SECRET",
        secret
    )

    mocker.patch.dict(
        "app.main.user_tokens",
        {
            "anuannmariya708": {
                "access_token": "fake-token",
                "refresh_token": None
            }
        }
    )

    mock_backup = mocker.patch(
        "app.main.create_backup",
        return_value={
            "message": "Backup uploaded successfully",
            "backup_id": 2
        }
    )

    payload = {
        "ref": "refs/heads/main",
        "repository": {
            "full_name": "owner/repo"
        }
    }

    body = json.dumps(payload).encode()

    signature = "sha256=" + hmac.new(
        secret.encode(),
        body,
        hashlib.sha256
    ).hexdigest()

    response = client.post(
        "/webhooks/github",
        content=body,
        headers={
            "x-hub-signature-256": signature,
            "x-github-event": "push"
        }
    )

    assert response.status_code == 200
    assert response.json()["backup"]["backup_id"] == 2

    mock_backup.assert_called_once_with(
        "fake-token",
        "owner",
        "repo"
    )
