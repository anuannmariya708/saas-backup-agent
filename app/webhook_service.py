
import hashlib
import hmac

from app.config import GITHUB_WEBHOOK_SECRET


def verify_signature(payload: bytes, signature: str) -> bool:
    """Verify that the webhook request came from GitHub."""

    if not GITHUB_WEBHOOK_SECRET or not signature:
        return False

    expected_signature = "sha256=" + hmac.new(
        GITHUB_WEBHOOK_SECRET.encode("utf-8"),
        payload,
        hashlib.sha256
    ).hexdigest()

    return hmac.compare_digest(expected_signature, signature)


def process_webhook(event: str, payload: dict):
    """Process supported GitHub webhook events."""

    repository = payload.get("repository", {})
    full_name = repository.get("full_name")

    if event == "push":
        return {
            "message": "GitHub push event received successfully",
            "event": event,
            "repository": full_name,
            "ref": payload.get("ref")
        }

    if event == "issues":
        action = payload.get("action")

        if action not in ["opened", "edited", "closed"]:
            return {
                "message": "Issue action ignored",
                "action": action
            }

        issue = payload.get("issue", {})

        return {
            "message": "GitHub issue event received successfully",
            "event": event,
            "action": action,
            "repository": full_name,
            "issue_number": issue.get("number"),
            "issue_title": issue.get("title")
        }

    return {
        "message": "Event received but not processed",
        "event": event
    }
