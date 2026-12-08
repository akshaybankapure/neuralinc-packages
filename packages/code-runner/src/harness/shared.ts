/** Messages between the main-thread runner and its workers. */
export type ToWorker =
  | { type: "init"; id: number; config: Record<string, unknown> }
  | { type: "run"; id: number; job: WorkerJob };

export type FromWorker =
  | { type: "ready"; id: number; ms: number }
  | { type: "progress"; message: string; fraction?: number; phase: "download" | "init" | "compile" | "run" }
  | { type: "result"; id: number; result: WorkerTestOutcome }
  | { type: "compiled"; id: number; ok: boolean; wasm?: Uint8Array; diagnostics: string; ms: number }
  | { type: "error"; id: number; message: string };

export interface WorkerJob {
  code: string;
  mode: "function" | "stdio";
  entry?: string;
  isMethod?: boolean;
  /** function mode: JSON array of args. stdio: stdin text. */
  input: string;
  timeoutMs: number;
  memoryLimitMb: number;
  /** Per-argument hint for linked structures, e.g. ["ListNode", null]. */
  argTypes?: (string | null)[];
}

export interface WorkerTestOutcome {
  ok: boolean;
  /** function mode: JSON of the return value. stdio: stdout. */
  value: string;
  stdout: string;
  stderr: string;
  error?: string;
  kind?: "runtime_error" | "time_limit_exceeded" | "memory_limit_exceeded" | "compile_error";
  timeMs: number;
}

/** Separates the user's own prints from the harness result on stdout. */
export const RESULT_MARK = "\u0001CMRESULT\u0001";

/** Printed by the Java harness when user code throws (TeaVM cannot hand exception messages to JS). */
export const ERROR_MARK = "\u0002CMERROR\u0002";

/** Tolerant cap so a runaway print loop cannot exhaust memory. */
export const OUTPUT_LIMIT = 1 << 20;

export function capAppend(buf: string, s: string): string {
  if (buf.length >= OUTPUT_LIMIT) return buf;
  const next = buf + s;
  return next.length > OUTPUT_LIMIT ? next.slice(0, OUTPUT_LIMIT) + "\n…output truncated" : next;
}
