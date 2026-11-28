
import os

from langchain_aws import ChatBedrockConverse
from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

from app.database import SessionLocal
from app.models import Backup
from app.recovery_service import preview_restore


# List backups for a specific GitHub repository
@tool
def list_backups(owner: str, repo: str):
    """List all saved backups for a GitHub repository."""
    db = SessionLocal()

    try:
        backups = (
            db.query(Backup)
            .filter(
                Backup.owner == owner,
                Backup.repo == repo
            )
            .order_by(Backup.created_at.desc())
            .all()
        )

        return [
            {
                "id": backup.id,
                "owner": backup.owner,
                "repo": backup.repo,
                "issue_count": backup.issue_count,
                "created_at": backup.created_at.isoformat()
            }
            for backup in backups
        ]

    finally:
        db.close()


# Return the issue count for a backup
@tool
def count_issues(backup_id: int):
    """Return the number of issues stored in a backup."""
    db = SessionLocal()

    try:
        backup = (
            db.query(Backup)
            .filter(Backup.id == backup_id)
            .first()
        )

        if backup is None:
            return "Backup not found"

        return backup.issue_count

    finally:
        db.close()


# Preview a restore without changing GitHub
@tool
def restore_dry_run(owner: str, repo: str, backup_id: int):
    """Preview restoring a backup without modifying GitHub."""
    backup = list_backups.invoke({
        "owner": owner,
        "repo": repo
    })

    matching_backup = next(
        (
            item for item in backup
            if item["id"] == backup_id
        ),
        None
    )

    if matching_backup is None:
        return "Backup does not belong to this repository"

    return preview_restore(backup_id)


# Build the LangGraph agent using the selected language model
def build_agent():
    provider = os.getenv("LLM_PROVIDER", "bedrock").lower()

    if provider == "bedrock":
        model = ChatBedrockConverse(
            model="amazon.nova-lite-v1:0",
            region_name=os.getenv("AWS_REGION", "ap-southeast-2"),
            temperature=0
        )

    elif provider == "ollama":
        model = ChatOllama(
            model="llama3.1",
            temperature=0
        )

    else:
        raise ValueError("Unsupported LLM_PROVIDER")

    tools = [
        list_backups,
        count_issues,
        restore_dry_run
    ]

    return create_react_agent(model, tools)
