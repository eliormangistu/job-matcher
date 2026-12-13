import redis

from app.core.config import REDIS_URL
from app.core.logger import ServiceLogger


logger = ServiceLogger("redis")

redis_client = redis.Redis.from_url(
    REDIS_URL,
    decode_responses=True,
)
