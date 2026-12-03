# seed-data

Load-test tool: sends 3,000 votes (configurable) to the vote service's `POST /vote`.
Replacement for the missing original; same purpose, standard library only (Python 3.10+).

```bash
python3 seed.py                                   # 3000 votes to localhost:8080
SEED_URL=http://vote:8080/vote python3 seed.py    # inside the compose network
python3 seed.py --votes 500 --concurrency 10 --split-a 70
```

Settings: `SEED_URL`, `SEED_VOTES`, `SEED_CONCURRENCY`, `SEED_TIMEOUT`, `SEED_PERCENT_A` (see `.env.example`).

Exit code is `0` only if every vote returned `202`, so it works as a CI smoke test.
After it finishes, `curl localhost:8081/api/results` should show a total that grew by the number of votes sent.
