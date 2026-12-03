"""Publishes votes to the Redis queue.

Message format (JSON, shared contract with the worker -- see docs/architecture.md):
    {"vote_id": "<uuid4>", "option": "a" | "b", "cast_at": "<ISO-8601 UTC timestamp>"}
"""
import json
import uuid
from datetime import datetime, timezone

VALID_OPTIONS = ("a", "b")


class InvalidVote(ValueError):
    """Raised when the submitted option is not one of VALID_OPTIONS."""


def validate_option(value) -> str:
    if not isinstance(value, str):
        raise InvalidVote("option must be a string")
    option = value.strip().lower()
    if option not in VALID_OPTIONS:
        raise InvalidVote(f"option must be one of {', '.join(VALID_OPTIONS)}")
    return option


class VoteQueue:
    def __init__(self, client, queue_name: str):
        self._client = client
        self._queue_name = queue_name

    def publish(self, option: str) -> str:
        """Queue a vote and return its vote_id. Raises redis.RedisError on failure."""
        vote_id = str(uuid.uuid4())
        message = json.dumps(
            {
                "vote_id": vote_id,
                "option": option,
                "cast_at": datetime.now(timezone.utc).isoformat(),
            }
        )
        # LPUSH here; the worker takes from the other end (RPOP/LMOVE RIGHT) => FIFO order.
        self._client.lpush(self._queue_name, message)
        return vote_id

    def ping(self) -> bool:
        return bool(self._client.ping())
