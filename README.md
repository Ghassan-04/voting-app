# Voting App
# Voting Application
## ###############################################
## Quick Start

1. Clone the repository:

   git clone https://github.com/Ghassan-04/voting-app.git
   cd voting-app

2. Start the application:

   docker compose up -d --build

3. Open the application:

   Vote: http://localhost:8080
   Results: http://localhost:8081
## ###################################################
Five-service voting app inspired by Docker's example voting app.
Application code, SQL, tests and docs only: containerization and deployment are intentionally out of scope.

```
User → Vote (Flask) → Redis queue → Worker (.NET) → PostgreSQL → Result (Node.js) → Browser (Socket.IO)
```

| Folder | What |
|---|---|
| `vote/` | Python 3.10+ / Flask voting page, pushes votes to Redis |
| `worker/` | C# / .NET 8 background worker: Redis → PostgreSQL |
| `result/` | Node.js 18+ / Express / Socket.IO live results page |
| `db/init/` | PostgreSQL schema |
| `docs/` | [architecture](docs/architecture.md), [configuration](docs/configuration.md), [troubleshooting](docs/troubleshooting.md) |

Redis 6.2+ and PostgreSQL 13+ are external dependencies you provide.

## Run locally (no containers)

Prerequisites: a running Redis and PostgreSQL. Create the database and apply the schema:

```bash
psql -h localhost -U <user> -d <db> -f db/init/001_create_votes.sql
```

Export the settings (see [docs/configuration.md](docs/configuration.md)), e.g.:

```bash
export REDIS_HOST=localhost
export POSTGRES_HOST=localhost POSTGRES_DB=votes POSTGRES_USER=<user> POSTGRES_PASSWORD=<password>
```

**Vote** (http://localhost:8080)

```bash
cd vote
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
gunicorn -b 0.0.0.0:8080 wsgi:app        # or: python wsgi.py  (dev server)
```

**Worker**

```bash
cd worker
dotnet restore          # first run creates packages.lock.json files: commit them
dotnet run --project src/VoteWorker
```

**Result** (http://localhost:8081)

```bash
cd result
npm ci
npm start
```

Stop any service with Ctrl+C / SIGTERM; each shuts down gracefully.

## Tests

```bash
# Vote: unit tests (fake Redis) + integration test (auto-skipped if Redis is unreachable)
cd vote && pip install -r requirements-dev.txt && pytest

# Result: unit tests; set POSTGRES_* (incl. password) to also run the PostgreSQL + Socket.IO integration tests
cd result && npm ci && npm test

# Worker: unit tests; INTEGRATION_TESTS=1 (+ REDIS_*/POSTGRES_*) adds real Redis/PostgreSQL tests
cd worker && dotnet test
```

## Quick manual check

```bash
curl -XPOST localhost:8080/vote -H 'Content-Type: application/json' -d '{"option":"a"}'
curl localhost:8081/api/results
```
