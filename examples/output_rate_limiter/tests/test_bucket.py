"""Unit tests for rate_limiter.bucket."""
import time
import pytest
from rate_limiter.bucket import TokenBucket

def test_token_bucket_consume():
    bucket = TokenBucket(capacity=5.0, refill_rate=1.0)
    assert bucket.consume(3.0) is True
    assert bucket.consume(3.0) is False
    assert bucket.available_tokens <= 2.5

def test_token_bucket_refill():
    bucket = TokenBucket(capacity=10.0, refill_rate=100.0)
    bucket.consume(10.0)
    assert bucket.available_tokens < 1.0
    time.sleep(0.05)
    assert bucket.available_tokens >= 4.0