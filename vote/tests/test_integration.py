"""Integration test against a REAL Redis. Skipped automatically if Redis is unreachable.

Uses REDIS_HOST / REDIS_PORT / REDIS_PASSWORD, and a throwaway queue name.
"""
import json
import uuid

import pytest
import redis

from vote_app import create_app, create_redis_client
from vote_app.config import Config


@pytest.fixture
def live():
    cfg = Config.from_env()
    cfg = Config(**{**cfg.__dict__, "redis_queue_name": f"test-votes-{uuid.uuid4()}"})
    client = create_redis_client(cfg)
    try:
        client.ping()
    except redis.RedisError:
        pytest.skip("Redis not reachable")
    yield cfg, client
    client.delete(cfg.redis_queue_name)


def test_vote_lands_in_real_redis(live):
    cfg, client = live
    app = create_app(cfg)
    res = app.test_client().post("/vote", json={"option": "b"})
    assert res.status_code == 202
    msg = json.loads(client.rpop(cfg.redis_queue_name))
    assert msg["option"] == "b"
    assert app.test_client().get("/health").status_code == 200
