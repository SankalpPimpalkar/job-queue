# Rate-Limited Job Queue

A small FastAPI service that accepts jobs and runs them in the background.

## Architecture

![Architecture and job table](docs/architecture.png)

The API and worker communicate only through the database.

## Requirements

- Python 3.13
- [uv](https://docs.astral.sh/uv/)

## Setup

```bash
git clone https://github.com/SankalpPimpalkar/job-queue.git
cd job-queue
cp .env.sample .env
uv sync
```

## Run

```bash
uv run dev
```

Server: http://127.0.0.1:8000 (API docs at `/docs`)

## Test

```bash
uv run python -m pytest -v
```

## API

### Submit a job

```bash
curl -X POST http://127.0.0.1:8000/jobs \
  -H "Content-Type: application/json" \
  -d '{"client_id": "abc123", "payload": {"type": "email"}}'
```

### Check status

```bash
curl http://127.0.0.1:8000/jobs/1
```

Status is `queued`, `running`, `done` or `failed`.

## Rules

- Max 10 submissions per client per minute (extra ones get `429`)
- Max 2 running jobs per client (others wait)
- Each job runs for 1–5s and fails 20% of the time
- Failed jobs are retried up to 3 times with a growing delay
- Jobs survive a restart
