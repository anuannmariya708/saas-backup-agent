
import httpx

# GitHub API base URL
GITHUB_API_URL = "https://api.github.com"


# Fetch the authenticated user's GitHub profile
def get_user(token: str):
    url = f"{GITHUB_API_URL}/user"

    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json"
    }

    response = httpx.get(url, headers=headers, timeout=10.0)
    response.raise_for_status()

    return response.json()



# Fetch all repositories accessible to the authenticated user
def get_repos(token: str):
    url = f"{GITHUB_API_URL}/user/repos"

    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json"
    }

    all_repos = []
    page = 1

    # Keep fetching until GitHub returns an empty page
    while True:
        params = {
            "per_page": 100,
            "page": page
        }

        response = httpx.get(
            url,
            headers=headers,
            params=params,
            timeout=10.0
        )
        response.raise_for_status()

        repos = response.json()

        if not repos:
            break

        all_repos.extend(repos)
        page += 1

    return all_repos



# Fetch all issues from a specific GitHub repository
def get_issues(token: str, owner: str, repo: str):
    url = f"{GITHUB_API_URL}/repos/{owner}/{repo}/issues"

    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json"
    }

    all_issues = []
    page = 1

    # Fetch issues page by page
    while True:
        params = {
            "per_page": 100,
            "page": page,
            "state": "all"
        }

        response = httpx.get(
            url,
            headers=headers,
            params=params,
            timeout=10.0
        )
        response.raise_for_status()

        issues = response.json()

        if not issues:
            break

        # Exclude pull requests returned by the GitHub issues API
        actual_issues = [
            issue for issue in issues
            if "pull_request" not in issue
        ]

        all_issues.extend(actual_issues)
        page += 1

    return all_issues


# Create an issue in a GitHub repository during restoration
def create_issue(token: str, owner: str, repo: str, issue_data: dict):
    url = f"{GITHUB_API_URL}/repos/{owner}/{repo}/issues"

    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json"
    }

    payload = {
        "title": issue_data["title"],
        "body": issue_data.get("body") or "",
        "labels": [
            label["name"] if isinstance(label, dict) else label
            for label in issue_data.get("labels", [])
        ]
    }

    response = httpx.post(
        url,
        headers=headers,
        json=payload,
        timeout=10.0
    )
    response.raise_for_status()

    return response.json()
