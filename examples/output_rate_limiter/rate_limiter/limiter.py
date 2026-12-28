"""Multi-client rate limiter."""
from typing import Dict
from rate_limiter.bucket import TokenBucket

class RateLimiter:
    def __init__(self, default_capacity: float = 10.0, default_rate: float = 2.0):
        self.default_capacity = default_capacity
        self.default_rate = default_rate
        self.buckets: Dict[str, TokenBucket] = {}

    def _get_bucket(self, client_id: str) -> TokenBucket:
        if client_id not in self.buckets:
            self.buckets[client_id] = TokenBucket(self.default_capacity, self.default_rate)
        return self.buckets[client_id]

    def allow_request(self, client_id: str, cost: float = 1.0) -> bool:
        bucket = self._get_bucket(client_id)
        return bucket.consume(cost)

    def reset(self, client_id: str) -> None:
        if client_id in self.buckets:
            del self.buckets[client_id]