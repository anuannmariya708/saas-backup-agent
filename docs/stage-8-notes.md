
# Stage 8 — Automated Testing

## 1. Objective

The objective of this stage is to test the important functionality of the SaaS Backup and Recovery Agent.

Automated tests help identify errors and ensure that the application behaves as expected.

We use pytest and pytest-mock to run tests and mock external dependencies.

## 2. Testing Frameworks

- pytest — Python testing framework.
- pytest-mock — Provides mocking support for tests.
- FastAPI TestClient — Used to test API endpoints.

## 3. Test Files

The project contains the following test files:

### test_backup_service.py

Tests the backup service.

- Tests whether backup metadata is saved correctly.
- Tests whether the database rollback happens when a database error occurs.

### test_recovery_service.py

Tests the recovery service.

- Tests successful restore previews.
- Tests missing backup records.
- Tests invalid backup formats.
- Tests backup metadata mismatches.

### test_s3_storage.py

Tests Amazon S3 storage operations.

- Tests uploading JSON data.
- Tests downloading JSON data.
- Tests listing S3 object keys.
- Tests pagination when listing keys.
- Tests upload error handling.
- Tests download error handling.
- Tests bucket access.

### test_webhook_service.py

Tests GitHub webhook functionality.

- Tests valid webhook signatures.
- Tests invalid webhook signatures.
- Tests missing webhook secrets.
- Tests issue event processing.
- Tests push event processing.
- Tests unsupported events.
- Tests valid webhook endpoint requests.
- Tests invalid webhook endpoint requests.
- Tests whether issue webhooks trigger backup creation.
- Tests whether push webhooks trigger backup creation.

## 4. Mocking

Mocking is used to replace external services and dependencies during automated testing.

For example:

- GitHub API calls are mocked.
- Amazon S3 operations are mocked.
- Database operations are mocked where required.
- Backup creation is mocked when testing webhook endpoints.

This allows tests to run without making unnecessary real requests to external services.

## 5. Running the Tests

Activate the virtual environment and run:

`python -m pytest -v`

To run only the webhook tests:

`python -m pytest tests/test_webhook_service.py -v`

To see the tests collected without executing them:

`python -m pytest --collect-only -q`

## 6. Test Results

The complete test suite was executed successfully.

Final result:

- Total tests: 22
- Passed: 22
- Failed: 0

All automated tests passed successfully.

## 7. What I Learned

I learned how to write automated tests using pytest.

I also learned how to:

- Test Python functions.
- Test FastAPI endpoints using TestClient.
- Mock external API calls and database operations.
- Test successful operations and error handling.
- Verify GitHub webhook signatures.
- Test whether webhook events trigger backup creation.

Automated testing helps improve application reliability and makes future code changes safer.
