import uuid
from typing import Tuple

import boto3

from app.core.config import settings


class R2Service:
    def __init__(self) -> None:
        self.session = boto3.session.Session()
        self.client = self.session.client(
            "s3",
            endpoint_url=settings.R2_ENDPOINT_URL,
            aws_access_key_id=settings.R2_ACCESS_KEY_ID,
            aws_secret_access_key=settings.R2_SECRET_ACCESS_KEY,
        )
        self.bucket = settings.R2_BUCKET_NAME

    def upload_file(self, file_bytes: bytes, content_type: str) -> str:
        key = f"uploads/{uuid.uuid4().hex}"
        self.client.put_object(
            Bucket=self.bucket,
            Key=key,
            Body=file_bytes,
            ContentType=content_type,
        )
        return key

    def download_file(self, key: str) -> Tuple[bytes, str]:
        obj = self.client.get_object(Bucket=self.bucket, Key=key)
        return obj["Body"].read(), obj["ContentType"]
