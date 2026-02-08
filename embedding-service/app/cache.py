import redis
import hashlib
import json
import os

# -------------------------------------------------
# Redis configuration (K8s-safe)
# -------------------------------------------------
# DO NOT read REDIS_PORT from env
# Kubernetes injects REDIS_PORT as "tcp://ip:port"
# -------------------------------------------------

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = 6379  # hardcoded, always safe

redis_client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    decode_responses=True
)

# -------------------------------------------------
# Cache key
# -------------------------------------------------
def _cache_key(text: str) -> str:
    return "embed:" + hashlib.sha256(text.encode("utf-8")).hexdigest()

# -------------------------------------------------
# Get cached embedding
# -------------------------------------------------
def get_cached_embedding(text: str):
    key = _cache_key(text)
    value = redis_client.get(key)
    if value:
        return json.loads(value)
    return None

# -------------------------------------------------
# Set cached embedding (24h TTL)
# -------------------------------------------------
def set_cached_embedding(text: str, embedding: list[float]):
    key = _cache_key(text)
    redis_client.set(
        key,
        json.dumps(embedding),
        ex=86400  # 24 hours
    )
