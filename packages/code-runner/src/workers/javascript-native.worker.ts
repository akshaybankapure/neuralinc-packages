/// <reference lib="webworker" />
// Runs JavaScript on the browser's own engine inside this worker. Faster than QuickJS and allows
// deep recursion (~10^4 frames), but has no hard memory limit; timeouts terminate the worker.
import { JS_NODE_TYPES, JS_PRELUDE, JS_STDIO_PRELUDE, jsArgTypes, jsRunnerCall } from "../harness/javascript.js";
import { definesType } from "../detect.js";
import type { FromWorker, ToWorker, WorkerJob, WorkerTestOutcome } from "../harness/shared.js";

declare const self: DedicatedWorkerGlobalScope;
const post = self.postMessage.bind(self) as (m: FromWorker) => void;
const now = performance.now.bind(performance);

// Remove network, storage and worker-spawning APIs before any user code runs.
for (const name of [
  "fetch", "XMLHttpRequest", "WebSocket", "WebSocketStream", "EventSource", "importScripts", "indexedDB", "caches",
  "BroadcastChannel", "Worker", "SharedWorker", "WebTransport", "FileReaderSync", "Request", "Response",
]) {
  try {
    Object.defineProperty(self, name, { value: undefined, configurable: false, writable: false });
  } catch {
    // Some properties are non-configurable in some browsers; skip them.
  }
}
try {
  Object.defineProperty(self.navigator, "sendBeacon", { value: undefined });
} catch {
  /* ignore */
}

function errText(e: unknown): string {
  if (e && typeof e === "object" && "message" in e) {
    const o = e as { name?: string; message?: string; stack?: string };
    if (o.name === "RangeError" && /call stack/i.test(o.message ?? "")) return "RangeError: Maximum call stack size exceeded";
    const frames = (o.stack ?? "")
      .split("\n")
      .filter((l) => /<anonymous>|eval/.test(l))
      .slice(0, 5)
      .join("\n");
    return `${o.name ?? "Error"}: ${o.message}${frames ? "\n" + frames : ""}`;
  }
  return String(e);
}

function run(job: WorkerJob): WorkerTestOutcome {
  const t0 = now();
  const [, listDef, treeDef] = JS_NODE_TYPES.split("\n");
  let prelude = JS_PRELUDE.replace(/globalThis\.console\s*=/, "console =").replace(/globalThis\.print\s*=/, "print =");
  prelude = "var console, print;\n" + prelude;
  if (job.mode === "stdio") prelude += `var __cm_stdin = ${JSON.stringify(job.input)};\n` + JS_STDIO_PRELUDE;
  if (!definesType(job.code, "javascript", "ListNode")) prelude += listDef + "\n";
  if (!definesType(job.code, "javascript", "TreeNode")) prelude += treeDef + "\n";
  const tail =
    job.mode === "stdio"
      ? `\n;__cm_flush_readline(); return [undefined, __cm_out, __cm_err];`
      : `\n;return [${jsRunnerCall(job.entry ?? "", !!job.isMethod, job.input, job.argTypes ?? jsArgTypes(job.code, job.entry ?? ""))}, __cm_out, __cm_err];`;
  // Everything lives in one function scope, so `const`/`class` declarations do not leak between runs.
  const body = `${prelude}\ntry {\n${job.code}\n${tail}\n} catch (e) { if (e && e.__cm_exit) return [undefined, __cm_out, __cm_err]; e.__cm_out = __cm_out; e.__cm_err = __cm_err; throw e; }`;
  const out: WorkerTestOutcome = { ok: false, value: "", stdout: "", stderr: "", timeMs: 0 };
  try {
    const [value, stdout, stderr] = new Function(body)() as [string | undefined, string, string];
    out.ok = true;
    out.stdout = stdout;
    out.stderr = stderr;
    out.value = job.mode === "stdio" ? stdout : String(value);
  } catch (e) {
    const o = e as { __cm_out?: string; __cm_err?: string };
    out.stdout = o?.__cm_out ?? "";
    out.stderr = o?.__cm_err ?? "";
    out.kind = "runtime_error";
    out.error = errText(e);
  }
  out.timeMs = Math.round(now() - t0);
  return out;
}

self.onmessage = (ev: MessageEvent<ToWorker>) => {
  const msg = ev.data;
  try {
    if (msg.type === "init") post({ type: "ready", id: msg.id, ms: 0 });
    else if (msg.type === "run") post({ type: "result", id: msg.id, result: run(msg.job) });
  } catch (e) {
    post({ type: "error", id: msg.id, message: String((e as Error)?.message ?? e) });
  }
};
