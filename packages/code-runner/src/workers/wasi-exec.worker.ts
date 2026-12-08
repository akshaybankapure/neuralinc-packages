/// <reference lib="webworker" />
import { makeWasi, ProcExit } from "./wasi.js";
import { RESULT_MARK, type FromWorker, type ToWorker, type WorkerJob, type WorkerTestOutcome } from "../harness/shared.js";

declare const self: DedicatedWorkerGlobalScope;
let module: WebAssembly.Module | null = null;
const post = (m: FromWorker) => self.postMessage(m);

async function run(job: WorkerJob): Promise<WorkerTestOutcome> {
  if (!module) throw new Error("no program loaded");
  const wasi = makeWasi(job.input);
  const t0 = performance.now();
  const inst = await WebAssembly.instantiate(module, wasi.imports as WebAssembly.Imports);
  const memory = inst.exports.memory as WebAssembly.Memory;
  wasi.bindMemory(memory);
  let exitCode = 0;
  let trap: unknown = null;
  try {
    (inst.exports._start as () => void)();
  } catch (e) {
    if (e instanceof ProcExit) exitCode = e.code;
    else trap = e;
  }
  const timeMs = Math.round(performance.now() - t0);
  let stdout = wasi.stdout();
  const stderr = wasi.stderr();
  let value = stdout;
  let returned = false;
  if (job.mode === "function") {
    const i = stdout.lastIndexOf(RESULT_MARK);
    if (i >= 0) {
      value = stdout.slice(i + RESULT_MARK.length);
      stdout = stdout.slice(0, i);
      returned = true;
    }
  }
  const out: WorkerTestOutcome = { ok: false, value, stdout, stderr, timeMs };
  const memMb = memory.buffer.byteLength / 1048576;
  if (/bad_alloc|std::length_error|Cannot allocate/.test(stderr)) {
    out.kind = "memory_limit_exceeded";
    out.error = `Memory limit exceeded (${job.memoryLimitMb} MB)`;
  } else if (trap) {
    const msg = String((trap as Error)?.message ?? trap);
    if (memMb >= job.memoryLimitMb * 0.9) {
      out.kind = "memory_limit_exceeded";
      out.error = `Memory limit exceeded (${job.memoryLimitMb} MB)`;
    } else if (isWasmException(trap)) {
      out.kind = "runtime_error";
      out.error = "Runtime error: uncaught C++ exception";
    } else if (/call stack|stack overflow|out of bounds/i.test(msg)) {
      out.kind = "runtime_error";
      out.error = `Runtime error: stack overflow or invalid memory access (${msg})`;
    } else if (/unreachable/.test(msg)) {
      out.kind = "runtime_error";
      out.error = stderr.trim() || "Runtime error: program aborted (failed assertion, abort(), or an uncaught exception)";
    } else {
      out.kind = "runtime_error";
      out.error = `Runtime error: ${msg}`;
    }
  } else if (exitCode !== 0 && !(job.mode === "function" && returned)) {
    out.kind = "runtime_error";
    out.error = exitCode === 70 ? stderr.trim() : `Program exited with code ${exitCode}`;
  } else if (job.mode === "function" && !returned) {
    out.kind = "runtime_error";
    out.error = "Program ended before returning a result (did it call exit()?)";
  } else {
    out.ok = true;
  }
  return out;
}

self.onmessage = async (ev: MessageEvent<ToWorker | { type: "load"; id: number; module: WebAssembly.Module }>) => {
  const msg = ev.data;
  try {
    if (msg.type === "load") {
      module = msg.module;
      post({ type: "ready", id: msg.id, ms: 0 });
    } else if (msg.type === "run") {
      post({ type: "result", id: msg.id, result: await run(msg.job) });
    } else if (msg.type === "init") {
      post({ type: "ready", id: msg.id, ms: 0 });
    }
  } catch (e) {
    post({ type: "error", id: msg.id, message: String((e as Error)?.message ?? e) });
  }
};

/** A C++ exception that escaped main() (only possible when compiled with exceptions on). */
function isWasmException(e: unknown): boolean {
  const Exc = (WebAssembly as unknown as { Exception?: new (...a: never[]) => unknown }).Exception;
  return typeof Exc === "function" && e instanceof Exc;
}
