
import boto3
import json
from botocore.exceptions import ClientError, BotoCoreError

from app.config import AWS_REGION, S3_BUCKET_NAME


# Create an S3 client to communicate with AWS
s3_client = boto3.client(
    "s3",
    region_name=AWS_REGION
)


# Check whether our application can access the S3 bucket
def check_bucket_access():
    response = s3_client.list_objects_v2(
        Bucket=S3_BUCKET_NAME,
        MaxKeys=5
    )

    return response




# Upload Python data as a JSON object to S3
def upload_json(key: str, data: dict):
    json_data = json.dumps(data, indent=4)

    try:
        s3_client.put_object(
            Bucket=S3_BUCKET_NAME,
            Key=key,
            Body=json_data,
            ContentType="application/json"
        )

        return key

    except (ClientError, BotoCoreError) as error:
        raise RuntimeError(
            f"Failed to upload backup to S3: {error}"
        ) from error






# Download a JSON object from S3 and convert it into Python data
def download_json(key: str):
    try:
        response = s3_client.get_object(
            Bucket=S3_BUCKET_NAME,
            Key=key
        )

        json_data = response["Body"].read().decode("utf-8")

        return json.loads(json_data)

    except (ClientError, BotoCoreError) as error:
        raise RuntimeError(
            f"Failed to download backup from S3: {error}"
        ) from error






# List all object keys stored in our S3 bucket
def list_keys():
    all_keys = []
    continuation_token = None

    try:
        while True:
            params = {
                "Bucket": S3_BUCKET_NAME
            }

            if continuation_token:
                params["ContinuationToken"] = continuation_token

            response = s3_client.list_objects_v2(**params)

            objects = response.get("Contents", [])

            for obj in objects:
                all_keys.append(obj["Key"])

            if not response.get("IsTruncated"):
                break

            continuation_token = response["NextContinuationToken"]

        return all_keys

    except (ClientError, BotoCoreError) as error:
        raise RuntimeError(
            f"Failed to list S3 objects: {error}"
        ) from error


