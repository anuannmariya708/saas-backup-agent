
from app.s3_storage import download_json

# S3 object key of our previously uploaded backup
key = "test/backup.json"

# Download the backup
backup_data = download_json(key)

# Display the downloaded data
print("Backup downloaded successfully!")
print("Backup contents:")
print(backup_data)
