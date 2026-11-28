
# Stage 5 — GitHub Webhooks

## 1. What is a GitHub webhook?

A GitHub webhook sends an HTTP request to our FastAPI application when an event happens in a repository.

Our application listens at:

`POST /webhooks/github`

We use webhooks to respond automatically to GitHub repository events and trigger backups.

## 2. How does signature verification work?

GitHub sends a signature in the `X-Hub-Signature-256` header.

Our application:

1. Reads the original webhook request body.
2. Uses the `GITHUB_WEBHOOK_SECRET` from the `.env` file.
3. Calculates an HMAC SHA256 signature.
4. Compares the calculated signature with GitHub's signature using `hmac.compare_digest()`.
5. Rejects the request if the signatures do not match.

This helps prevent unauthorized requests from pretending to be GitHub.

## 3. Why is the webhook secret important?

The secret is shared between GitHub and our application.

It is used to verify that incoming webhook requests are authentic.

The secret must never be committed to GitHub or exposed publicly.

It is stored in the `.env` file and excluded from Git using `.gitignore`.

## 4. What happens when an event arrives?

The webhook endpoint receives the event and verifies its signature.

Our application supports two GitHub events:

1. `issues` — triggered when an issue is opened, edited or closed.
2. `push` — triggered when code is pushed to a repository.

For both supported events:

1. The application extracts the repository owner and name.
2. It retrieves the stored GitHub access token.
3. It calls the `create_backup()` function.
4. Repository information and issues are collected from GitHub.
5. The backup data is uploaded to Amazon S3.
6. Backup metadata is saved in PostgreSQL.
7. Repository and issue relationships are updated in Neo4j.

Unsupported events are received but not processed.

## 5. How did we test it?

We performed the following tests:

- Tested valid webhook signatures.
- Tested invalid webhook signatures.
- Tested missing webhook secrets.
- Tested issue event processing.
- Tested push event processing.
- Tested unsupported event handling.
- Tested the FastAPI webhook endpoint with valid signatures.
- Tested the endpoint with invalid signatures.
- Tested that an issue webhook triggers backup creation.
- Tested that a push webhook triggers backup creation.
- Added a GitHub webhook to the repository.
- Created a test issue and checked the delivery response.
- Confirmed successful HTTP 200 responses during GitHub webhook testing.
- Ran the complete pytest suite: 22 tests passed.

Backup creation was tested using mocked functions to avoid making real external requests during automated tests.

## 6. Important configuration

The webhook secret is stored in `.env`:

`GITHUB_WEBHOOK_SECRET`

The public webhook URL used for local testing was provided by Cloudflare Tunnel.

The webhook endpoint is:

`POST /webhooks/github`

GitHub sends the event type through the `X-GitHub-Event` header and the signature through the `X-Hub-Signature-256` header.

## 7. What I learned

GitHub webhooks allow applications to react automatically to repository events instead of repeatedly polling the GitHub API.

HMAC SHA256 signature verification helps ensure that incoming webhook requests are authentic.

I also learned how to connect GitHub webhook events with an automated backup workflow.

Our application can now trigger repository backups automatically when GitHub sends supported push or issue events.

This makes the backup process more event-driven and reduces the need for manual backup requests.

## 8. Important implementation note

The current local-development implementation retrieves the GitHub access token from an in-memory dictionary.

This is suitable for local testing, but the token storage should be replaced with a persistent and secure approach before production deployment.
