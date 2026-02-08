import requests
import os
import redis

# ---- External Services ----
EMBEDDING_URL = os.getenv(
    "EMBEDDING_URL",
    "http://embedding-service:8000/embed"
)

VECTOR_ADD_URL = os.getenv(
    "VECTOR_ADD_URL",
    "http://vector-search-service:8000/add"
)

# ---- Redis ----
redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "redis"),
    port=6379,
    decode_responses=True
)

# ---- Embedding ----
def get_embedding(text: str):
    r = requests.post(EMBEDDING_URL, json={"text": text})
    r.raise_for_status()
    return r.json()["embedding"]

# ---- Resume Versioning ----
def get_next_resume_version(candidate_id: str) -> int:
    """
    Atomically increments resume version per candidate.
    """
    return redis_client.incr(f"resume_version:{candidate_id}")

# ---- Vector DB ----
def add_to_vector_db(vector, metadata: dict):
    r = requests.post(
        VECTOR_ADD_URL,
        json={
            "vector": vector,
            "metadata": metadata
        }
    )
    r.raise_for_status()
