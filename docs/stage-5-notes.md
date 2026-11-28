# Stage 5 — GitHub Webhooks

## 1. What is a GitHub webhook?

A GitHub webhook sends an HTTP request to our FastAPI application when an event happens in a repository.

Our application listens at:

`POST /webhooks/github`

We use webhooks to respond to GitHub repository events.

## 2. How does signature verification work?

GitHub sends a signature in the `X-Hub-Signature-256` header.

Our application:
1. Reads the webhook request body.
2. Uses the `GITHUB_WEBHOOK_SECRET` from the `.env` file.
3. Calculates an HMAC SHA256 signature.
4. Compares the calculated signature with GitHub's signature.
5. Rejects the request if the signatures do not match.

This prevents unauthorized requests from pretending to be GitHub.

## 3. Why is the webhook secret important?

The secret is shared between GitHub and our application.

It must never be committed to GitHub or exposed publicly.

## 4. What happens when an event arrives?

The webhook endpoint receives the event and checks its signature.

For supported events, the application processes the repository information and triggers the backup workflow.

## 5. How did we test it?

- Tested valid webhook signatures.
- Tested invalid webhook signatures.
- Tested the FastAPI webhook endpoint.
- Added a GitHub webhook to the repository.
- Created a test issue and checked the delivery response.
- Confirmed HTTP 200 responses.
- Ran the complete pytest suite: 20 tests passed.

## 6. Important configuration

The webhook secret is stored in `.env`:

`GITHUB_WEBHOOK_SECRET`

The public webhook URL used for local testing was provided by Cloudflare Tunnel.

## 7. What I learned

GitHub webhooks allow applications to react automatically to repository events instead of repeatedly polling the GitHub API.

HMAC SHA256 signature verification helps ensure that incoming webhook requests are authentic.