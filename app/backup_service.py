from datetime import datetime, timezone

from app.github_client import get_user, get_repos, get_issues
from app.s3_storage import upload_json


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

    backup_data = {
        "owner": owner,
        "repository": repo,
        "backup_time": datetime.now(timezone.utc).isoformat(),
        "github_user": user["login"],
        "repository_details": repository,
        "issues": issues
    }

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    s3_key = f"backups/{owner}/{repo}/{timestamp}.json"

    upload_json(s3_key, backup_data)

    return {
        "message": "Backup uploaded successfully",
        "s3_key": s3_key,
        "issue_count": len(issues)
    }


