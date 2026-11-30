import os

from langchain_aws import ChatBedrockConverse
from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

from app.database import SessionLocal
from app.models import Backup


@tool
def list_backups(owner: str = "", repo: str = ""):
    """List recent backups. Owner and repo are optional filters."""
    db = SessionLocal()

    try:
        query = db.query(Backup)

        if owner:
            query = query.filter(Backup.owner == owner)

        if repo:
            query = query.filter(Backup.repo == repo)

        backups = (
            query.order_by(Backup.created_at.desc())
            .limit(10)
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
        count_issues
    ]

    return create_react_agent(model, tools)
