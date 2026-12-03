#!/usr/bin/env python3
"""Load test: fire N votes at the vote service's POST /vote endpoint.

Standard library only, so the image needs no pip install step.
All settings come from environment variables (or the matching CLI flags).
"""
import argparse
import json
import os
import random
import sys
import time
import urllib.error
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor


def env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        sys.exit(f"{name} must be an integer")


def cast_vote(url, option, timeout):
    body = json.dumps({"option": option}).encode()
    req = urllib.request.Request(
        url, data=body, method="POST",
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as res:
            return res.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return 0  # connection error / timeout


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--url", default=os.environ.get("SEED_URL", "http://vote:8080/vote"))
    p.add_argument("--votes", type=int, default=env_int("SEED_VOTES", 3000))
    p.add_argument("--concurrency", type=int, default=env_int("SEED_CONCURRENCY", 20))
    p.add_argument("--timeout", type=int, default=env_int("SEED_TIMEOUT", 5))
    p.add_argument("--split-a", type=int, default=env_int("SEED_PERCENT_A", 50),
                   help="percent of votes for option a (rest go to b)")
    a = p.parse_args()

    options = ["a" if random.random() * 100 < a.split_a else "b" for _ in range(a.votes)]
    print(f"Sending {a.votes} votes to {a.url} with {a.concurrency} workers...", flush=True)

    start = time.monotonic()
    with ThreadPoolExecutor(max_workers=a.concurrency) as pool:
        codes = list(pool.map(lambda o: cast_vote(a.url, o, a.timeout), options))
    elapsed = time.monotonic() - start

    status = Counter(codes)
    ok = status.get(202, 0)
    print(f"Done in {elapsed:.1f}s ({a.votes / elapsed:.0f} votes/s)")
    print("Option a:", options.count("a"), " Option b:", options.count("b"))
    print("Status codes:", dict(sorted(status.items())), "(0 = connection error)")
    print(f"Accepted (202): {ok}/{a.votes}")
    return 0 if ok == a.votes else 1


if __name__ == "__main__":
    sys.exit(main())
