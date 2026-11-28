
from app.database import SessionLocal
from app.models import Backup
from app.s3_storage import download_json


# Retrieve a backup record using its database ID
def get_backup_record(backup_id: int):
    db = SessionLocal()

    try:
        backup = (
            db.query(Backup)
            .filter(Backup.id == backup_id)
            .first()
        )

        if backup is None:
            raise ValueError("Backup record not found")

        return {
            "id": backup.id,
            "owner": backup.owner,
            "repo": backup.repo,
            "s3_key": backup.s3_key,
            "issue_count": backup.issue_count,
            "created_at": backup.created_at
        }

    finally:
        db.close()


# Generate a restore preview without modifying GitHub
def preview_restore(backup_id: int):
    backup = get_backup_record(backup_id)

    # Download the backup snapshot from S3
    snapshot = download_json(backup["s3_key"])

    # Validate the downloaded snapshot
    required_fields = [
        "owner",
        "repository",
        "backup_time",
        "github_user",
        "repository_details",
        "issues"
    ]

    if not isinstance(snapshot, dict):
        raise ValueError("Invalid backup format")

    if not all(field in snapshot for field in required_fields):
        raise ValueError("Backup snapshot is missing required fields")

    if not isinstance(snapshot["issues"], list):
        raise ValueError("Invalid issues data in backup")

    if (
        snapshot["owner"] != backup["owner"]
        or snapshot["repository"] != backup["repo"]
    ):
        raise ValueError("Backup metadata does not match snapshot")

    # Return a preview only; no GitHub changes are made
    return {
        "message": "Restore dry run completed successfully",
        "dry_run": True,
        "backup_id": backup_id,
        "repository": f'{backup["owner"]}/{backup["repo"]}',
        "backup_time": snapshot["backup_time"],
        "issues_to_restore": len(snapshot["issues"]),
        "restore_actions": [
            "Retrieve repository backup",
            "Validate repository details",
            "Prepare issue data for restoration"
        ]
    }
