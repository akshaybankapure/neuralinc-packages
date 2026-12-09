import { compareOutputs, normaliseArgs } from "./compare.js";
import { detectEntry } from "./detect.js";
import type { FromWorker, WorkerJob, WorkerTestOutcome } from "./harness/shared.js";
import type {
  Language,
  ProgressEvent,
  RunRequest,
  RunResult,
  RunStatus,
  RunnerOptions,
  TestCase,
  TestResult,
  TestStatus,
  WorkerKind,
} from "./types.js";

export const PYODIDE_VERSION = "314.0.8";
export const CLANG_VERSION = "22.0.0-git20695-13";
/**
 * Every engine ships inside the package and is served from your own origin, next to the workers.
 * These paths are relative to `assetBaseUrl`; nothing is loaded from a third-party CDN.
 */
export const DEFAULT_PYODIDE_PATH = "pyodide/";
export const DEFAULT_CLANG_PATH = "clang/bundle.js";
export const DEFAULT_TEAVM_PATH = "teavm/";

const WORKER_FILES: Record<WorkerKind, string> = {
  javascript: "workers/javascript.worker.js",
  "javascript-native": "workers/javascript-native.worker.js",
  python: "workers/python.worker.js",
  "cpp-compiler": "workers/cpp-compiler.worker.js",
  "wasi-exec": "workers/wasi-exec.worker.js",
  "java-compiler": "workers/java-compiler.worker.js",
  "java-exec": "workers/java-exec.worker.js",
};

class TimeoutError extends Error {}
class CancelledError extends Error {}

/** One dedicated worker with request/response bookkeeping. */
class WorkerHandle {
  private worker: Worker;
  private nextId = 1;
  private pending = new Map<number, { resolve: (m: FromWorker) => void; reject: (e: Error) => void }>();
  dead = false;

  constructor(
    worker: Worker,
    private onProgress?: (m: Extract<FromWorker, { type: "progress" }>) => void,
  ) {
    this.worker = worker;
    worker.onmessage = (ev: MessageEvent<FromWorker>) => {
      const m = ev.data;
      if (m.type === "progress") return this.onProgress?.(m);
      const p = this.pending.get(m.id);
      if (!p) return;
      this.pending.delete(m.id);
      if (m.type === "error") p.reject(new Error(m.message));
      else p.resolve(m);
    };
    worker.onerror = (ev) => {
      ev.preventDefault?.();
      this.fail(new Error(`worker crashed: ${ev.message || "unknown error"}`));
    };
  }

  request(msg: Record<string, unknown>, opts: { timeoutMs?: number; signal?: AbortSignal; transfer?: Transferable[] } = {}) {
    if (this.dead) return Promise.reject(new Error("worker was terminated"));
    const id = this.nextId++;
    return new Promise<FromWorker>((resolve, reject) => {
      let timer: ReturnType<typeof setTimeout> | undefined;
      const onAbort = () => {
        this.terminate();
        reject(new CancelledError("cancelled"));
      };
      const done = () => {
        clearTimeout(timer);
        opts.signal?.removeEventListener("abort", onAbort);
      };
      this.pending.set(id, {
        resolve: (m) => (done(), resolve(m)),
        reject: (e) => (done(), reject(e)),
      });
      if (opts.timeoutMs) {
        timer = setTimeout(() => {
          this.pending.delete(id);
          this.terminate();
          reject(new TimeoutError("timeout"));
        }, opts.timeoutMs);
      }
      if (opts.signal) {
        if (opts.signal.aborted) return onAbort();
        opts.signal.addEventListener("abort", onAbort, { once: true });
      }
      this.worker.postMessage({ ...msg, id }, opts.transfer ?? []);
    });
  }

  private fail(e: Error) {
    for (const p of this.pending.values()) p.reject(e);
    this.pending.clear();
    this.terminate();
  }

  terminate() {
    if (this.dead) return;
    this.dead = true;
    this.worker.terminate();
    for (const p of this.pending.values()) p.reject(new Error("worker was terminated"));
    this.pending.clear();
  }
}

interface Pooled {
  handle: WorkerHandle;
  ready: Promise<number>;
}

function resolveBase(base: string | URL | undefined): URL {
  if (base) return new URL(String(base), typeof location !== "undefined" ? location.href : undefined);
  return new URL("./", import.meta.url);
}

/**
 * Runs untrusted solutions in Web Workers. Create one per page and reuse it: runtimes are loaded
 * lazily on first use per language and kept warm between runs.
 */
export class CodeRunner {
  private base: URL;
  private pool = new Map<WorkerKind, Pooled>();
  private interrupt: Int32Array | null = null;
  private queue: Promise<unknown> = Promise.resolve();

  constructor(private opts: RunnerOptions = {}) {
    this.base = resolveBase(opts.assetBaseUrl);
    if (typeof SharedArrayBuffer !== "undefined" && (globalThis as { crossOriginIsolated?: boolean }).crossOriginIsolated) {
      this.interrupt = new Int32Array(new SharedArrayBuffer(4));
    }
  }

  /** Languages this runner can execute in the browser. */
  static readonly languages: readonly Language[] = ["javascript", "python", "cpp", "java"];

  private spawn(kind: WorkerKind, language: Language): WorkerHandle {
    const url = new URL(WORKER_FILES[kind], this.base);
    const w = this.opts.createWorker ? this.opts.createWorker(kind, url) : new Worker(url, { type: "module", name: `code-runner-${kind}` });
    return new WorkerHandle(w, (m) => this.progress({ language, phase: m.phase, message: m.message, fraction: m.fraction }));
  }

  private progress(e: ProgressEvent) {
    this.opts.onProgress?.(e);
  }

  private config(kind: WorkerKind): Record<string, unknown> {
    switch (kind) {
      case "python":
        return { pyodideIndexUrl: this.asset(this.opts.pyodideIndexUrl, DEFAULT_PYODIDE_PATH, true), interruptBuffer: this.interrupt?.buffer };
      case "cpp-compiler":
        return {
          clangBundleUrl: this.asset(this.opts.clangBundleUrl, DEFAULT_CLANG_PATH),
          exceptionsLibUrl: new URL((this.opts.cppExceptionsUrl ?? "workers/cpp-eh").replace(/\/?$/, "/"), this.base).href,
          precompiledHeader: this.opts.cppPrecompiledHeader ?? "idle",
        };
      case "java-compiler":
        return { teavmBaseUrl: this.teavmBase() };
      default:
        return {};
    }
  }

  private jsKind(): WorkerKind {
    return this.opts.jsEngine === "native" ? "javascript-native" : "javascript";
  }

  private teavmBase(): string {
    return this.asset(this.opts.teavmBaseUrl, DEFAULT_TEAVM_PATH, true);
  }

  /** Resolves an engine location against `assetBaseUrl` (absolute URLs are kept as they are). */
  private asset(override: string | undefined, fallback: string, folder = false): string {
    const href = new URL(override ?? fallback, this.base).href;
    return folder && !href.endsWith("/") ? `${href}/` : href;
  }

  private get(kind: WorkerKind, language: Language): Pooled {
    const existing = this.pool.get(kind);
    if (existing && !existing.handle.dead) return existing;
    const handle = this.spawn(kind, language);
    const ready = handle.request({ type: "init", config: this.config(kind) }).then((m) => (m as { ms: number }).ms);
    const pooled = { handle, ready };
    ready.catch(() => handle.terminate());
    this.pool.set(kind, pooled);
    return pooled;
  }

  /** Starts downloading and initialising a language runtime ahead of the first run. */
  async preload(language: Language): Promise<void> {
    if (language === "cpp") await this.get("cpp-compiler", language).ready;
    else if (language === "java") await this.get("java-compiler", language).ready;
    else if (language === "javascript") await this.get(this.jsKind(), language).ready;
    else if (language === "python") await this.get(language, language).ready;
  }

  /** Terminates all workers. The runner can still be used; runtimes reload on demand. */
  dispose() {
    for (const p of this.pool.values()) p.handle.terminate();
    this.pool.clear();
  }

  /** Runs one request. Requests are serialised so runs never compete for CPU. */
  run(req: RunRequest): Promise<RunResult> {
    const p = this.queue.then(() => this.runNow(req));
    this.queue = p.catch(() => undefined);
    return p;
  }

  private async runNow(req: RunRequest): Promise<RunResult> {
    const timeoutMs = req.timeoutMs ?? 3000;
    const memoryLimitMb = req.memoryLimitMb ?? 256;
    const tests: TestCase[] = req.testCases?.length ? req.testCases : [];
    const plain = tests.length === 0;
    const mode = plain ? "stdio" : (req.mode ?? "function");
    const result: RunResult = {
      status: "finished",
      testResults: [],
      passed: 0,
      total: tests.length,
      output: "",
      stderr: "",
      compile_output: "",
      timings: { loadMs: 0, compileMs: 0, runMs: 0 },
    };

    if (!CodeRunner.languages.includes(req.language)) {
      if (this.opts.fallback) return this.opts.fallback(req);
      result.status = "internal_error";
      result.stderr = `Language '${req.language}' is not supported in the browser yet.`;
      return result;
    }

    let entry: { name: string; isMethod: boolean } | null = null;
    if (mode === "function") {
      entry = detectEntry(req.code, req.language, req.entry);
      if (!entry) {
        result.status = "compile_error";
        result.compile_output = "Could not find the function to call. Define the function from the starter code (or pass `entry`).";
        return result;
      }
    }

    const t0 = performance.now();
    let exec: (job: WorkerJob) => Promise<WorkerTestOutcome>;
    let cleanup = () => {};

    try {
      if (req.language === "cpp" || req.language === "java") {
        const lang = req.language;
        const compiler = this.get(lang === "cpp" ? "cpp-compiler" : "java-compiler", lang);
        await compiler.ready;
        result.timings.loadMs = Math.round(performance.now() - t0);
        this.progress({ language: lang, phase: "compile", message: "Compiling" });
        const c = (await compiler.handle.request(
          {
            type: "run",
            job: { code: req.code, mode, entry: entry?.name, isMethod: entry?.isMethod, input: "", timeoutMs, memoryLimitMb },
          },
          { signal: req.signal, timeoutMs: 120_000 },
        )) as unknown as { ok: boolean; wasm?: Uint8Array; diagnostics: string; ms: number };
        result.timings.compileMs = c.ms;
        result.compile_output = c.diagnostics;
        if (!c.ok || !c.wasm) {
          result.status = "compile_error";
          result.testResults = tests.map((t, i) => this.blank(t, i, "compile_error"));
          return result;
        }
        const program = c.wasm;
        const module = lang === "cpp" ? await WebAssembly.compile(program as BufferSource) : null;
        let runner: WorkerHandle | null = null;
        const fresh = async () => {
          runner = this.spawn(lang === "cpp" ? "wasi-exec" : "java-exec", lang);
          await runner.request(
            lang === "cpp" ? { type: "load", module } : { type: "load", wasm: program, teavmBaseUrl: this.teavmBase() },
            { timeoutMs: 30_000 },
          );
          return runner;
        };
        exec = async (job) => {
          const r = runner && !runner.dead ? runner : await fresh();
          return ((await r.request({ type: "run", job }, { timeoutMs: job.timeoutMs + 250, signal: req.signal })) as { result: WorkerTestOutcome }).result;
        };
        cleanup = () => (runner as WorkerHandle | null)?.terminate();
      } else {
        const kind: WorkerKind = req.language === "javascript" ? this.jsKind() : "python";
        const pooled = this.get(kind, req.language);
        await pooled.ready;
        result.timings.loadMs = Math.round(performance.now() - t0);
        exec = async (job) => {
          const w = this.get(kind, req.language);
          await w.ready;
          if (this.interrupt) Atomics.store(this.interrupt, 0, 0);
          let softTimer: ReturnType<typeof setTimeout> | undefined;
          if (kind === "python" && this.interrupt) {
            // SIGINT first, so a cross-origin-isolated page keeps its warm interpreter.
            softTimer = setTimeout(() => Atomics.store(this.interrupt!, 0, 2), job.timeoutMs);
          }
          try {
            const grace = kind === "python" && this.interrupt ? 1500 : 250;
            const m = await w.handle.request({ type: "run", job }, { timeoutMs: job.timeoutMs + grace, signal: req.signal });
            const out = (m as { result: WorkerTestOutcome }).result;
            if (out.kind === "memory_limit_exceeded") w.handle.terminate(); // heap cannot shrink; start clean
            return out;
          } finally {
            clearTimeout(softTimer);
          }
        };
      }
    } catch (e) {
      if (e instanceof CancelledError) {
        result.status = "cancelled";
        return result;
      }
      result.status = "internal_error";
      result.stderr = `Failed to load the ${req.language} runtime: ${(e as Error).message}`;
      return result;
    }

    const runStart = performance.now();
    try {
      if (plain) {
        const out = await this.safeExec(exec, {
          code: req.code, mode: "stdio", input: req.stdin ?? "", timeoutMs, memoryLimitMb,
        });
        result.output = out.stdout || out.value;
        result.stderr = [out.stderr, out.error].filter(Boolean).join("\n");
        result.status = out.ok ? "finished" : (out.kind as RunStatus) ?? "runtime_error";
        return result;
      }

      let stop = false;
      for (let i = 0; i < tests.length; i++) {
        const t = tests[i];
        if (stop) {
          result.testResults.push(this.blank(t, i, "skipped"));
          continue;
        }
        let input: string;
        try {
          input = mode === "function" ? normaliseArgs(t.input) : t.input;
        } catch (e) {
          result.testResults.push({ ...this.blank(t, i, "runtime_error"), stderr: (e as Error).message });
          continue;
        }
        const out = await this.safeExec(exec, {
          code: req.code,
          mode,
          entry: entry?.name,
          isMethod: entry?.isMethod,
          input,
          timeoutMs,
          memoryLimitMb,
          argTypes: req.argTypes,
        });
        const expected = t.expected ?? "";
        let status: TestStatus;
        if (!out.ok) status = out.kind ?? "runtime_error";
        else status = compareOutputs(out.value, expected, t, req.compare ?? (mode === "stdio" ? "trimmed" : "json"), req.floatTolerance) ? "passed" : "wrong_answer";
        const tr: TestResult = {
          id: t.id ?? i + 1,
          passed: status === "passed",
          status,
          input: t.hidden ? "(hidden)" : t.input,
          expected: t.hidden ? "(hidden)" : expected,
          actual: t.hidden ? "(hidden)" : out.ok ? out.value : (out.error ?? ""),
          stdout: t.hidden ? "" : out.stdout,
          stderr: out.ok || !out.error || out.stderr.includes(out.error) ? out.stderr : [out.stderr, out.error].filter(Boolean).join("\n"),
          timeMs: out.timeMs,
        };
        result.testResults.push(tr);
        if (tr.passed) result.passed++;
        if (!tr.passed && (req.stopOnFirstFailure || status === "time_limit_exceeded")) stop = true;
      }
      const ce = result.testResults.find((r) => r.status === "compile_error");
      if (ce && !result.compile_output) result.compile_output = ce.actual;
      const firstFail = result.testResults.find((r) => !r.passed && r.status !== "skipped");
      result.status = !firstFail ? "accepted" : (firstFail.status as RunStatus);
      return result;
    } catch (e) {
      if (e instanceof CancelledError) {
        result.status = "cancelled";
        return result;
      }
      throw e;
    } finally {
      result.timings.runMs = Math.round(performance.now() - runStart);
      cleanup();
    }
  }

  private async safeExec(exec: (j: WorkerJob) => Promise<WorkerTestOutcome>, job: WorkerJob): Promise<WorkerTestOutcome> {
    try {
      return await exec(job);
    } catch (e) {
      if (e instanceof CancelledError) throw e;
      if (e instanceof TimeoutError)
        return { ok: false, value: "", stdout: "", stderr: "", kind: "time_limit_exceeded", error: `Time limit exceeded (${job.timeoutMs} ms)`, timeMs: job.timeoutMs };
      const msg = (e as Error).message;
      const oom = /out of memory|allocation failed|Array buffer allocation/i.test(msg);
      return {
        ok: false, value: "", stdout: "", stderr: "",
        kind: oom ? "memory_limit_exceeded" : "runtime_error",
        error: oom ? `Memory limit exceeded (${job.memoryLimitMb} MB)` : msg,
        timeMs: 0,
      };
    }
  }

  private blank(t: TestCase, i: number, status: TestStatus): TestResult {
    return {
      id: t.id ?? i + 1, passed: false, status,
      input: t.hidden ? "(hidden)" : t.input, expected: t.hidden ? "(hidden)" : (t.expected ?? ""),
      actual: "", stdout: "", stderr: "", timeMs: 0,
    };
  }
}
