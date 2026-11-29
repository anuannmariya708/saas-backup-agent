
import pytest
from botocore.exceptions import ClientError

from app.config import S3_BUCKET_NAME
from app.s3_storage import (
    upload_json,
    download_json,
    list_keys,
    check_bucket_access
)


# Test whether upload_json calls S3 with the correct data
def test_upload_json(mocker):
    sample_data = {
        "repository": "test-repo",
        "issues": []
    }

    mock_upload = mocker.patch(
        "app.s3_storage.s3_client.put_object"
    )

    result = upload_json("test/backup.json", sample_data)

    assert result == "test/backup.json"
    mock_upload.assert_called_once()

    call_arguments = mock_upload.call_args.kwargs

    assert call_arguments["Bucket"] == S3_BUCKET_NAME
    assert call_arguments["Key"] == "test/backup.json"
    assert call_arguments["ContentType"] == "application/json"


# Test whether download_json retrieves and decodes JSON from S3
def test_download_json(mocker):
    sample_data = {
        "repository": "test-repo",
        "issues": []
    }

    mock_response = {
        "Body": mocker.Mock()
    }

    mock_response["Body"].read.return_value = (
        b'{"repository": "test-repo", "issues": []}'
    )

    mock_download = mocker.patch(
        "app.s3_storage.s3_client.get_object",
        return_value=mock_response
    )

    result = download_json("test/backup.json")

    assert result == sample_data

    mock_download.assert_called_once_with(
        Bucket=S3_BUCKET_NAME,
        Key="test/backup.json"
    )


# Test whether list_keys returns object keys from S3
def test_list_keys(mocker):
    mock_response = {
        "Contents": [
            {"Key": "test/backup1.json"},
            {"Key": "test/backup2.json"}
        ],
        "IsTruncated": False
    }

    mock_list = mocker.patch(
        "app.s3_storage.s3_client.list_objects_v2",
        return_value=mock_response
    )

    result = list_keys()

    assert result == [
        "test/backup1.json",
        "test/backup2.json"
    ]

    mock_list.assert_called_once()


# Test whether list_keys fetches multiple pages
def test_list_keys_pagination(mocker):
    mock_list = mocker.patch(
        "app.s3_storage.s3_client.list_objects_v2",
        side_effect=[
            {
                "Contents": [{"Key": "backup1.json"}],
                "IsTruncated": True,
                "NextContinuationToken": "next-page"
            },
            {
                "Contents": [{"Key": "backup2.json"}],
                "IsTruncated": False
            }
        ]
    )

    result = list_keys()

    assert result == ["backup1.json", "backup2.json"]
    assert mock_list.call_count == 2

    second_call = mock_list.call_args_list[1].kwargs
    assert second_call["ContinuationToken"] == "next-page"


# Test whether upload_json handles S3 errors
def test_upload_json_error(mocker):
    mocker.patch(
        "app.s3_storage.s3_client.put_object",
        side_effect=ClientError(
            {
                "Error": {
                    "Code": "AccessDenied",
                    "Message": "Access denied"
                }
            },
            "PutObject"
        )
    )

    with pytest.raises(
        RuntimeError,
        match="Failed to upload backup"
    ):
        upload_json("test/backup.json", {"issues": []})


# Test whether download_json handles S3 errors
def test_download_json_error(mocker):
    mocker.patch(
        "app.s3_storage.s3_client.get_object",
        side_effect=ClientError(
            {
                "Error": {
                    "Code": "NoSuchKey",
                    "Message": "Object not found"
                }
            },
            "GetObject"
        )
    )

    with pytest.raises(
        RuntimeError,
        match="Failed to download backup"
    ):
        download_json("test/missing.json")


# Test whether check_bucket_access calls S3 correctly
def test_check_bucket_access(mocker):
    mock_list = mocker.patch(
        "app.s3_storage.s3_client.list_objects_v2",
        return_value={"Contents": []}
    )

    result = check_bucket_access()

    assert result == {"Contents": []}

    mock_list.assert_called_once_with(
        Bucket=S3_BUCKET_NAME,
        MaxKeys=5
    )
