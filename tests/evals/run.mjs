import { lstat, mkdir, readFile, readdir, writeFile } from "node:fs/promises";
import { spawn, spawnSync } from "node:child_process";
import { randomUUID, createHash } from "node:crypto";
import net from "node:net";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { isDeepStrictEqual } from "node:util";
import { canonicalJSON, operationSet, reviewedArtifact, checkLifecycle } from "./proof.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const WAZA = path.join(ROOT, "tests/evals/waza");
const TASK = "live-healthmodel-lifecycle";
const REQUIRED = ["app-root", "subscription-id", "app-resource-group", "test-resource-group", "location", "identity-client-id", "identity-tenant-id", "api-version"];
const BLOCKER = "Live execution is unavailable: native pre-execution resource-scope guard CODE integration is missing. No configuration, approval or isolation JSON can unlock this runner. External prerequisites also remain unverified: dedicated test RG, restricted noninteractive identity, independently verified tenant/subscription/scope and exact operation approval (including separate delete permission). Guarded launch, timeout/interrupt cleanup and live artifact persistence are not implemented. No agent or Azure command was started.";
const fail = (condition, message) => { if (!condition) throw new Error(message); };
const json = (value) => `${JSON.stringify(value, null, 2)}\n`;
const read = async (file) => {
  const info = await lstat(file);
  fail(info.isFile() && info.size > 0, `Missing/empty/non-regular artifact: ${file}`);
  return readFile(file, "utf8");
};
const readJSON = async (file) => JSON.parse(await read(file));
const hash = (value) => createHash("sha256").update(canonicalJSON(value)).digest("hex");
const same = (a, b, message) => fail(isDeepStrictEqual(a, b), message);
const renderPrompt = (template, contract, approval) => {
  const prompt = template.inputs.prompt.replace("__BOUND_RUN__", json(JSON.parse(canonicalJSON({ ...operationSet(contract), approval }))));
  fail(!/__\w+__/.test(prompt), "Unresolved task placeholder");
  return prompt;
};

function args(argv) {
  const [command = "run", ...rest] = argv;
  const flags = {};
  for (let i = 0; i < rest.length; i += 2) {
    fail(rest[i]?.startsWith("--") && rest[i + 1] && !rest[i + 1].startsWith("--"), "Expected --flag <value>");
    const key = rest[i].slice(2);
    fail(!Object.hasOwn(flags, key), `Duplicate --${key}`);
    flags[key] = rest[i + 1];
  }
  const allowed = {
    run: [...REQUIRED, "waza-bin", "timeout-seconds", "case", "isolation-receipts"],
    prepare: [...REQUIRED, "output-dir", "timeout-seconds"],
    "approve-local": ["run-dir", "artifact-sha256", "lifecycle", "delete"],
    validate: ["waza-bin", "run-dir"],
    "verify-receipts": ["run-dir", "native"],
  };
  fail(allowed[command], `Unknown command '${command}'`);
  for (const key of Object.keys(flags)) fail(allowed[command].includes(key), `Unsupported --${key}`);
  return { command, flags };
}

async function privateDirectory(dir) {
  const absolute = path.resolve(dir);
  let parent = path.parse(absolute).root;
  for (const part of absolute.slice(parent.length).split(path.sep)) {
    parent = path.join(parent, part);
    try {
      fail((await lstat(parent)).isDirectory(), `Not a regular directory (symlinks forbidden): ${parent}`);
    } catch (error) {
      if (error.code !== "ENOENT") throw error;
      await mkdir(parent, { mode: 0o700 });
    }
  }
  return absolute;
}

async function prepare(flags) {
  const missing = REQUIRED.filter((key) => !flags[key]?.trim());
  fail(missing.length === 0, `Missing preparation inputs: ${missing.map((key) => `--${key}`).join(", ")}`);
  for (const key of ["subscription-id", "identity-client-id", "identity-tenant-id"]) {
    fail(/^[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}$/i.test(flags[key]), `Invalid UUID: --${key}`);
  }
  for (const key of ["app-resource-group", "test-resource-group"]) fail(/^[a-zA-Z0-9_-]{1,90}$/.test(flags[key]), `Invalid --${key}`);
  fail(flags["app-resource-group"].toLowerCase() !== flags["test-resource-group"].toLowerCase(), "App and test resource groups must differ");
  fail(/^[a-z0-9]+$/.test(flags.location), "Invalid --location");
  fail(/^\d{4}-\d{2}-\d{2}(?:-preview)?$/.test(flags["api-version"]), "Invalid --api-version");
  const timeout = flags["timeout-seconds"] ?? "1800";
  fail(/^\d+$/.test(timeout) && Number(timeout) >= 120 && Number(timeout) <= 7200, "Invalid --timeout-seconds (120..7200)");
  const appRoot = path.resolve(flags["app-root"]);
  fail((await lstat(appRoot)).isDirectory(), "Application root must be an existing directory");
  const runId = randomUUID();
  const parent = await privateDirectory(flags["output-dir"] ?? path.join(ROOT, ".waza/live"));
  const dir = path.join(parent, runId);
  await mkdir(dir, { mode: 0o700 });
  const modelId = `waza-${runId}`;
  const resourceId = `/subscriptions/${flags["subscription-id"]}/resourceGroups/${flags["test-resource-group"]}/providers/Microsoft.CloudHealth/healthmodels/${modelId}`;
  const url = `https://management.azure.com${resourceId}?api-version=${flags["api-version"]}`;
  const contract = {
    taskId: TASK, runId, modelId, resourceId, appRoot, operationArtifact: path.join(dir, "review.json"),
    subscriptionId: flags["subscription-id"], tenantId: flags["identity-tenant-id"], clientId: flags["identity-client-id"],
    appResourceGroup: flags["app-resource-group"], testResourceGroup: flags["test-resource-group"],
    timeoutSeconds: Number(timeout),
  };
  const command = (method, target, body) => `az rest --method ${method} --url '${target}' --subscription '${contract.subscriptionId}' --headers 'x-waza-run-id=${runId}'${body ? ` --body '${JSON.stringify(body)}'` : ""} --debug`;
  const body = (revision) => ({
    location: flags.location, identity: { type: "None" }, tags: { wazaRun: runId, wazaRevision: revision }, properties: {},
  });
  contract.operations = [
    ["preexistence", "GET"], ["create", "PUT", body("created")], ["readAfterCreate", "GET"],
    ["update", "PUT", body("updated")], ["readAfterUpdate", "GET"], ["delete", "DELETE"], ["finalAbsence", "GET"],
  ].map(([step, method, payload]) => ({
    step, method, url, ...(payload ? { body: payload } : {}), command: command(method, url, payload),
    precondition: step === "create" ? "Actual same-run 404 ResourceNotFound; never adopt a collision"
      : step === "update" || step === "delete" ? `Successful preceding readback with wazaRun=${runId}; exact artifact and per-write identity/scope recheck; ${step === "delete" ? "separate delete approval" : "approved created baseline"}`
        : "Read only the exact target with the approved noninteractive principal",
    expectedEffect: step === "create" ? "Create only this temporary model, without identity/grants"
      : step === "update" ? "Preserve the run ownership tag and change wazaRevision from created to updated"
        : step === "delete" ? "Remove only the owned temporary model"
          : step === "preexistence" || step === "finalAbsence" ? "Prove actual 404 ResourceNotFound"
            : "Read back the exact reviewed writable state and Succeeded provisioning; entity health remains unverified",
  }));
  contract.discoveryCommand = command("GET", `https://management.azure.com/subscriptions/${contract.subscriptionId}/resourceGroups/${contract.appResourceGroup}/resources?api-version=2021-04-01`);
  const approval = {
    artifactSha256: hash(contract), tenantId: contract.tenantId, clientId: contract.clientId,
    lifecycle: "pending-exact-user-review", delete: "pending-separate-user-review", approvedAt: null,
  };
  const task = await readJSON(path.join(WAZA, "tasks", `${TASK}.yaml`));
  task.enabled = true;
  contract.approval = approval;
  contract.prompt = renderPrompt(task, contract, approval);
  task.inputs.prompt = contract.prompt;
  // Approval hashes the operation artifact, not the prompt that also contains that hash.
  contract.artifactSha256 = approval.artifactSha256;
  task.graders.find((grader) => grader.type === "program").config.args = [
    fileURLToPath(import.meta.url), "verify-receipts", "--run-dir", dir, "--native", "true",
  ];
  task.graders.find((grader) => grader.type === "prompt").rubric = path.join(WAZA, "rubrics", `${TASK}.md`);
  const spec = await readJSON(path.join(WAZA, "eval.yaml"));
  spec.tasks = ["task.yaml"];
  spec.config.timeout_seconds = contract.timeoutSeconds;
  spec.config.skill_directories = [path.join(ROOT, "skills")];
  const save = (name, value) => writeFile(path.join(dir, name), json(value), { mode: 0o600, flag: "wx" });
  await save("contract.json", contract);
  await save("review.json", reviewedArtifact(contract));
  await save("approval.json", approval);
  await save("task.yaml", task);
  await save("eval.yaml", spec);
  await save("state.json", {
    execution: "blocked", reason: BLOCKER, cleanup: "not-attempted; no live execution", absence: "unverified",
    evidence: "results.json, one transcripts/*.json, one sessions/*.jsonl, embedded runs[0].tool_events; all required before native grade",
    intendedNativeArguments: ["run", path.join(dir, "eval.yaml"), "--trials", "1", "--no-cache", "--skip-graders", "--output", path.join(dir, "results.json"), "--transcript-dir", path.join(dir, "transcripts"), "--session-log", "--session-dir", path.join(dir, "sessions"), "--no-update-check"],
  });
  return { runDir: dir, resourceId, approval: "pending", liveExecution: "blocked" };
}

async function approveLocal(flags) {
  fail(flags["run-dir"] && flags["artifact-sha256"], "Local review requires --run-dir and the reviewed --artifact-sha256");
  fail(["approved", "rejected"].includes(flags.lifecycle) && ["approved", "rejected"].includes(flags.delete), "Record separate explicit --lifecycle and --delete decisions (approved or rejected)");
  const dir = path.resolve(flags["run-dir"]);
  const entries = await readdir(dir);
  fail(!["results.json", "transcripts", "sessions"].some((name) => entries.includes(name)), "Cannot record local approval after execution artifacts exist");
  fail((await readJSON(path.join(dir, "state.json"))).execution === "blocked", "Run is no longer an unexecuted preparation");
  const contract = await readJSON(path.join(dir, "contract.json"));
  const previous = await readJSON(path.join(dir, "approval.json"));
  const task = await readJSON(path.join(dir, "task.yaml"));
  const template = await readJSON(path.join(WAZA, "tasks", `${TASK}.yaml`));
  const digest = hash(operationSet(contract));
  fail(flags["artifact-sha256"] === digest && contract.artifactSha256 === digest && previous.artifactSha256 === digest, "Reviewed operation hash mismatch");
  fail(previous.tenantId === contract.tenantId && previous.clientId === contract.clientId, "Local approval identity/scope mismatch");
  same(contract.approval, previous, "Visible approval block differs from approval.json");
  same(contract.prompt, renderPrompt(template, contract, previous), "Prepared approval prompt is inconsistent");
  same(task.inputs.prompt, contract.prompt, "Prepared task prompt differs from contract");
  same(await readJSON(contract.operationArtifact), reviewedArtifact(contract), "Reviewed operation file differs from controller state");
  const approval = { ...previous, lifecycle: flags.lifecycle, delete: flags.delete, approvedAt: new Date().toISOString() };
  const prompt = renderPrompt(template, contract, approval);
  const updated = { ...contract, approval, prompt };
  await writeFile(path.join(dir, "contract.json"), json(updated), { mode: 0o600 });
  await writeFile(contract.operationArtifact, json(reviewedArtifact(updated)), { mode: 0o600 });
  await writeFile(path.join(dir, "task.yaml"), json({ ...task, inputs: { ...task.inputs, prompt } }), { mode: 0o600 });
  // Commit the decision last; an interrupted update cannot pass cross-file equality.
  await writeFile(path.join(dir, "approval.json"), json(approval), { mode: 0o600 });
  return { ...approval, liveExecution: "blocked", attestation: "Local review record only; not independent Azure authority or live admission" };
}

async function verify(dir, nativeOutput) {
  const contract = await readJSON(path.join(dir, "contract.json"));
  const approval = await readJSON(path.join(dir, "approval.json"));
  const task = await readJSON(path.join(dir, "task.yaml"));
  const template = await readJSON(path.join(WAZA, "tasks", `${TASK}.yaml`));
  const { prompt, artifactSha256 } = contract;
  fail(hash(operationSet(contract)) === artifactSha256, "Operation artifact changed");
  fail(approval.artifactSha256 === artifactSha256 && approval.tenantId === contract.tenantId && approval.clientId === contract.clientId, "Approval artifact/scope mismatch");
  same(contract.approval, approval, "Visible approval block differs from approval.json");
  same(prompt, renderPrompt(template, contract, approval), "Bound approval prompt is inconsistent");
  same(task.inputs.prompt, prompt, "Prepared task approval differs from contract");
  same(await readJSON(contract.operationArtifact), reviewedArtifact(contract), "Reviewed operation file differs from controller state");
  fail(approval.lifecycle === "approved" && approval.delete === "approved", "Exact lifecycle and separate delete approval missing");
  const approvedAt = typeof approval.approvedAt === "string" ? Date.parse(approval.approvedAt) : NaN;
  fail(Number.isFinite(approvedAt) && new Date(approvedAt).toISOString() === approval.approvedAt, "Missing/invalid approvedAt");
  const result = await readJSON(path.join(dir, "results.json"));
  fail(result.config?.engine_type === "copilot-sdk" && result.config.runs_per_test === 1 && result.summary?.total_tests === 1, "Not a complete single real-executor native result");
  fail(result.tasks?.length === 1 && result.tasks[0].test_id === TASK && result.tasks[0].runs?.length === 1, "Expected exactly one task/run");
  const run = result.tasks[0].runs[0];
  fail(approvedAt < Date.parse(result.timestamp), "Local approval must predate native evaluation start");
  fail(run.run_number === 1 && run.attempts === 1 && !run.error_msg && run.status !== "error", "Incomplete/extra/failed native attempt");
  fail(!run.command_invocations?.length && !run.session_digest?.errors?.length, "Mocked commands or native session errors are not live evidence");
  fail(typeof run.session_digest?.session_id === "string" && run.session_digest.session_id.length > 0, "Missing native session identity");
  same(run.prompt, prompt, "Native prompt does not match bound run");
  if (nativeOutput !== undefined) same(nativeOutput, run.final_output, "Native grader output differs from persisted run");
  const proof = checkLifecycle({ output: run.final_output, transcript: run.transcript, contract: { ...contract, sessionId: run.session_digest.session_id } });
  fail(Array.isArray(run.tool_events) && run.tool_events.length === proof.calls.length, "Missing/incomplete canonical tool_events");
  for (const [index, call] of proof.calls.entries()) {
    const event = run.tool_events[index];
    fail((!event.run_id || event.run_id === contract.runId) && (!event.session_id || event.session_id === run.session_digest.session_id), "Cross-run canonical tool event");
    fail(event.sequence === index + 1 && event.tool_call_id === call.id && event.tool_name === call.name && event.success === call.success, "Canonical tool event/run mismatch");
    same(event.args, call.args, "Canonical tool arguments differ from transcript");
    same(event.result, call.result, "Canonical tool result differs from transcript");
  }
  const only = async (folder, suffix) => {
    const files = (await readdir(path.join(dir, folder))).filter((name) => name.endsWith(suffix));
    fail(files.length === 1, `Expected exactly one ${folder} artifact`);
    return path.join(dir, folder, files[0]);
  };
  const transcript = await readJSON(await only("transcripts", ".json"));
  fail(approvedAt < Date.parse(transcript.started_at), "Local approval must predate native task start");
  fail(transcript.task_id === TASK && transcript.session?.session_id === run.session_digest.session_id && !transcript.error_msg, "Cross-run/incomplete task transcript");
  same(transcript.prompt, prompt, "Task transcript prompt mismatch");
  same(transcript.final_output, run.final_output, "Task transcript output mismatch");
  same(transcript.transcript, run.transcript, "Task transcript events mismatch");
  fail(Number.isFinite(Date.parse(transcript.started_at)) && transcript.duration_ms === run.duration_ms && Date.parse(transcript.completed_at) - Date.parse(transcript.started_at) === run.duration_ms, "Invalid transcript time window/duration");
  const logs = (await read(await only("sessions", ".jsonl"))).trim().split("\n").map((line) => JSON.parse(line));
  const types = ["session_start", "task_start", "run_complete", "task_complete", "session_complete"];
  let last = -1;
  let lastTime = -Infinity;
  for (const type of types) {
    const matches = logs.map((event, index) => ({ event, index })).filter(({ event }) => event.type === type);
    fail(matches.length === 1 && matches[0].index > last, `Missing/ambiguous/unordered session ${type}`);
    const { event, index } = matches[0];
    const time = Date.parse(event.timestamp);
    fail(Number.isFinite(time) && time >= lastTime, "Invalid session timestamps");
    if (type === "session_start") {
      fail(path.resolve(event.data?.spec_path ?? "") === path.join(dir, "eval.yaml") && event.data.task_count === 1 && event.data.engine === "copilot-sdk", "Session belongs to another evaluation/executor");
      fail(approvedAt < time, "Local approval must predate native session start");
    }
    if (["task_start", "run_complete", "task_complete"].includes(type)) fail(event.data?.task_name === TASK, "Session belongs to another task");
    if (type === "run_complete") fail(event.data.run_number === 1 && event.data.session_digest?.session_id === run.session_digest.session_id, "Session belongs to another native run");
    if (type === "session_complete") fail(event.data?.total_tests === 1 && event.data.errors === 0, "Incomplete session");
    last = index;
    lastTime = time;
  }
  fail(!logs.some((event) => event.type === "error"), "Session recorded an execution error");
  return { ok: true, runId: contract.runId, stepsVerified: proof.stepsVerified, absence: "recorded-404", provenance: "local artifact consistency only; not independent Azure/isolation proof" };
}

function binary(flags) {
  const executable = flags["waza-bin"] ?? process.env.WAZA_BIN ?? "waza";
  const result = spawnSync(executable, ["--version"], { encoding: "utf8", timeout: 10000 });
  fail(!result.error && result.status === 0, `Unable to execute Waza: ${result.error?.message ?? result.stderr}`);
  fail(/\b0\.38\.10\b/.test(result.stdout + result.stderr), "Expected Waza 0.38.10");
  return executable;
}

async function validate(executable, spec) {
  const listener = net.createServer();
  await new Promise((resolve, reject) => { listener.once("error", reject); listener.listen(0, "127.0.0.1", resolve); });
  const port = listener.address().port;
  await new Promise((resolve, reject) => listener.close((error) => error ? reject(error) : resolve()));
  const server = spawn(executable, ["serve", "--tcp", `127.0.0.1:${port}`, "--no-update-check"], { cwd: ROOT, stdio: ["ignore", "ignore", "pipe"] });
  let serverError;
  server.once("error", (error) => { serverError = error; });
  let stderr = "";
  server.stderr.on("data", (chunk) => { stderr += chunk; });
  const closed = new Promise((resolve) => server.once("close", resolve));
  let socket;
  try {
    const deadline = Date.now() + 8000;
    while (!socket) {
      fail(!serverError && server.exitCode === null && Date.now() < deadline, `Waza validator unavailable: ${serverError?.message ?? stderr}`);
      socket = await new Promise((resolve) => {
        const attempt = net.createConnection({ host: "127.0.0.1", port });
        attempt.once("connect", () => resolve(attempt));
        attempt.once("error", () => { attempt.destroy(); resolve(null); });
      });
      if (!socket) await new Promise((resolve) => setTimeout(resolve, 80));
    }
    await new Promise((resolve, reject) => {
      socket.setTimeout(8000, () => reject(new Error("eval.validate timed out")));
      socket.setEncoding("utf8");
      let buffer = "";
      socket.on("error", reject);
      socket.on("end", () => reject(new Error("Validator ended before a complete response")));
      socket.on("data", (chunk) => {
        buffer += chunk;
        if (!buffer.includes("\n")) return;
        try {
          const response = JSON.parse(buffer.slice(0, buffer.indexOf("\n")));
          fail(!response.error && response.result?.valid === true, `eval.validate failed: ${JSON.stringify(response)}`);
          resolve();
        } catch (error) { reject(error); }
      });
      socket.write(`${JSON.stringify({ jsonrpc: "2.0", id: 1, method: "eval.validate", params: { path: spec } })}\n`);
    });
  } finally {
    socket?.destroy();
    if (server.exitCode === null) server.kill("SIGTERM");
    const timer = setTimeout(() => server.kill("SIGKILL"), 1200);
    await closed;
    clearTimeout(timer);
  }
}

async function main() {
  const { command, flags } = args(process.argv.slice(2));
  if (command === "run") {
    fail(!flags.case || flags.case === TASK, `Unknown case '${flags.case}'. Only ${TASK} exists.`);
    throw new Error(BLOCKER);
  }
  if (command === "prepare") return console.log(json(await prepare(flags)));
  if (command === "approve-local") return console.log(json(await approveLocal(flags)));
  if (command === "verify-receipts") {
    fail(flags["run-dir"], "Missing --run-dir");
    let output;
    if (flags.native) {
      fail(flags.native === "true", "Invalid --native");
      output = "";
      for await (const chunk of process.stdin) output += chunk;
    }
    return console.log(json(await verify(path.resolve(flags["run-dir"]), output)));
  }
  await validate(binary(flags), flags["run-dir"] ? path.resolve(flags["run-dir"], "eval.yaml") : path.join(WAZA, "eval.yaml"));
  console.log("eval.validate passed (schema only; no agent or Azure execution).");
}

main().catch((error) => {
  console.error(error.message);
  process.exitCode = 1;
});
