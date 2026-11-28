
# Stage 4: Backup Recovery and Restore Dry Run

## Objective
Implement a recovery workflow that retrieves and validates stored backup snapshots without modifying the original GitHub repository.

## Implementation

1. Retrieved backup metadata from PostgreSQL using backup ID.
2. Retrieved the corresponding JSON snapshot from Amazon S3.
3. Validated the snapshot structure and required fields.
4. Compared snapshot metadata against PostgreSQL records.
5. Implemented GET /restore/{backup_id}/preview.
6. Generated a restore preview without modifying GitHub.

## Testing

Created recovery service unit tests covering:
- Successful restore preview.
- Missing backup records.
- Invalid backup formats.
- Metadata mismatches.

Total tests passed: 13.

## Outcome

The application can retrieve, validate and preview the recovery of GitHub repository backups.
Actual restoration is not yet implemented.
