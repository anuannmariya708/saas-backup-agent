
# Stage 3: PostgreSQL Metadata Integration

## Objective
Integrate PostgreSQL into the SaaS Backup and Recovery Agent to store and retrieve backup metadata.

## Technologies
- PostgreSQL 16
- SQLAlchemy
- psycopg2
- Docker Compose
- pytest

## Implementation

1. Configured PostgreSQL using Docker Compose.
2. Created a SQLAlchemy database engine and session management.
3. Designed a Backup model to store:
   - Backup ID
   - Repository owner
   - Repository name
   - S3 object key
   - Number of issues backed up
   - Backup creation timestamp
4. Integrated PostgreSQL with the backup service.
5. Stored backup metadata after successfully uploading JSON snapshots to Amazon S3.
6. Implemented GET /backups to retrieve backup history.

## Testing

Created unit tests for:
- Successful metadata insertion.
- Database rollback on insertion failure.
- Existing S3 storage operations.

Test results: 9 passed.

## Outcome

The application now stores GitHub repository backup snapshots in Amazon S3 and maintains their metadata in PostgreSQL. Backup history can be retrieved through a REST API endpoint.
