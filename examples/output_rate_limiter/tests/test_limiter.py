"""Unit tests for rate_limiter.limiter."""
import pytest
from rate_limiter.limiter import RateLimiter

def test_rate_limiter_multi_clients():
    limiter = RateLimiter(default_capacity=2.0, default_rate=0.5)
    assert limiter.allow_request("client_A") is True
    assert limiter.allow_request("client_A") is True
    assert limiter.allow_request("client_A") is False
    assert limiter.allow_request("client_B") is True

def test_rate_limiter_reset():
    limiter = RateLimiter(default_capacity=1.0, default_rate=0.1)
    assert limiter.allow_request("c1") is True
    assert limiter.allow_request("c1") is False
    limiter.reset("c1")
    assert limiter.allow_request("c1") is True