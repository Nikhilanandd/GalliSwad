import hashlib


def hash_device_identifier(device_id: str) -> str:
    return hashlib.sha256(device_id.encode("utf-8")).hexdigest()
