"""Vote service: serves the voting page and pushes votes to a Redis queue."""
import logging
import time
from typing import Optional

import redis
from flask import Flask, g, jsonify, render_template, request

from .config import Config
from .logging_config import configure_logging
from .vote_queue import InvalidVote, VoteQueue, validate_option

log = logging.getLogger("vote")


def create_redis_client(config: Config) -> redis.Redis:
    return redis.Redis(
        host=config.redis_host,
        port=config.redis_port,
        password=config.redis_password,
        db=config.redis_db,
        socket_connect_timeout=3,
        socket_timeout=3,
        health_check_interval=30,
        decode_responses=True,
    )


def create_app(config: Optional[Config] = None, redis_client=None) -> Flask:
    config = config or Config.from_env()
    configure_logging(config.log_level)

    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 1024  # votes are tiny; reject anything bigger
    app.config["VOTE_CONFIG"] = config

    queue = VoteQueue(redis_client or create_redis_client(config), config.redis_queue_name)

    @app.before_request
    def _start_timer():
        g.start = time.perf_counter()

    @app.after_request
    def _log_and_secure(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        response.headers["Cache-Control"] = "no-store"
        if request.path != "/health":
            log.info(
                "request",
                extra={
                    "method": request.method,
                    "path": request.path,
                    "status": response.status_code,
                    "duration_ms": round((time.perf_counter() - g.start) * 1000, 2),
                },
            )
        return response

    @app.get("/")
    def index():
        return render_template(
            "index.html", label_a=config.option_a_label, label_b=config.option_b_label
        )

    @app.post("/vote")
    def vote():
        # Accept JSON ({"option": "a"}) or a classic form post (option=a).
        data = request.get_json(silent=True) if request.is_json else request.form
        raw = data.get("option") if data else None
        try:
            option = validate_option(raw)
        except InvalidVote as exc:
            return jsonify(error=str(exc)), 400

        try:
            vote_id = queue.publish(option)
        except redis.RedisError:
            log.exception("failed to queue vote", extra={"option": option})
            return jsonify(error="Could not record your vote right now. Please try again."), 503

        log.info("vote queued", extra={"vote_id": vote_id, "option": option})
        return jsonify(status="queued", vote_id=vote_id), 202

    @app.get("/health")
    def health():
        try:
            queue.ping()
        except redis.RedisError:
            log.warning("health check failed: redis unreachable")
            return jsonify(status="unhealthy", redis="down"), 503
        return jsonify(status="ok", redis="up"), 200

    @app.errorhandler(413)
    def too_large(_):
        return jsonify(error="Request too large"), 413

    return app
