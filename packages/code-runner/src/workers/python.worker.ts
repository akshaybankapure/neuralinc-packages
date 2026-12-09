/// <reference lib="webworker" />
import { PY_HARNESS } from "../harness/python.js";
import type { FromWorker, ToWorker, WorkerJob, WorkerTestOutcome } from "../harness/shared.js";

declare const self: DedicatedWorkerGlobalScope;
// Typed loosely so the package does not need pyodide's types at build time.
type Pyodide = {
  runPython: (code: string) => unknown;
  globals: { get: (k: string) => (...a: unknown[]) => string };
  setInterruptBuffer: (b: Int32Array) => void;
  checkInterrupt: () => void;
  _module: { HEAP8: Int8Array };
};
let py: Pyodide | null = null;
let runFn: ((...a: unknown[]) => string) | null = null;
const post = (m: FromWorker) => self.postMessage(m);

async function init(config: Record<string, unknown>): Promise<void> {
  const indexURL = String(config.pyodideIndexUrl);
  post({ type: "progress", phase: "download", message: "Loading Python runtime" });
  // packageBaseUrl keeps Pyodide from ever falling back to its CDN for packages.
  const mod = await import(/* @vite-ignore */ /* webpackIgnore: true */ `${indexURL}pyodide.mjs`);
  py = (await mod.loadPyodide({ indexURL, packageBaseUrl: indexURL, fullStdLib: false, stdout: () => {}, stderr: () => {} })) as Pyodide;
  if (config.interruptBuffer) py.setInterruptBuffer(new Int32Array(config.interruptBuffer as SharedArrayBuffer));
  py.runPython(PY_HARNESS);
  runFn = py.globals.get("_cm_run");
}

function run(job: WorkerJob): WorkerTestOutcome & { heapBytes: number } {
  if (!py || !runFn) throw new Error("Pyodide not initialised");
  const t0 = performance.now();
  const raw = runFn(job.code, job.mode, job.entry ?? "", !!job.isMethod, job.input, job.argTypes ?? null, 3000);
  const r = JSON.parse(raw) as {
    ok: boolean;
    value: string;
    error: string | null;
    kind: WorkerTestOutcome["kind"] | null;
    stdout: string;
    stderr: string;
  };
  const heapBytes = py._module.HEAP8.buffer.byteLength;
  const out: WorkerTestOutcome & { heapBytes: number } = {
    ok: r.ok,
    value: r.value,
    stdout: r.stdout,
    stderr: r.stderr,
    timeMs: Math.round(performance.now() - t0),
    heapBytes,
  };
  if (!r.ok) {
    out.kind = r.kind ?? "runtime_error";
    out.error = r.kind === "time_limit_exceeded" ? `Time limit exceeded (${job.timeoutMs} ms)` : (r.error ?? "Error");
  } else if (heapBytes > job.memoryLimitMb * 1024 * 1024 + 64 * 1024 * 1024) {
    // Pyodide cannot cap its heap up front; flag runs that grew it past the limit (+ interpreter baseline).
    out.ok = false;
    out.kind = "memory_limit_exceeded";
    out.error = `Memory limit exceeded (heap grew to ${Math.round(heapBytes / 1048576)} MB)`;
  }
  return out;
}

self.onmessage = async (ev: MessageEvent<ToWorker>) => {
  const msg = ev.data;
  try {
    if (msg.type === "init") {
      const t0 = performance.now();
      await init(msg.config);
      post({ type: "ready", id: msg.id, ms: Math.round(performance.now() - t0) });
    } else if (msg.type === "run") {
      post({ type: "result", id: msg.id, result: run(msg.job) });
    }
  } catch (e) {
    post({ type: "error", id: msg.id, message: String((e as Error)?.message ?? e) });
  }
};
