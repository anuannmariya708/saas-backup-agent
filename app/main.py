
from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from urllib.parse import urlencode
import secrets
import httpx
from fastapi import Query

from app.github_client import get_user, get_repos, get_issues

from app.backup_service import create_backup

from sqlalchemy.orm import Session
from fastapi import Depends

from app.database import get_db, SessionLocal
from app.models import Backup, User

from app.recovery_service import preview_restore, restore_backup

import json
from fastapi import Request

from app.webhook_service import verify_signature, process_webhook

from app.graph_db import get_repo_graph

from app.agent import build_agent
from pydantic import BaseModel


from app.config import (
    GITHUB_CLIENT_ID,
    GITHUB_CLIENT_SECRET,
    GITHUB_REDIRECT_URI,
    GITHUB_WEBHOOK_SECRET
)

app = FastAPI(
    title="SaaS Backup and Recovery Agent",
    description="""
## GitHub Authentication

[Login with GitHub](http://16.179.115.145:8000/auth/login)

Connect your GitHub account before using the repository backup endpoints.
"""
)

app.swagger_ui_init_oauth = {
    "clientId": GITHUB_CLIENT_ID,
}

# Temporarily store OAuth states during login
oauth_states = set()

# Temporary storage for local development only
user_tokens = {}


# Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "ok"}


# Redirect the user to GitHub for authorization
@app.get("/auth/login")
def github_login():

    if not GITHUB_CLIENT_ID or not GITHUB_REDIRECT_URI:
        raise HTTPException(
            status_code=500,
            detail="GitHub OAuth configuration is missing"
        )

    # Generate a random state to protect against CSRF attacks
    state = secrets.token_urlsafe(32)
    oauth_states.add(state)

    # Parameters required by GitHub
    params = {
        "client_id": GITHUB_CLIENT_ID,
        "redirect_uri": GITHUB_REDIRECT_URI,
        "scope": "read:user public_repo",
        "state": state
    }

    # Build GitHub authorization URL
    github_url = (
        "https://github.com/login/oauth/authorize?"
        + urlencode(params)
    )

    return RedirectResponse(url=github_url)




# Handle the callback from GitHub
@app.get("/auth/callback")
def github_callback(
    code: str = Query(None),
    state: str = Query(None),
    error: str = Query(None)
):
    # Check whether the user denied authorization
    if error:
        raise HTTPException(
            status_code=400,
            detail="GitHub authorization was denied"
        )

    # Validate the state to protect against CSRF
    if not state or state not in oauth_states:
        raise HTTPException(
            status_code=400,
            detail="Invalid OAuth state"
        )

    # Remove the state after validation
    oauth_states.remove(state)

    if not code:
        raise HTTPException(
            status_code=400,
            detail="Authorization code is missing"
        )

    # Exchange the authorization code for an access token
    token_url = "https://github.com/login/oauth/access_token"

    payload = {
        "client_id": GITHUB_CLIENT_ID,
        "client_secret": GITHUB_CLIENT_SECRET,
        "code": code,
        "redirect_uri": GITHUB_REDIRECT_URI
    }

    headers = {
        "Accept": "application/json"
    }

    try:
        response = httpx.post(
            token_url,
            data=payload,
            headers=headers,
            timeout=10.0
        )
        response.raise_for_status()
        token_data = response.json()

        if "error" in token_data or "access_token" not in token_data:
            raise HTTPException(
                status_code=400,
                detail="Could not obtain GitHub access token"
            )

        access_token = token_data["access_token"]

        # Get the GitHub user's profile
        user_response = httpx.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Accept": "application/vnd.github+json"
            },
            timeout=10.0
        )
        user_response.raise_for_status()

        github_user = user_response.json()
        username = github_user["login"]

        # Save or update the GitHub user in PostgreSQL
        db = SessionLocal()
        try:
            github_id = github_user["id"]
            db_user = db.query(User).filter(
                User.github_id == github_id
            ).first()

            if db_user:
                db_user.github_username = username
                db_user.access_token = access_token
            else:
                db_user = User(
                    github_id=github_id,
                    github_username=username,
                    access_token=access_token
                )
                db.add(db_user)

            db.commit()
            db.refresh(db_user)
        except Exception:
            db.rollback()
            raise HTTPException(
                status_code=500,
                detail="Could not save GitHub user"
            )
        finally:
            db.close()

        # Keep temporary storage for existing endpoints during migration
        user_tokens[username] = {
            "access_token": access_token,
            "refresh_token": token_data.get("refresh_token")
        }

        return {
            "message": "GitHub connected successfully",
            "github_username": username
        }

    except httpx.HTTPError:
        raise HTTPException(
            status_code=502,
            detail="Unable to communicate with GitHub"
        )





@app.get("/test-github-user")
def test_github_user():
    token = user_tokens.get("anuannmariya708")

    if not token:
        raise HTTPException(
            status_code=401,
            detail="Please connect GitHub first"
        )

    return get_user(token["access_token"])






# Return repositories accessible to the connected GitHub user
@app.get("/github/repos")
def github_repositories():
    token_data = user_tokens.get("anuannmariya708")

    if not token_data:
        raise HTTPException(
            status_code=401,
            detail="Please connect GitHub first"
        )

    repos = get_repos(token_data["access_token"])

    return {
        "total_repositories": len(repos),
        "repositories": [
            {
                "name": repo["name"],
                "full_name": repo["full_name"],
                "private": repo["private"]
            }
            for repo in repos
        ]
    }






# Return issues from a specific GitHub repository
@app.get("/github/repos/{owner}/{repo}/issues")
def github_issues(owner: str, repo: str):
    token_data = user_tokens.get("anuannmariya708")

    if not token_data:
        raise HTTPException(
            status_code=401,
            detail="Please connect GitHub first"
        )

    issues = get_issues(
        token_data["access_token"],
        owner,
        repo
    )

    return {
        "total_issues": len(issues),
        "issues": [
            {
                "number": issue["number"],
                "title": issue["title"],
                "state": issue["state"],
                "html_url": issue["html_url"]
            }
            for issue in issues
        ]
    }





# Create a backup of a GitHub repository
@app.post("/backup/{owner}/{repo}")
def backup_repository(owner: str, repo: str):
    token_data = user_tokens.get("anuannmariya708")

    if not token_data:
        raise HTTPException(
            status_code=401,
            detail="Please connect GitHub first"
        )

    try:
        result = create_backup(
            token_data["access_token"],
            owner,
            repo
        )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )


# Return all backup records stored in PostgreSQL
@app.get("/backups")
def list_backups(db: Session = Depends(get_db)):

    backups = (
        db.query(Backup)
        .order_by(Backup.created_at.desc())
        .all()
    )

    return {
        "total_backups": len(backups),
        "backups": [
            {
                "id": backup.id,
                "owner": backup.owner,
                "repo": backup.repo,
                "s3_key": backup.s3_key,
                "issue_count": backup.issue_count,
                "created_at": backup.created_at
            }
            for backup in backups
        ]
    }

# Preview the recovery of a selected backup
@app.get("/restore/{backup_id}/preview")
def restore_preview(backup_id: int):
    token_data = user_tokens.get("anuannmariya708")

    if not token_data:
        raise HTTPException(status_code=401, detail="Please connect GitHub first")

    try:
        return preview_restore(backup_id, token_data["access_token"])
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=502, detail=str(error))


# Restore missing issues only when explicitly confirmed
@app.post("/restore/{backup_id}")
def restore_repository(backup_id: int, dry_run: bool = True):
    token_data = user_tokens.get("anuannmariya708")

    if not token_data:
        raise HTTPException(status_code=401, detail="Please connect GitHub first")

    try:
        if dry_run:
            return preview_restore(backup_id, token_data["access_token"])

        return restore_backup(backup_id, token_data["access_token"])
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=502, detail=str(error))


@app.post("/webhooks/github")
async def github_webhook(request: Request):
    body = await request.body()

    signature = request.headers.get("x-hub-signature-256")
    event = request.headers.get("x-github-event")

    signature_valid = verify_signature(body, signature)

    print(
         f"Webhook signature check: valid={signature_valid}, "
         f"secret_present={bool(GITHUB_WEBHOOK_SECRET)}, "
         f"signature_present={bool(signature)}"
    )

    if not signature_valid:
       raise HTTPException(
            status_code=401,
            detail="Invalid webhook signature"
    )
    try:
        payload = json.loads(body)
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=400,
            detail="Invalid JSON payload"
        )

    result = process_webhook(event, payload)

    if event in ["push", "issues"]:
        repository = payload.get("repository", {})
        full_name = repository.get("full_name")

        if not full_name:
            raise HTTPException(
                status_code=400,
                detail="Repository information is missing"
            )

        owner, repo = full_name.split("/", 1)

        token_data = user_tokens.get("anuannmariya708")

        if not token_data:
            raise HTTPException(
                status_code=401,
                detail="Please connect GitHub first"
            )

        backup_result = create_backup(
            token_data["access_token"],
            owner,
            repo
        )

        result["backup"] = backup_result

    return result


# Return repository and issue relationships from Neo4j
@app.get("/graph/{owner}/{repo}")
def repository_graph(owner: str, repo: str):

    try:
        graph_data = get_repo_graph(owner, repo)

        return {
            "owner": owner,
            "repo": repo,
            "total_issues": len(graph_data),
            "issues": graph_data
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Could not retrieve graph data: {str(error)}"
        )


    # Request format for the AI agent chat endpoint
class AgentChatRequest(BaseModel):
    message: str


# Send a message to the LangGraph agent
@app.post("/agent/chat")
def agent_chat(request: AgentChatRequest):

    try:
        agent = build_agent()

        result = agent.invoke({
            "messages": [
                {"role": "user", "content": request.message}
            ]
        })

        answer = result["messages"][-1].content

        return {
            "message": request.message,
            "answer": answer
        }

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Agent request failed: {str(error)}"
        )