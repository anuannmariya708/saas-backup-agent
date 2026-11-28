
from app.s3_storage import download_json

# Key of the actual GitHub backup uploaded to S3
key = "backups/anuannmariya708/saas-backup-agent/20261120T095106Z.json"

# Download the backup
backup_data = download_json(key)

# Display important backup information
print("Backup downloaded successfully!")
print("Owner:", backup_data["owner"])
print("Repository:", backup_data["repository"])
print("GitHub user:", backup_data["github_user"])
print("Issues backed up:", len(backup_data["issues"]))
print("Issue details:", backup_data["issues"])
