
from app import backup_service


def test_create_backup_saves_metadata(mocker):
    # Mock GitHub API responses
    mocker.patch(
        "app.backup_service.get_user",
        return_value={"login": "testuser"}
    )

    mocker.patch(
        "app.backup_service.get_repos",
        return_value=[
            {"full_name": "testuser/test-repo"}
        ]
    )

    mocker.patch(
        "app.backup_service.get_issues",
        return_value=[{"number": 1, "title": "Test issue"}]
    )

    # Mock S3 upload
    upload_mock = mocker.patch(
        "app.backup_service.upload_json"
    )

    # Mock database session
    db = mocker.Mock()
    db.refresh.side_effect = lambda record: setattr(
        record, "id", 101
    )

    mocker.patch(
        "app.backup_service.SessionLocal",
        return_value=db
    )

    result = backup_service.create_backup(
        "fake-token",
        "testuser",
        "test-repo"
    )

    # Verify S3 upload
    upload_mock.assert_called_once()

    # Verify database operations
    db.add.assert_called_once()
    db.commit.assert_called_once()
    db.refresh.assert_called_once()
    db.close.assert_called_once()

    saved_record = db.add.call_args[0][0]

    assert saved_record.owner == "testuser"
    assert saved_record.repo == "test-repo"
    assert saved_record.issue_count == 1

    assert result["backup_id"] == 101
    assert result["issue_count"] == 1


def test_create_backup_rolls_back_on_database_error(mocker):
    mocker.patch(
        "app.backup_service.get_user",
        return_value={"login": "testuser"}
    )

    mocker.patch(
        "app.backup_service.get_repos",
        return_value=[
            {"full_name": "testuser/test-repo"}
        ]
    )

    mocker.patch(
        "app.backup_service.get_issues",
        return_value=[]
    )

    mocker.patch("app.backup_service.upload_json")

    db = mocker.Mock()
    db.commit.side_effect = Exception("Database error")

    mocker.patch(
        "app.backup_service.SessionLocal",
        return_value=db
    )

    import pytest

    with pytest.raises(Exception, match="Database error"):
        backup_service.create_backup(
            "fake-token",
            "testuser",
            "test-repo"
        )

    db.rollback.assert_called_once()
    db.close.assert_called_once()
