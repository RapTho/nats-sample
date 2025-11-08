import { connect, StringCodec, consumerOpts, DeliverPolicy } from "nats";
import * as dotenv from "dotenv";
import * as process from "process";

dotenv.config();

/* -----------------------------------------------
   Helper to fetch a required variable or exit
   -------------------------------------------- */
function requireEnv(name: string): string {
  const val = process.env[name];
  if (!val) {
    console.error(`❌ Environment variable ${name} is not set.`);
    process.exit(1);
  }
  return val;
}

/* -----------------------------------------------
   Required variables
   ---------------------------------------- */
const NATS_URL = requireEnv("NATS_URL");
const USER = requireEnv("TS_USER");
const PASS = requireEnv("TS_PASS");
const JOB_SUBJECT = requireEnv("JOB_SUBJECT");

/* -------------------------------------------------
   Optional job defaults (fallback to hard‑coded values)
   ------------------------------------------------ */
const JOB_ID = process.env.JOB_ID ?? "demo-001";
const INPUT = Number(process.env.JOB_INPUT ?? "42");

/* -------------------------------------------------
   Main async block
   ------------------------------------------------- */
(async () => {
  const nc = await connect({
    servers: NATS_URL,
    user: USER,
    pass: PASS,
  });

  const js = nc.jetstream();
  const sc = StringCodec();

  /* ---------- publish the job ---------- */
  const jobPayload = {
    jobId: JOB_ID,
    description: "Calculate something simple",
    input: INPUT,
  };
  await js.publish(JOB_SUBJECT, sc.encode(JSON.stringify(jobPayload)));
  console.log(`Job ${JOB_ID} submitted to subject ${JOB_SUBJECT}`);

  await nc.drain();
})();
