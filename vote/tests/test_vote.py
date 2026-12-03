import json

import fakeredis
import pytest
import redis

from vote_app import create_app
from vote_app.config import Config
from vote_app.vote_queue import InvalidVote, validate_option


@pytest.fixture
def fake_redis():
    return fakeredis.FakeRedis(decode_responses=True)


@pytest.fixture
def client(fake_redis):
    app = create_app(Config(), redis_client=fake_redis)
    return app.test_client()


def test_index_renders_labels(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"Cats" in res.data and b"Dogs" in res.data


@pytest.mark.parametrize("option", ["a", "b", " A ", "B"])
def test_vote_json_is_queued(client, fake_redis, option):
    res = client.post("/vote", json={"option": option})
    assert res.status_code == 202
    msg = json.loads(fake_redis.lrange("votes", 0, -1)[0])
    assert msg["option"] == option.strip().lower()
    assert msg["vote_id"] == res.get_json()["vote_id"]
    assert "cast_at" in msg


def test_vote_form_is_queued(client, fake_redis):
    res = client.post("/vote", data={"option": "a"})
    assert res.status_code == 202
    assert fake_redis.llen("votes") == 1


@pytest.mark.parametrize("payload", [{}, {"option": "c"}, {"option": 1}, {"option": ""}, {"option": None}])
def test_invalid_vote_rejected(client, fake_redis, payload):
    res = client.post("/vote", json=payload)
    assert res.status_code == 400
    assert fake_redis.llen("votes") == 0


def test_malformed_json_rejected(client):
    res = client.post("/vote", data="not json", content_type="application/json")
    assert res.status_code == 400


def test_oversized_body_rejected(client):
    res = client.post("/vote", data="option=" + "a" * 5000)
    assert res.status_code == 413


def test_every_vote_gets_unique_id(client, fake_redis):
    ids = {client.post("/vote", json={"option": "a"}).get_json()["vote_id"] for _ in range(5)}
    assert len(ids) == 5


def test_health_ok(client):
    res = client.get("/health")
    assert res.status_code == 200 and res.get_json()["status"] == "ok"


class BrokenRedis:
    def lpush(self, *a, **k):
        raise redis.ConnectionError("down")

    def ping(self):
        raise redis.ConnectionError("down")


def test_redis_down_returns_503():
    client = create_app(Config(), redis_client=BrokenRedis()).test_client()
    assert client.post("/vote", json={"option": "a"}).status_code == 503
    assert client.get("/health").status_code == 503


def test_validate_option():
    assert validate_option("A") == "a"
    with pytest.raises(InvalidVote):
        validate_option(["a"])


def test_config_from_env():
    cfg = Config.from_env({"REDIS_HOST": "r", "REDIS_PORT": "6380", "VOTE_PORT": "9000"})
    assert (cfg.redis_host, cfg.redis_port, cfg.port) == ("r", 6380, 9000)
    with pytest.raises(ValueError):
        Config.from_env({"REDIS_PORT": "abc"})
