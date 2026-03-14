import uuid
from io import BytesIO
from pathlib import Path

import boto3
from botocore.client import Config
from fastapi import UploadFile
from PIL import Image

from app.core.config import settings


async def store_upload(upload: UploadFile, folder: str) -> dict:
    content = await upload.read()
    extension = Path(upload.filename or "upload").suffix or ".bin"
    file_name = f"{uuid.uuid4()}{extension}"
    key = f"{folder.strip('/')}/{file_name}"

    width = None
    height = None
    try:
        with Image.open(BytesIO(content)) as image:
            width, height = image.size
    except Exception:
        width = None
        height = None

    if settings.storage_backend == "s3":
        client = boto3.client(
            "s3",
            endpoint_url=settings.s3_endpoint_url or None,
            region_name=settings.s3_region or None,
            aws_access_key_id=settings.s3_access_key_id or None,
            aws_secret_access_key=settings.s3_secret_access_key or None,
            config=Config(signature_version="s3v4"),
        )
        client.put_object(Bucket=settings.s3_bucket, Key=key, Body=content, ContentType=upload.content_type)
        file_path = key
    else:
        destination = settings.media_path / key
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(content)
        file_path = f"{settings.media_url.rstrip('/')}/{key}"

    return {
        "file_path": file_path,
        "content_type": upload.content_type or "application/octet-stream",
        "width": width,
        "height": height,
        "size_bytes": len(content),
    }
