"""Configuration for the vote service, read from environment variables."""
import os
from dataclasses import dataclass
from typing import Mapping, Optional


def _int(env: Mapping[str, str], name: str, default: int) -> int:
    raw = env.get(name)
    if raw is None or raw == "":
        return default
    try:
        return int(raw)
    except ValueError as exc:
        raise ValueError(f"Environment variable {name} must be an integer, got {raw!r}") from exc


@dataclass(frozen=True)
class Config:
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_password: Optional[str] = None
    redis_db: int = 0
    redis_queue_name: str = "votes"
    option_a_label: str = "Cats"
    option_b_label: str = "Dogs"
    port: int = 8080
    log_level: str = "INFO"

    @classmethod
    def from_env(cls, env: Optional[Mapping[str, str]] = None) -> "Config":
        env = os.environ if env is None else env
        return cls(
            redis_host=env.get("REDIS_HOST", "localhost"),
            redis_port=_int(env, "REDIS_PORT", 6379),
            redis_password=env.get("REDIS_PASSWORD") or None,
            redis_db=_int(env, "REDIS_DB", 0),
            redis_queue_name=env.get("REDIS_QUEUE_NAME", "votes"),
            option_a_label=env.get("OPTION_A_LABEL", "Cats"),
            option_b_label=env.get("OPTION_B_LABEL", "Dogs"),
            port=_int(env, "VOTE_PORT", 8080),
            log_level=env.get("LOG_LEVEL", "INFO").upper(),
        )
