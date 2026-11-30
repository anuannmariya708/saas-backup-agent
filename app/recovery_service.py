from app.database import SessionLocal
from app.models import Backup
from app.s3_storage import download_json
from app.github_client import get_issues, create_issue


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


def load_snapshot(backup_id: int):
    backup = get_backup_record(backup_id)
    snapshot = download_json(backup["s3_key"])

    required_fields = [
        "owner", "repository", "backup_time",
        "github_user", "repository_details", "issues"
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

    return backup, snapshot


def preview_restore(backup_id: int, token: str):
    backup, snapshot = load_snapshot(backup_id)

    current_issues = get_issues(
        token, backup["owner"], backup["repo"]
    )

    existing = {
        (issue.get("title", "").strip(),
         (issue.get("body") or "").strip())
        for issue in current_issues
    }

    missing = [
        issue for issue in snapshot["issues"]
        if (
            issue.get("title", "").strip(),
            (issue.get("body") or "").strip()
        ) not in existing
    ]

    return {
        "message": "Restore preview completed",
        "dry_run": True,
        "backup_id": backup_id,
        "repository": f'{backup["owner"]}/{backup["repo"]}',
        "backup_time": snapshot["backup_time"],
        "issues_in_backup": len(snapshot["issues"]),
        "issues_to_restore": len(missing),
        "issues_skipped": len(snapshot["issues"]) - len(missing)
    }


def restore_backup(backup_id: int, token: str):
    backup, snapshot = load_snapshot(backup_id)

    current_issues = get_issues(
        token, backup["owner"], backup["repo"]
    )

    existing = {
        (issue.get("title", "").strip(),
         (issue.get("body") or "").strip())
        for issue in current_issues
    }

    restored = 0
    skipped = 0

    for issue in snapshot["issues"]:
        key = (
            issue.get("title", "").strip(),
            (issue.get("body") or "").strip()
        )

        if key in existing:
            skipped += 1
            continue

        created = create_issue(
            token, backup["owner"], backup["repo"], issue
        )

        if issue.get("state") == "closed":
            url = (
                f"https://api.github.com/repos/"
                f"{backup['owner']}/{backup['repo']}/issues/"
                f"{created['number']}"
            )
            import httpx
            response = httpx.patch(
                url,
                headers={
                    "Authorization": f"Bearer {token}",
                    "Accept": "application/vnd.github+json"
                },
                json={"state": "closed"},
                timeout=10.0
            )
            response.raise_for_status()

        existing.add(key)
        restored += 1

    return {
        "message": "Restore completed",
        "dry_run": False,
        "backup_id": backup_id,
        "repository": f'{backup["owner"]}/{backup["repo"]}',
        "issues_restored": restored,
        "issues_skipped": skipped
    }
