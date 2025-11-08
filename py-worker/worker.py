import asyncio, json, os, sys, signal
from nats.aio.client import Client as NATS
from dotenv import load_dotenv, find_dotenv

# ── Load .env if it exists ────────────────
dotenv_path = find_dotenv()
if dotenv_path:
    load_dotenv(dotenv_path)


def require_env(name: str) -> str:
    val = os.getenv(name)
    if not val:
        print(f"❌ Environment variable {name} is not set.", file=sys.stderr)
        sys.exit(1)
    return val


# ── Required configuration ────────
NATS_URL = require_env("NATS_URL")
USER     = require_env("PY_USER")
PASS     = require_env("PY_PASS")
JOB_SUBJECT   = require_env("JOB_SUBJECT")
RESULT_SUBJECT   = require_env("RESULT_SUBJECT")


# ── Message handler (callback) ─────────────────
async def on_msg(msg):
    try:
        data = json.loads(msg.data)
        job_id = data.get("jobId")
        print(f"Received job {job_id} from subject {JOB_SUBJECT}")

        # ---- static answer (replace with real work) ----
        answer = {"jobId": job_id, "answer": "static answer"}

        await msg._client.jetstream().publish(
            "results", json.dumps(answer).encode()
        )
        print(f"Published result for {job_id} as subject {RESULT_SUBJECT}")

        await msg.ack()
    except Exception as exc:
       print(f"⚠️ Error handling job: {exc}", file=sys.stderr)
        # optionally: await msg.nak()



async def main() -> None:
    nc = NATS()

    stop_event = asyncio.Event()

    def signal_handler():
        print("Received stop signal, shutting down gracefully...")
        stop_event.set()

    loop = asyncio.get_running_loop()
    loop.add_signal_handler(signal.SIGINT, signal_handler)
    loop.add_signal_handler(signal.SIGTERM, signal_handler)

    await nc.connect(servers=NATS_URL, user=USER, password=PASS)

    js = nc.jetstream()

    sub = await js.subscribe(
        JOB_SUBJECT,
        durable="py-worker",
        manual_ack=True,
        cb=on_msg,
    )

    print(f"Python worker listening on subject: {JOB_SUBJECT}")

    await stop_event.wait()

    await sub.unsubscribe()
    await nc.close()
    print("Shutdown completed.")

if __name__ == "__main__":
    asyncio.run(main())