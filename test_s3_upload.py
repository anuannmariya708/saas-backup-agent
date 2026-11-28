
from app.s3_storage import upload_json

# Sample backup data
backup_data = {
    "repository": "saas-backup-agent",
    "issues": [
        {
            "number": 1,
            "title": "hi",
            "state": "open"
        }
    ]
}

# Upload the sample data to S3
key = "test/backup.json"

upload_json(key, backup_data)

print("Backup uploaded successfully!")
print("S3 object key:", key)
