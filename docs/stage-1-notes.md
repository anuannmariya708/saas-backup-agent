
# Stage 1 – GitHub Integration

## 1. Objective

The objective of Stage 1 is to connect the application to GitHub using OAuth authentication and retrieve repository and issue information using the GitHub REST API.

## 2. Technologies Used

- Python 3.11
- FastAPI
- HTTPX
- GitHub REST API
- GitHub OAuth 2.0
- python-dotenv

## 3. GitHub OAuth Authentication

Implemented GitHub OAuth login to allow users to authorize the application.

### Endpoints

- GET /auth/login – Redirects the user to GitHub authorization.
- GET /auth/callback – Receives the authorization code, exchanges it for an access token, and stores the token temporarily in memory.

OAuth state validation is implemented to protect against CSRF attacks.

## 4. GitHub API Integration

Created `github_client.py` to communicate with the GitHub REST API.

### Functions

**get_user(token)**

Fetches the authenticated user's GitHub profile.

**get_repos(token)**

Fetches repositories accessible to the authenticated user.

Pagination is implemented using:
- per_page = 100
- page number incremented after each request
- Stops when an empty page is returned.

**get_issues(token, owner, repo)**

Fetches all issues from a specified repository.

- Retrieves both open and closed issues.
- Implements pagination.
- Filters out pull requests.

## 5. API Endpoints

| Endpoint | Description |
|---|---|
| GET /health | Checks application status |
| GET /auth/login | Starts GitHub OAuth |
| GET /auth/callback | Handles OAuth callback |
| GET /github/repos | Retrieves repositories |
| GET /github/repos/{owner}/{repo}/issues | Retrieves repository issues |

## 6. Testing

Successfully tested:

1. GitHub OAuth login.
2. Fetching authenticated user profile.
3. Fetching repository information.
4. Fetching repository issues.
5. Filtering pull requests from issue results.

Test repository:

`anuannmariya708/saas-backup-agent`

A test issue was created and successfully retrieved.

Example response:

```json
{
  "total_issues": 1,
  "issues": [
    {
      "number": 1,
      "title": "hi",
      "state": "open",
      "html_url": "https://github.com/anuannmariya708/saas-backup-agent/issues/1"
    }
  ]
}
```

## 7. Current Limitations

- Access tokens are stored temporarily in memory.
- Server restarts require GitHub login again.
- Current OAuth scope uses `public_repo`, so private repository access is not yet supported.
- Automated tests have not yet been added.

## 8. Stage 1 Outcome

The application can authenticate with GitHub and retrieve repository and issue information through the GitHub REST API.

This data will be used in the next stage to create backup snapshots and store them in Amazon S3.
