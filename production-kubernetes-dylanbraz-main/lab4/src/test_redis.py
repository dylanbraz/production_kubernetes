import os
import redis.asyncio as aioredis
import asyncio

# Get the Redis URL from the environment variable or use the new URL for testing
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

async def test_redis():
    try:
        # Connect to Redis
        redis = aioredis.from_url(REDIS_URL, encoding="utf8", decode_responses=True)
        
        # Test Redis connection
        await redis.ping()
        print("Redis connection successful")

        # Test set and get operations
        await redis.set("test_key", "test_value")
        value = await redis.get("test_key")
        print(f"Retrieved value from Redis: {value}")

        # Cleanup
        await redis.delete("test_key")
    except Exception as e:
        print(f"Error connecting to Redis: {e}")

asyncio.run(test_redis())
