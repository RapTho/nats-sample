# NATS sample

NATS JetStream sample application — a tiny demo showing a TypeScript producer and a Python worker exchanging jobs via JetStream streams.

This repository demonstrates a minimal producer -> JetStream -> worker pattern:

- A TypeScript producer publishes job messages to the `jobs` subject/stream.
- A Python worker subscribes to the `jobs` subject, processes jobs (here: a static response), and publishes results to the `results` subject/stream.
- NATS Server (with JetStream enabled) runs in a container and pre-creates two streams: `jobs` and `results`.

## Quick architecture

- Producer (TypeScript, `ts-producer`) publishes job JSON to subject `jobs`.
- Worker (Python, `py-worker`) subscribes to `jobs`, does work, and publishes a result JSON to subject `results`.
- NATS JetStream stores both streams on disk under `nats-data/`.

## Repo layout

- `ts-producer/` — TypeScript/Node producer. Run with `npm start` (uses `ts-node`).
- `py-worker/` — Python async worker. Run with `python3 worker.py` inside a virtualenv.
- `nats-config/` — NATS server config, stream definitions and an init script that creates the JetStream streams.
- `podman-compose.yml` — helper to run NATS (using Podman); can be adapted to `docker-compose`.
- `nats-data/` — JetStream persisted data (created by the running NATS server).

## Prerequisites

- Podman (or Docker) and `podman-compose` / `docker-compose` to bring up the NATS server.
- Node.js (16+) and npm to run the TypeScript producer.
- Python 3.8+ and `pip` to run the worker.

## Streams and credentials

NATS is pre-configured in `nats-config/nats.conf` with two users:

- `ts-producer` / `ts-secret` — used by the TypeScript producer.
- `py-worker` / `py-secret` — used by the Python worker.

Two JetStream streams are defined in `nats-config/streams/` and are created by `nats-config/nats-init.sh`:

- `jobs` — subject `jobs` (for incoming jobs)
- `results` — subject `results` (for job results)

These init scripts are executed by the `nats-init` container defined in `podman-compose.yml` after the server starts.

## Environment variables (.env)

Both the producer and the worker load configuration from environment variables (and will error if required ones are missing). Create a `.env` file in each service directory or export variables in your shell.

Example `.env` (shared values):

```env
# NATS server address
NATS_URL=nats://localhost:4222
JOB_SUBJECT=jobs

# For the TypeScript producer only
TS_USER=ts-producer
TS_PASS=ts-secret

# For the Python worker only
PY_USER=py-worker
PY_PASS=py-secret
RESULT_SUBJECT=results

# Optional: override the job id and input for a single run
# JOB_ID=demo-001
# JOB_INPUT=42
```

## Running locally

1. Start NATS + init scripts

Using Podman (the repository contains `podman-compose.yml`):

```bash
# from repository root
podman-compose up -d
```

This starts the NATS server and a short-lived `nats-init` container that creates the JetStream streams defined in `nats-config/streams/`.

You can check the NATS server web UI at http://localhost:8222/ and the server logs via your container tool.

2. Run the TypeScript producer

```bash
cd ts-producer
npm install
# either set env vars (or create a .env file) and then:
npm start
```

The producer publishes a job message to the `jobs` subject and then exits.

3. Run the Python worker

```bash
cd py-worker
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# set env vars or create a .env file in this directory, then:
python worker.py
```

The worker will subscribe to the `jobs` subject (durable consumer named `py-worker`) and process incoming jobs. In this sample it publishes a static answer onto the `results` subject and acknowledges the message.
