/// <reference lib="webworker" />
import { ERROR_MARK, RESULT_MARK, type FromWorker, type WorkerJob, type WorkerTestOutcome } from "../harness/shared.js";

declare const self: DedicatedWorkerGlobalScope;
type Load = (wasm: Uint8Array, opts: { installImports?: (imports: Record<string, Record<string, unknown>>) => void }) => Promise<{
  exports: { main: (args: string[]) => void };
}>;
let load: Load | null = null;
let wasm: Uint8Array | null = null;
const post = (m: FromWorker) => self.postMessage(m);

function describe(e: unknown): string {
  const err = e as { message?: string; name?: string; stack?: string };
  const msg = err?.message ?? String(e);
  if (/Maximum call stack/i.test(msg) || err?.name === "RangeError") return "java.lang.StackOverflowError";
  return msg.replace(/^Error: /, "");
}

async function run(job: WorkerJob): Promise<WorkerTestOutcome> {
  if (!load || !wasm) throw new Error("no program loaded");
  let stdout = "";
  let stderr = "";
  const t0 = performance.now();
  const app = await load(wasm, {
    installImports(imports) {
      const con = imports.teavmConsole;
      con.putcharStdout = (c: number) => {
        if (stdout.length < 1 << 20) stdout += String.fromCharCode(c);
      };
      con.putcharStderr = (c: number) => {
        if (stderr.length < 1 << 20) stderr += String.fromCharCode(c);
      };
    },
  });
  const out: WorkerTestOutcome = { ok: false, value: "", stdout: "", stderr: "", timeMs: 0 };
  try {
    app.exports.main([job.input]);
    out.ok = true;
  } catch (e) {
    const text = describe(e);
    out.kind = /OutOfMemory|allocation failed|out of memory/i.test(text) ? "memory_limit_exceeded" : "runtime_error";
    out.error = out.kind === "memory_limit_exceeded" ? "java.lang.OutOfMemoryError" : text;
  }
  out.timeMs = Math.round(performance.now() - t0);
  const em = stdout.lastIndexOf(ERROR_MARK);
  if (em >= 0) {
    const thrown = stdout.slice(em + ERROR_MARK.length);
    stdout = stdout.slice(0, em);
    out.ok = false;
    out.kind = /OutOfMemoryError/.test(thrown) ? "memory_limit_exceeded" : "runtime_error";
    out.error = thrown.startsWith("java.lang.StackOverflowError") ? "java.lang.StackOverflowError" : `Exception in thread "main" ${thrown}`;
  }
  let value = stdout;
  if (job.mode === "function") {
    const i = stdout.lastIndexOf(RESULT_MARK);
    if (i >= 0) {
      value = stdout.slice(i + RESULT_MARK.length);
      stdout = stdout.slice(0, i);
    } else if (out.ok && em < 0) {
      out.ok = false;
      out.kind = "runtime_error";
      out.error = "Program ended before returning a result (did it call System.exit()?)";
    }
  }
  out.value = value;
  out.stdout = stdout;
  out.stderr = stderr;
  return out;
}

self.onmessage = async (ev: MessageEvent) => {
  const msg = ev.data as { type: string; id: number; wasm?: Uint8Array; teavmBaseUrl?: string; job?: WorkerJob };
  try {
    if (msg.type === "load") {
      const runtime = await import(/* @vite-ignore */ /* webpackIgnore: true */ `${msg.teavmBaseUrl}compiler.wasm-runtime.js`);
      load = runtime.load as Load;
      wasm = msg.wasm!;
      post({ type: "ready", id: msg.id, ms: 0 });
    } else if (msg.type === "run") {
      post({ type: "result", id: msg.id, result: await run(msg.job!) });
    }
  } catch (e) {
    post({ type: "error", id: msg.id, message: String((e as Error)?.message ?? e) });
  }
};
