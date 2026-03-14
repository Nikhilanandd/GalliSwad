import json
from functools import lru_cache

import redis

from app.core.config import settings


@lru_cache
def get_redis_client() -> redis.Redis | None:
    try:
        return redis.Redis.from_url(settings.redis_url, decode_responses=True)
    except redis.RedisError:
        return None


def get_json(key: str) -> list[dict] | dict | None:
    client = get_redis_client()
    if not client:
        return None
    try:
        payload = client.get(key)
    except redis.RedisError:
        return None
    if not payload:
        return None
    return json.loads(payload)


def set_json(key: str, value: list[dict] | dict, ttl_seconds: int) -> None:
    client = get_redis_client()
    if not client:
        return
    try:
        client.setex(key, ttl_seconds, json.dumps(value, default=str))
    except redis.RedisError:
        return
