/// <reference lib="webworker" />
import { BITS_STDCPP, JUDGE_HEADER, buildCppSource } from "../harness/cpp.js";
import { definesType, usesCppExceptions } from "../detect.js";
import type { FromWorker, WorkerJob } from "../harness/shared.js";

declare const self: DedicatedWorkerGlobalScope;
type Tree = { [name: string]: string | Uint8Array | Tree };
type RunClang = (
  args: string[],
  files: Tree,
  opts?: { stdout?: (b: Uint8Array | null) => void; stderr?: (b: Uint8Array | null) => void; fetchProgress?: (p: { done: number; total: number }) => void },
) => Promise<Tree>;

let runClang: RunClang | null = null;
let config: { clangBundleUrl: string; exceptionsLibUrl: string; precompiledHeader: "idle" | "eager" | "off"; optLevel: string } = {
  clangBundleUrl: "",
  exceptionsLibUrl: "",
  precompiledHeader: "idle",
  optLevel: "-O2",
};
let pch: Uint8Array | null = null;
let pchBuilding: Promise<void> | null = null;
let idleTimer: ReturnType<typeof setTimeout> | undefined;
const post = (m: FromWorker) => self.postMessage(m);

const BITS = "#pragma once\n" + BITS_STDCPP;
const BASE_FLAGS = ["-std=c++20", "-fno-exceptions", "-Wno-everything", "-Icm"];
// Code that uses try/catch/throw is compiled with WebAssembly exception handling (the legacy
// instructions, supported by Chrome 95+, Firefox 100+ and Safari 15.2+) and linked against a C++
// library built with exceptions on, fetched only the first time such code is compiled.
const EH_FLAGS = ["-std=c++20", "-fwasm-exceptions", "-mllvm", "-wasm-use-legacy-eh=true", "-Wno-everything", "-Icm"];
const EH_LIBS = ["libc++.a", "libc++abi.a", "libunwind.a"];
let ehLibs: Promise<Tree> | null = null;

function exceptionLibs(): Promise<Tree> {
  ehLibs ??= (async () => {
    post({ type: "progress", phase: "download", message: "Downloading C++ exception support" });
    const entries = await Promise.all(
      EH_LIBS.map(async (name) => {
        const res = await fetch(new URL(name, config.exceptionsLibUrl));
        if (!res.ok) throw new Error(`Could not load C++ exception support (${name}: HTTP ${res.status})`);
        return [name, new Uint8Array(await res.arrayBuffer())] as const;
      }),
    );
    return Object.fromEntries(entries) as Tree;
  })();
  ehLibs.catch(() => (ehLibs = null));
  return ehLibs;
}

function sysroot(): Tree {
  return { cm: { bits: { "stdc++.h": BITS }, "judge.h": JUDGE_HEADER } };
}

// ---- tiny IndexedDB cache for the precompiled header ----
const DB = "neuralinc-code-runner";
function idb<T>(mode: IDBTransactionMode, fn: (s: IDBObjectStore) => IDBRequest<T>): Promise<T | undefined> {
  return new Promise((resolve) => {
    try {
      const open = indexedDB.open(DB, 1);
      open.onupgradeneeded = () => open.result.createObjectStore("kv");
      open.onerror = () => resolve(undefined);
      open.onsuccess = () => {
        const tx = open.result.transaction("kv", mode);
        const req = fn(tx.objectStore("kv"));
        req.onsuccess = () => resolve(req.result);
        req.onerror = () => resolve(undefined);
      };
    } catch {
      resolve(undefined);
    }
  });
}
// Keyed on compiler URL, flags and header text: any change invalidates the cache.
let headerHash = 0;
for (let i = 0; i < JUDGE_HEADER.length; i++) headerHash = (Math.imul(headerHash, 31) + JUDGE_HEADER.charCodeAt(i)) | 0;
const pchKey = () => `pch:${config.clangBundleUrl}:${config.optLevel}:${headerHash}`;

async function init(c: Record<string, unknown>) {
  config = { ...config, ...(c as Partial<typeof config>) };
  post({ type: "progress", phase: "download", message: "Loading C++ compiler" });
  const mod = await import(/* @vite-ignore */ /* webpackIgnore: true */ config.clangBundleUrl);
  runClang = mod.runClang as RunClang;
  if (config.precompiledHeader !== "off") {
    const cached = await idb<Uint8Array>("readonly", (s) => s.get(pchKey()));
    if (cached instanceof Uint8Array) pch = cached;
  }
  // Warm-up: forces the compiler and its resources to download and instantiate now.
  await runClang(["clang++", ...BASE_FLAGS, "-c", "w.cpp", "-o", "w.o"], { "w.cpp": "int main(){}" }, {
    fetchProgress: ({ done, total }) =>
      post({ type: "progress", phase: "download", message: "Downloading C++ compiler", fraction: total ? done / total : undefined }),
  });
}

async function buildPch() {
  if (!runClang || pch || pchBuilding || config.precompiledHeader === "off") return;
  pchBuilding = (async () => {
    try {
      const out = await runClang!(
        ["clang++", ...BASE_FLAGS, config.optLevel, "-x", "c++-header", "cm/judge.h", "-o", "judge.pch"],
        sysroot(),
      );
      const bytes = out["judge.pch"];
      if (bytes instanceof Uint8Array) {
        pch = bytes;
        await idb("readwrite", (s) => s.put(bytes, pchKey()));
      }
    } catch {
      // Precompiled header is an optimisation only.
    } finally {
      pchBuilding = null;
    }
  })();
  await pchBuilding;
}

async function compile(job: WorkerJob & { memoryLimitMb: number }) {
  if (!runClang) throw new Error("compiler not initialised");
  if (pchBuilding) await pchBuilding;
  const t0 = performance.now();
  const exceptions = usesCppExceptions(job.code);
  const { source, usesJudgeHeader } = buildCppSource({
    exceptions,
    code: job.code,
    mode: job.mode,
    entry: job.entry,
    isMethod: job.isMethod,
    userDefinesListNode: definesType(job.code, "cpp", "ListNode"),
    userDefinesTreeNode: definesType(job.code, "cpp", "TreeNode"),
  });
  const files: Tree = { ...sysroot(), "solution.cpp": source };
  const flags = [...(exceptions ? EH_FLAGS : BASE_FLAGS), config.optLevel];
  if (exceptions) {
    files.eh = await exceptionLibs();
    flags.push("-Leh", "-lunwind");
  } else if (pch && usesJudgeHeader) {
    files["judge.pch"] = pch;
    flags.push("-include-pch", "judge.pch");
  }
  const maxMem = Math.ceil((job.memoryLimitMb * 1048576) / 65536) * 65536;
  let diagnostics = "";
  const dec = new TextDecoder();
  try {
    const out = await runClang(
      [
        "clang++",
        ...flags,
        "solution.cpp",
        "-o",
        "solution.wasm",
        "-Wl,--stack-first",
        "-Wl,-z,stack-size=16777216",
        `-Wl,--max-memory=${maxMem}`,
      ],
      files,
      { stderr: (b) => b && (diagnostics += dec.decode(b, { stream: true })) },
    );
    const wasm = out["solution.wasm"] as Uint8Array;
    return { ok: true, wasm, diagnostics, ms: Math.round(performance.now() - t0) };
  } catch {
    diagnostics = diagnostics
      .split("\n")
      .filter((l) => !/^clang\+\+: error: linker command failed/.test(l))
      .join("\n")
      .replace(/^harness\.cpp:.*$/gm, (l) => l.replace("harness.cpp", "<judge harness>"))
      .trim();
    return { ok: false, diagnostics: diagnostics || "Compilation failed", ms: Math.round(performance.now() - t0) };
  }
}

self.onmessage = async (ev: MessageEvent) => {
  const msg = ev.data as { type: string; id: number; config?: Record<string, unknown>; job?: WorkerJob };
  try {
    if (msg.type === "init") {
      const t0 = performance.now();
      await init(msg.config ?? {});
      if (!pch && config.precompiledHeader === "eager") await buildPch();
      post({ type: "ready", id: msg.id, ms: Math.round(performance.now() - t0) });
    } else if (msg.type === "run") {
      clearTimeout(idleTimer);
      const r = await compile(msg.job as WorkerJob);
      // Once the user has been idle for a while, build the precompiled header (~10 s, once; then
      // cached in IndexedDB). It cuts later compiles from ~3-4 s to under 1 s.
      if (!pch && config.precompiledHeader === "idle") idleTimer = setTimeout(buildPch, 20000);
      const transfer = r.wasm ? [r.wasm.buffer as ArrayBuffer] : [];
      self.postMessage({ type: "compiled", id: msg.id, ...r }, transfer);
    }
  } catch (e) {
    post({ type: "error", id: msg.id, message: String((e as Error)?.message ?? e) });
  }
};
