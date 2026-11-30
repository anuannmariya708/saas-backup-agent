from datetime import datetime, timezone

from app.github_client import get_user, get_repos, get_issues
from app.s3_storage import upload_json
from app.database import SessionLocal
from app.models import Backup, User

from app.graph_db import save_repo_graph


# Create a backup of a GitHub repository and its issues
def create_backup(token: str, owner: str, repo: str):
    user = get_user(token)

    repositories = get_repos(token)

    repository = next(
        (
            item for item in repositories
            if item["full_name"].lower() == f"{owner}/{repo}".lower()
        ),
        None
    )

    if repository is None:
        raise ValueError("Repository not found or not accessible")

    issues = get_issues(token, owner, repo)

    backup_time = datetime.now(timezone.utc)

    backup_data = {
        "owner": owner,
        "repository": repo,
        "backup_time": backup_time.isoformat(),
        "github_user": user["login"],
        "repository_details": repository,
        "issues": issues
    }

    timestamp = backup_time.strftime("%Y%m%dT%H%M%SZ")
    s3_key = f"backups/{owner}/{repo}/{timestamp}.json"

    # First, upload the backup data to S3
    upload_json(s3_key, backup_data)

    # Then, save backup metadata in PostgreSQL
    db = SessionLocal()

    try:
        db_user = db.query(User).filter(
            User.github_username == user["login"]
        ).first()

        if db_user is None:
            raise ValueError("GitHub user is not registered")

        backup_record = Backup(
            user_id=db_user.id,
            owner=owner,
            repo=repo,
            s3_key=s3_key,
            issue_count=len(issues),
            created_at=backup_time
        )

        db.add(backup_record)
        db.commit()
        db.refresh(backup_record)

                # Save repository and issue relationships in Neo4j
        try:
            save_repo_graph(owner, repo, issues)
        except Exception as error:
            print(f"Neo4j graph update failed: {error}")

        return {
            "message": "Backup uploaded successfully",
            "backup_id": backup_record.id,
            "s3_key": s3_key,
            "issue_count": len(issues)
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()