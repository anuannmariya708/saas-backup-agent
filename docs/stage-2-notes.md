# Stage 2 – AWS S3 Backup Storage

## Objective
Integrate Amazon S3 to store and retrieve GitHub repository backups.

## AWS Setup
- Created an S3 bucket.
- Configured private access and server-side encryption.
- Created an IAM user with restricted S3 permissions.
- Stored AWS credentials in the local .env file.

## Implementation
- Created app/s3_storage.py.
- Implemented JSON upload and download.
- Implemented S3 object listing with pagination.
- Added AWS error handling.
- Integrated backup creation with S3 storage.

## Testing
- Tested JSON uploads and downloads.
- Tested object listing and pagination.
- Tested AWS error handling.
- Added automated tests using pytest and mocks.

## Security
- AWS credentials are stored in .env.
- .env is excluded through .gitignore.
- S3 public access is blocked.

## Limitations
- Backup metadata is not yet stored in PostgreSQL.
- Restore functionality is not yet implemented.