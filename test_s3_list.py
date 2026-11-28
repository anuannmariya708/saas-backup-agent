
from app.s3_storage import list_keys

# Retrieve all object keys from our S3 bucket
keys = list_keys()

print("Files stored in S3:")

for key in keys:
    print(key)
