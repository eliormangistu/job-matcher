from app.integrations.redis.client import redis_client


class RedisService:

    @staticmethod
    def get(key: str):
        return redis_client.get(key)

    @staticmethod
    def set(key: str, value: str, expiration: int | None = None):
        return redis_client.set(
            key,
            value,
            ex=expiration,
        )

    @staticmethod
    def delete(key: str):
        return redis_client.delete(key)

    @staticmethod
    def increment(key: str) -> int:
        return redis_client.incr(key)

    @staticmethod
    def get_ttl(key: str) -> int:
        return redis_client.ttl(key)

    @staticmethod
    def expire(key: str, seconds: int):
        return redis_client.expire(key, seconds)