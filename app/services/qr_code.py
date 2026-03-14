from pathlib import Path

import qrcode

from app.core.config import settings


def generate_stall_qr_code(stall_id: str) -> str:
    target_url = f"{settings.qr_base_url.rstrip('/')}/{stall_id}"
    qr_dir = settings.media_path / "qr"
    qr_dir.mkdir(parents=True, exist_ok=True)
    file_name = f"{stall_id}.png"
    file_path = qr_dir / file_name

    image = qrcode.make(target_url)
    image.save(file_path)

    return f"{settings.media_url.rstrip('/')}/qr/{file_name}"


def resolve_media_file(url_path: str) -> Path:
    return settings.media_path / url_path.replace(settings.media_url, "").lstrip("/")
