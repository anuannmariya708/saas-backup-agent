
import pytest

from app import recovery_service


def test_preview_restore_success(mocker):
    mocker.patch(
        "app.recovery_service.get_backup_record",
        return_value={
            "id": 1,
            "owner": "testuser",
            "repo": "test-repo",
            "s3_key": "backups/testuser/test-repo/backup.json",
            "issue_count": 1,
            "created_at": None
        }
    )

    mocker.patch(
        "app.recovery_service.download_json",
        return_value={
            "owner": "testuser",
            "repository": "test-repo",
            "backup_time": "2026-11-28T00:00:00Z",
            "github_user": "testuser",
            "repository_details": {},
            "issues": [{"number": 1, "title": "Test issue"}]
        }
    )

    result = recovery_service.preview_restore(1)

    assert result["dry_run"] is True
    assert result["backup_id"] == 1
    assert result["issues_to_restore"] == 1


def test_preview_restore_backup_not_found(mocker):
    mocker.patch(
        "app.recovery_service.get_backup_record",
        side_effect=ValueError("Backup record not found")
    )

    with pytest.raises(ValueError, match="Backup record not found"):
        recovery_service.preview_restore(999)


def test_preview_restore_invalid_format(mocker):
    mocker.patch(
        "app.recovery_service.get_backup_record",
        return_value={
            "id": 1,
            "owner": "testuser",
            "repo": "test-repo",
            "s3_key": "backup.json"
        }
    )

    mocker.patch(
        "app.recovery_service.download_json",
        return_value=["invalid", "backup"]
    )

    with pytest.raises(ValueError, match="Invalid backup format"):
        recovery_service.preview_restore(1)


def test_preview_restore_metadata_mismatch(mocker):
    mocker.patch(
        "app.recovery_service.get_backup_record",
        return_value={
            "id": 1,
            "owner": "testuser",
            "repo": "test-repo",
            "s3_key": "backup.json"
        }
    )

    mocker.patch(
        "app.recovery_service.download_json",
        return_value={
            "owner": "another-user",
            "repository": "test-repo",
            "backup_time": "2026-11-28T00:00:00Z",
            "github_user": "testuser",
            "repository_details": {},
            "issues": []
        }
    )

    with pytest.raises(ValueError, match="metadata does not match"):
        recovery_service.preview_restore(1)
