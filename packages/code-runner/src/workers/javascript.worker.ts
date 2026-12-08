/// <reference lib="webworker" />
import { newQuickJSWASMModuleFromVariant, newVariant, type QuickJSWASMModule } from "quickjs-emscripten-core";
import RELEASE_SYNC from "@jitl/quickjs-wasmfile-release-sync";
import { JS_NODE_TYPES, JS_PRELUDE, JS_STDIO_PRELUDE, jsArgTypes, jsRunnerCall } from "../harness/javascript.js";
import { definesType } from "../detect.js";
import type { FromWorker, ToWorker, WorkerJob, WorkerTestOutcome } from "../harness/shared.js";

declare const self: DedicatedWorkerGlobalScope;
let QuickJS: QuickJSWASMModule | null = null;
let initConfig: Record<string, unknown> = {};
/**
 * QuickJS counts its own stack, but the browser's native stack for a worker runs out first (~2000
 * frames in Chrome). Keeping QuickJS's limit below that makes deep recursion a catchable
 * "stack overflow" instead of a host RangeError that corrupts the WebAssembly instance.
 */
const QUICKJS_STACK_BYTES = 192 * 1024;
const post = (m: FromWorker) => self.postMessage(m);

async function init(config: Record<string, unknown>): Promise<void> {
  initConfig = config;
  const wasmLocation = (config.quickjsWasmUrl as string) ?? new URL("./quickjs.wasm", import.meta.url).href;
  QuickJS = await newQuickJSWASMModuleFromVariant(newVariant(RELEASE_SYNC, { wasmLocation }));
}

function errText(e: unknown): string {
  if (e && typeof e === "object") {
    const o = e as { name?: string; message?: string; stack?: string };
    const head = o.name && o.message !== undefined ? `${o.name}: ${o.message}` : JSON.stringify(e);
    const stack = (o.stack ?? "")
      .split("\n")
      .filter((l) => l.includes("solution.js"))
      .join("\n");
    return stack ? `${head}\n${stack}` : head;
  }
  return String(e);
}

function run(job: WorkerJob): WorkerTestOutcome {
  if (!QuickJS) throw new Error("QuickJS not initialised");
  const t0 = performance.now();
  const rt = QuickJS.newRuntime();
  rt.setMemoryLimit(job.memoryLimitMb * 1024 * 1024);
  rt.setMaxStackSize(QUICKJS_STACK_BYTES);
  const deadline = Date.now() + job.timeoutMs;
  let timedOut = false;
  rt.setInterruptHandler(() => (Date.now() > deadline ? (timedOut = true) : false));
  const vm = rt.newContext();
  const outcome: WorkerTestOutcome = { ok: false, value: "", stdout: "", stderr: "", timeMs: 0 };
  try {
    let script = JS_PRELUDE;
    if (job.mode === "stdio") {
      script += `var __cm_stdin = ${JSON.stringify(job.input)};\n` + JS_STDIO_PRELUDE;
    }
    // LeetCode-style node types, unless the user brought their own.
    const [, listDef, treeDef] = JS_NODE_TYPES.split("\n");
    if (!definesType(job.code, "javascript", "ListNode")) script += listDef + "\n";
    if (!definesType(job.code, "javascript", "TreeNode")) script += treeDef + "\n";
    // Prelude is evaluated separately so line numbers in errors match the user's code.
    const pre = vm.evalCode(script, "prelude.js");
    if (pre.error) throw new Error("prelude failed: " + JSON.stringify(vm.dump(pre.error)));
    pre.value.dispose();

    const tail =
      job.mode === "stdio"
        ? `\n;__cm_flush_readline(); undefined;`
        : `\n;${jsRunnerCall(job.entry ?? "", !!job.isMethod, job.input, job.argTypes ?? jsArgTypes(job.code, job.entry ?? ""))}`;
    const res = vm.evalCode(job.code + tail, "solution.js");
    const dumpStr = (name: string) => {
      const h = vm.getProp(vm.global, name);
      const s = vm.getString(h);
      h.dispose();
      return s;
    };
    outcome.stdout = dumpStr("__cm_out");
    outcome.stderr = dumpStr("__cm_err");
    if (res.error) {
      const err = vm.dump(res.error);
      res.error.dispose();
      if (err && typeof err === "object" && (err as { __cm_exit?: boolean }).__cm_exit) {
        outcome.ok = true;
        outcome.value = outcome.stdout;
      } else if (timedOut) {
        outcome.kind = "time_limit_exceeded";
        outcome.error = `Time limit exceeded (${job.timeoutMs} ms)`;
      } else {
        const text = errText(err);
        outcome.kind = /out of memory/i.test(text) ? "memory_limit_exceeded" : "runtime_error";
        outcome.error = /stack overflow/.test(text) ? text.replace("stack overflow", "stack overflow (recursion too deep)") : text;
      }
    } else {
      const v = vm.dump(res.value);
      res.value.dispose();
      outcome.ok = true;
      outcome.value = job.mode === "stdio" ? outcome.stdout : String(v);
    }
  } catch (e) {
    // A host-level error (native stack overflow, wasm abort) leaves the QuickJS instance unusable.
    QuickJS = null;
    const msg = String((e as Error)?.message ?? e);
    outcome.kind = timedOut ? "time_limit_exceeded" : "runtime_error";
    outcome.error = timedOut
      ? `Time limit exceeded (${job.timeoutMs} ms)`
      : /call stack/i.test(msg)
        ? "InternalError: stack overflow (recursion too deep for the QuickJS engine; try jsEngine: \"native\")"
        : msg;
  } finally {
    outcome.timeMs = Math.round(performance.now() - t0);
    try {
      if (QuickJS) {
        vm.dispose();
        rt.dispose();
      }
    } catch {
      // A runtime that hit its memory limit can fail to free cleanly; it is discarded either way.
    }
  }
  return outcome;
}

self.onmessage = async (ev: MessageEvent<ToWorker>) => {
  const msg = ev.data;
  try {
    if (msg.type === "init") {
      const t0 = performance.now();
      await init(msg.config);
      post({ type: "ready", id: msg.id, ms: Math.round(performance.now() - t0) });
    } else if (msg.type === "run") {
      if (!QuickJS) await init(initConfig);
      post({ type: "result", id: msg.id, result: run(msg.job) });
    }
  } catch (e) {
    post({ type: "error", id: msg.id, message: String((e as Error)?.message ?? e) });
  }
};
