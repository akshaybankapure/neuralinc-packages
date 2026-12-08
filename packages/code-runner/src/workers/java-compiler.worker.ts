/// <reference lib="webworker" />
import {
  CM_JSON_JAVA,
  CM_NODES_JAVA,
  CM_SCANNER_JAVA,
  CM_STDIN_JAVA,
  LIST_NODE_JAVA,
  TREE_NODE_JAVA,
  buildJavaMain,
  buildJavaStdioMain,
  javaSignature,
  publicClassName,
  shimStdin,
} from "../harness/java.js";
import { definesType } from "../detect.js";
import type { FromWorker, WorkerJob } from "../harness/shared.js";

declare const self: DedicatedWorkerGlobalScope;

interface TeaVMDiagnostic {
  type: string;
  severity: string;
  fileName: string | null;
  lineNumber: number;
  message: string;
}
interface TeaVMCompiler {
  setSdk(b: Int8Array): void;
  setTeaVMClasslib(b: Int8Array): void;
  addSourceFile(path: string, content: string): void;
  clearSourceFiles(): void;
  clearOutputFiles(): void;
  onDiagnostic(cb: (d: TeaVMDiagnostic) => void): { destroy(): void };
  compile(): boolean;
  generateWebAssembly(o: { outputName: string; mainClass: string; obfuscated?: boolean; strictMode?: boolean }): Promise<boolean>;
  getWebAssemblyOutputFile(name: string): Int8Array;
}

let compiler: TeaVMCompiler | null = null;
const post = (m: FromWorker) => self.postMessage(m);

async function fetchBytes(url: string, label: string): Promise<Int8Array> {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`Failed to download ${label} (${r.status}) from ${url}`);
  return new Int8Array(await r.arrayBuffer());
}

async function init(config: Record<string, unknown>) {
  const base = String(config.teavmBaseUrl);
  post({ type: "progress", phase: "download", message: "Loading Java compiler" });
  const runtime = await import(/* @vite-ignore */ /* webpackIgnore: true */ `${base}compiler.wasm-runtime.js`);
  const [teavm, sdk, classlib] = await Promise.all([
    runtime.load(`${base}compiler.wasm`),
    fetchBytes(`${base}compile-classlib-teavm.bin`, "Java class library"),
    fetchBytes(`${base}runtime-classlib-teavm.bin`, "TeaVM runtime library"),
  ]);
  compiler = teavm.exports.createCompiler() as TeaVMCompiler;
  compiler.setSdk(sdk);
  compiler.setTeaVMClasslib(classlib);
  // Warm-up compile so the first real submission is fast.
  await compileFiles({ "CmWarm.java": "public class CmWarm { public static void main(String[] a) { System.out.println(1); } }" }, "CmWarm");
}

async function compileFiles(files: Record<string, string>, mainClass: string) {
  const c = compiler!;
  c.clearSourceFiles();
  c.clearOutputFiles();
  const diags: TeaVMDiagnostic[] = [];
  const reg = c.onDiagnostic((d) =>
    diags.push({ type: d.type, severity: d.severity, fileName: d.fileName, lineNumber: d.lineNumber, message: d.message }),
  );
  try {
    for (const [path, src] of Object.entries(files)) c.addSourceFile(path, src);
    const ok = c.compile() && (await c.generateWebAssembly({ outputName: "solution", mainClass, obfuscated: false }));
    return { ok, diags, wasm: ok ? c.getWebAssemblyOutputFile("solution.wasm") : null };
  } finally {
    reg.destroy();
  }
}

async function compile(job: WorkerJob) {
  const t0 = performance.now();
  const files: Record<string, string> = {};
  let userFile: string;
  if (job.mode === "function") {
    const className = job.isMethod ? "Solution" : (publicClassName(job.code) ?? "Solution");
    userFile = `${publicClassName(job.code) ?? "Solution"}.java`;
    files[userFile] = job.code;
    const sig = javaSignature(job.code, job.entry!);
    if (!sig) return { ok: false, diagnostics: `Could not read the signature of method '${job.entry}'.`, ms: 0 };
    files["CmJson.java"] = CM_JSON_JAVA;
    files["CmNodes.java"] = CM_NODES_JAVA;
    if (!definesType(job.code, "java", "ListNode")) files["ListNode.java"] = LIST_NODE_JAVA;
    if (!definesType(job.code, "java", "TreeNode")) files["TreeNode.java"] = TREE_NODE_JAVA;
    files["CmMain.java"] = buildJavaMain({ entry: job.entry!, isMethod: !!job.isMethod, className, sig });
  } else {
    const cls = publicClassName(job.code) ?? "Main";
    userFile = `${cls}.java`;
    files[userFile] = shimStdin(job.code);
    files["CmStdin.java"] = CM_STDIN_JAVA;
    files["CmScanner.java"] = CM_SCANNER_JAVA;
    files["CmMain.java"] = buildJavaStdioMain(cls);
  }
  const r = await compileFiles(files, "CmMain");
  const diagnostics = r.diags
    .filter((d) => d.severity === "error")
    .map((d) => {
      const file = d.fileName && d.fileName !== userFile && /^Cm|^(List|Tree)Node/.test(d.fileName) ? "<judge harness>" : (d.fileName ?? "");
      return `${file}${d.lineNumber > 0 ? `:${d.lineNumber}` : ""}: error: ${d.message}`;
    })
    .join("\n");
  const ms = Math.round(performance.now() - t0);
  if (!r.ok || !r.wasm) return { ok: false, diagnostics: diagnostics || "Compilation failed", ms };
  return { ok: true, wasm: new Uint8Array(r.wasm.buffer, r.wasm.byteOffset, r.wasm.byteLength).slice(), diagnostics, ms };
}

self.onmessage = async (ev: MessageEvent) => {
  const msg = ev.data as { type: string; id: number; config?: Record<string, unknown>; job?: WorkerJob };
  try {
    if (msg.type === "init") {
      const t0 = performance.now();
      await init(msg.config ?? {});
      post({ type: "ready", id: msg.id, ms: Math.round(performance.now() - t0) });
    } else if (msg.type === "run") {
      const r = await compile(msg.job!);
      const transfer = r.wasm ? [r.wasm.buffer as ArrayBuffer] : [];
      self.postMessage({ type: "compiled", id: msg.id, ...r }, transfer);
    }
  } catch (e) {
    post({ type: "error", id: msg.id, message: String((e as Error)?.message ?? e) });
  }
};
