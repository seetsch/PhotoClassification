import uuid

import boto3
from botocore.client import Config

from app.config import settings


def _client():
    protocol = "https" if settings.minio_secure else "http"
    return boto3.client(
        "s3",
        endpoint_url=f"{protocol}://{settings.minio_endpoint}",
        aws_access_key_id=settings.minio_access_key,
        aws_secret_access_key=settings.minio_secret_key,
        config=Config(signature_version="s3v4"),
        region_name="us-east-1",
    )


def upload_photo(data: bytes, content_type: str, user_id: int) -> tuple[str, str]:
    key = f"users/{user_id}/{uuid.uuid4().hex}"
    client = _client()
    client.put_object(
        Bucket=settings.minio_bucket,
        Key=key,
        Body=data,
        ContentType=content_type,
    )
    url = f"{settings.minio_public_url.rstrip('/')}/{settings.minio_bucket}/{key}"
    return key, url
