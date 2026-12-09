export type Language = "javascript" | "python" | "cpp" | "java";

/** How a problem feeds input to the user's code. */
export type RunMode =
  /** LeetCode style: `input` is a JSON array of arguments, the return value is compared to `expected`. */
  | "function"
  /** Competitive style: `input` is written to stdin, stdout is compared to `expected`. */
  | "stdio";

export interface TestCase {
  id?: string | number;
  /** function mode: JSON array of arguments, e.g. `[[2,7,11,15], 9]`. stdio mode: raw stdin text. */
  input: string;
  /** function mode: JSON of the expected return value. stdio mode: expected stdout. */
  expected?: string;
  /** Hidden tests run normally but their input/expected/actual are blanked in the result. */
  hidden?: boolean;
}

export type CompareMode =
  /** Parse both sides as JSON and deep-compare (numbers within `floatTolerance`). Falls back to `trimmed`. */
  | "json"
  /** Same as `json`, but top-level arrays are compared as multisets. */
  | "json-unordered"
  /** Compare text after normalising line endings and trailing whitespace on each line. */
  | "trimmed"
  | "exact";

export type CompareFn = (actual: string, expected: string, test: TestCase) => boolean;

export interface RunRequest {
  language: Language;
  code: string;
  testCases?: TestCase[];
  mode?: RunMode;
  /**
   * Name of the function or `Solution` method to call in function mode.
   * Auto-detected when omitted (first top-level function, or first public method of `class Solution`).
   */
  entry?: string;
  /** Wall-clock limit per test case, in ms. Default 3000. Compilation is not counted. */
  timeoutMs?: number;
  /** Memory limit in MB. Hard for JavaScript and C++, best effort for Python. Default 256. */
  memoryLimitMb?: number;
  compare?: CompareMode | CompareFn;
  /** Absolute tolerance for numbers in `json` comparison. Default 1e-6. */
  floatTolerance?: number;
  /** Stop after the first failing test. Default false. */
  stopOnFirstFailure?: boolean;
  /** Per-argument hint for linked structures in function mode, e.g. `["ListNode", null]`. Auto-detected from type hints / JSDoc / C++ signatures. */
  argTypes?: ("ListNode" | "TreeNode" | null)[];
  /** Free-form stdin for a plain run with no test cases. */
  stdin?: string;
  signal?: AbortSignal;
}

export type TestStatus =
  | "passed"
  | "wrong_answer"
  | "runtime_error"
  | "time_limit_exceeded"
  | "memory_limit_exceeded"
  | "compile_error"
  | "skipped";

export interface TestResult {
  id: string | number;
  passed: boolean;
  status: TestStatus;
  input: string;
  expected: string;
  actual: string;
  /** Anything the user's code printed (function mode) or wrote to stderr. */
  stdout: string;
  stderr: string;
  timeMs: number;
}

export type RunStatus =
  | "accepted"
  | "wrong_answer"
  | "runtime_error"
  | "time_limit_exceeded"
  | "memory_limit_exceeded"
  | "compile_error"
  | "internal_error"
  | "cancelled"
  /** A plain run with no test cases finished. */
  | "finished";

/** Shape intentionally matches codemamaa's existing /execute.php response so it is a drop-in. */
export interface RunResult {
  status: RunStatus;
  testResults: TestResult[];
  passed: number;
  total: number;
  /** stdout of a plain run (no test cases). */
  output: string;
  stderr: string;
  compile_output: string;
  timings: { loadMs: number; compileMs: number; runMs: number };
}

export interface RunnerOptions {
  /**
   * Where the worker bundles and runtime assets live. Defaults to the `dist/` folder next to this
   * module (resolved with `import.meta.url`). Set it to e.g. `/runner/` after copying
   * `node_modules/@neuralinc1/code-runner/dist/` into your public folder.
   */
  assetBaseUrl?: string | URL;
  /**
   * Pyodide folder (Python). Default: `<assetBaseUrl>pyodide/`, which ships in the package (~13 MB, the
   * interpreter and standard library only). Relative values resolve against `assetBaseUrl`.
   */
  pyodideIndexUrl?: string;
  /**
   * URL of the Clang bundle's `bundle.js` (C++). Default: `<assetBaseUrl>clang/bundle.js`, which ships in the
   * package (~100 MB on disk, ~27 MB gzipped over the wire). Relative values resolve against `assetBaseUrl`.
   */
  clangBundleUrl?: string;
  /**
   * C++ compiles take ~3-4 s cold. A precompiled standard-library header brings that under 1 s; it takes
   * ~10 s of worker CPU to build once and is then cached in IndexedDB. "idle" (default) builds it after
   * 20 s without compiles, "eager" right after the compiler loads, "off" never.
   */
  cppPrecompiledHeader?: "idle" | "eager" | "off";
  /**
   * Folder holding the exception-enabled C++ library (`libc++.a`, `libc++abi.a`, `libunwind.a`, ~1.7 MB),
   * downloaded only the first time a submission uses try/catch/throw. Default: `<assetBaseUrl>workers/cpp-eh/`,
   * which `copy-assets` fills in.
   */
  cppExceptionsUrl?: string;
  /**
   * Folder holding TeaVM's `compiler.wasm-runtime.js`, `compiler.wasm`, `compile-classlib-teavm.bin` and
   * `runtime-classlib-teavm.bin` (Java). Default: `<assetBaseUrl>teavm/`, which ships in the package (~7.5 MB).
   */
  teavmBaseUrl?: string;
  /**
   * Engine for JavaScript. "quickjs" (default) is a fully separate interpreter with a hard memory limit
   * and no access to browser APIs, but recursion is capped at ~1000 frames. "native" uses the browser's
   * engine inside the worker with network/storage APIs removed: much faster, ~10^4 recursion depth, no
   * memory cap.
   */
  jsEngine?: "quickjs" | "native";
  /** Called with human-readable loading progress ("Downloading C++ compiler 40%"). */
  onProgress?: (event: ProgressEvent) => void;
  /** Handles languages the browser runner does not support (e.g. Java), for example by calling your existing judge. */
  fallback?: (req: RunRequest) => Promise<RunResult>;
  /** Custom Worker factory, for bundlers that need a specific `new Worker(...)` form. */
  createWorker?: (kind: WorkerKind, url: URL) => Worker;
}

export type WorkerKind = "javascript" | "javascript-native" | "python" | "cpp-compiler" | "wasi-exec" | "java-compiler" | "java-exec";

export interface ProgressEvent {
  language: Language;
  phase: "download" | "init" | "compile" | "run";
  message: string;
  /** 0..1 when known. */
  fraction?: number;
}
