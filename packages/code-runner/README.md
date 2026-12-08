# @neuralinc1/code-runner

Run and judge user code **entirely in the browser**: JavaScript, Python, C++ and Java, each in its own Web Worker, with per-test timeouts, memory limits and LeetCode-style test harnesses. No judge server, no per-run cost.

Built for coding-practice sites (it powers client-side runs on [codemamaa](https://codemamaa.com)), and aimed at standard-library DSA solutions rather than heavy compute.

| Language | Runtime | First load (compressed) | Compile | Notes |
| --- | --- | --- | --- | --- |
| JavaScript | [QuickJS](https://github.com/justjake/quickjs-emscripten) in WebAssembly (default), or the browser's own engine | ~0.25 MB | none | QuickJS: hard memory limit, no browser APIs. Native: faster, deeper recursion |
| Python 3.14 | [Pyodide](https://pyodide.org) 314 | ~6 MB, ~2 s init | none | `collections`, `heapq`, `bisect`, `typing`… pre-imported like LeetCode |
| C++20 | [Clang/LLD 22](https://github.com/YoWASP/clang) compiled to WebAssembly | ~23 MB, cached | 3–4 s, **0.3–2 s** with the cached precompiled header | `bits/stdc++.h`, libc++, exceptions (+1.7 MB, only when used) |
| Java | [TeaVM javac](https://github.com/konsoletyper/teavm-javac) | ~7.5 MB, self-hosted | 0.2–0.4 s | TeaVM class library (no reflection); `Scanner`/`BufferedReader` on stdin are shimmed |

Everything downloads lazily, per language, the first time that language runs (or when you call `preload`), and is then cached by the browser.

## Install

```bash
npm install @neuralinc1/code-runner
```

## Quick start

```ts
import { CodeRunner } from "@neuralinc1/code-runner";

const runner = new CodeRunner();

const result = await runner.run({
  language: "python",
  code: `
class Solution:
    def twoSum(self, nums: List[int], target: int) -> List[int]:
        seen = {}
        for i, x in enumerate(nums):
            if target - x in seen:
                return [seen[target - x], i]
            seen[x] = i
`,
  testCases: [
    { input: "[[2,7,11,15], 9]", expected: "[0,1]" },
    { input: "[[3,2,4], 6]", expected: "[1,2]" },
  ],
  timeoutMs: 2000,
  memoryLimitMb: 256,
});

result.status;       // "accepted" | "wrong_answer" | "runtime_error" | "time_limit_exceeded" | "memory_limit_exceeded" | "compile_error" | ...
result.testResults;  // [{ id, passed, status, input, expected, actual, stdout, stderr, timeMs }, ...]
```

Create **one** `CodeRunner` per page and reuse it: runtimes stay warm between runs. Runs are queued, so they never compete for CPU.

### Two ways to feed input

**Function mode** (default, LeetCode style). `input` is a JSON array of arguments; the return value is serialised to JSON and compared with `expected`.

- The function is found automatically: the first public method of `class Solution`, otherwise the first top-level function. Pass `entry: "name"` to choose.
- `ListNode` and `TreeNode` are predefined in every language (LeetCode definitions) unless your code defines its own. Arrays are converted to lists and level-order trees from the parameter type: C++ and Java read it from the signature, Python from type hints, JavaScript from JSDoc (`@param {ListNode} head`); or pass `argTypes: ["ListNode", null]`.
- A `void` / `None` result returns the first argument, for in-place problems like "sort colors".
- Anything the solution prints is captured separately in `testResults[i].stdout`.

**stdio mode** (`mode: "stdio"`). `input` is written to stdin and stdout is compared with `expected` (trailing whitespace ignored). Works with `input()`/`sys.stdin`, `cin`/`scanf`, `Scanner`/`BufferedReader`, and Node's `require("fs").readFileSync(0)` / `readline`.

With no `testCases` at all, `run` just executes the program with optional `stdin` and returns `output`/`stderr`.

### Comparing output

`compare: "json"` (default in function mode) deep-compares JSON with a float tolerance (`floatTolerance`, default `1e-6`). Also available: `"json-unordered"` (top-level arrays as multisets), `"trimmed"` (default in stdio mode), `"exact"`, or your own `(actual, expected, test) => boolean`.

## Hosting the runtime files

The package ships small worker bundles in `dist/workers/`. The big runtimes load at run time:

| Option | Default | When to change |
| --- | --- | --- |
| `assetBaseUrl` | the package's own `dist/` folder, resolved with `import.meta.url` | If your bundler does not copy the workers (see below) |
| `pyodideIndexUrl` | jsDelivr, pinned Pyodide 314.0.8 | To self-host or pin a different build |
| `clangBundleUrl` | jsDelivr, pinned `@yowasp/clang` | To self-host |
| `teavmBaseUrl` | `<assetBaseUrl>teavm/` | **Required for Java**: teavm.org sends no CORS headers, so the Java compiler must be self-hosted |

The CLI copies or downloads everything into a folder you serve as static files:

```bash
npx code-runner copy-assets public/runner                 # workers + QuickJS (~0.6 MB)
npx code-runner copy-assets public/runner --with-pyodide  # + Python (npm i -D pyodide@314.0.8 first)
npx code-runner copy-assets public/runner --with-clang    # + C++ (npm i -D @yowasp/clang first)
npx code-runner fetch-java  public/runner/teavm           # + Java (~7.5 MB from teavm.org)
```

```ts
const runner = new CodeRunner({
  assetBaseUrl: "/runner/",
  teavmBaseUrl: "/runner/teavm/",
  // pyodideIndexUrl: "/runner/pyodide/",
  // clangBundleUrl: "/runner/clang/bundle.js",
});
```

**Vite:** add the package to `optimizeDeps.exclude` so Vite keeps the `new URL("./workers/…", import.meta.url)` references intact, or use `copy-assets` + `assetBaseUrl` as above.

## Drop-in for a Judge0-style endpoint

If your app currently POSTs `{ code, languageId, testCases }` to a Judge0 wrapper, swap the `fetch` for:

```ts
import { CodeRunner, runJudge0Compatible } from "@neuralinc1/code-runner";

const runner = new CodeRunner({ assetBaseUrl: "/runner/", teavmBaseUrl: "/runner/teavm/" });
const data = await runJudge0Compatible(runner, { code, languageId: 71, testCases });
// data.testResults[i] has id / passed / input / expected / actual, like before
```

It maps Judge0 language ids (71 Python, 63 JavaScript, 54 C++, 62 Java and their variants) and accepts the legacy `"JSON.stringify([...])"` input strings.

Languages you do not want to run in the browser can still go to your server: pass `fallback: (req) => fetch(...)` and remove them from the list with your own routing.

## Options

```ts
new CodeRunner({
  assetBaseUrl?: string | URL,
  pyodideIndexUrl?: string,
  clangBundleUrl?: string,
  teavmBaseUrl?: string,
  jsEngine?: "quickjs" | "native",                    // default "quickjs"
  cppPrecompiledHeader?: "idle" | "eager" | "off",   // default "idle"
  onProgress?: (e: { language, phase: "download" | "init" | "compile" | "run", message, fraction? }) => void,
  fallback?: (req: RunRequest) => Promise<RunResult>,
  createWorker?: (kind, url: URL) => Worker,          // for bundlers that need a literal `new Worker(...)`
});

runner.run({
  language: "javascript" | "python" | "cpp" | "java",
  code: string,
  testCases?: { id?, input: string, expected?: string, hidden?: boolean }[],
  mode?: "function" | "stdio",
  entry?: string,
  argTypes?: ("ListNode" | "TreeNode" | null)[],
  timeoutMs?: number,          // per test, default 3000; compile time is not counted
  memoryLimitMb?: number,      // default 256
  compare?: "json" | "json-unordered" | "trimmed" | "exact" | ((actual, expected, test) => boolean),
  floatTolerance?: number,
  stopOnFirstFailure?: boolean,
  stdin?: string,
  signal?: AbortSignal,        // cancel a run; the worker is terminated
});

runner.preload(language);      // warm a runtime ahead of the first run
runner.dispose();              // terminate all workers
```

`hidden: true` tests run normally but their input, expected and actual values are replaced by `"(hidden)"` in the result.

## Limits and guarantees

| | JavaScript | Python | C++ | Java |
| --- | --- | --- | --- | --- |
| Timeout | QuickJS: in-engine interrupt; native: worker restarted | `KeyboardInterrupt` if the page is cross-origin isolated, else the worker is restarted (~2 s) | worker terminated | worker terminated |
| Memory limit | QuickJS: hard; native: none | checked after each test (heap cannot be capped up front) | hard (`--max-memory`) | not enforced (WebAssembly GC heap) |
| Recursion depth | QuickJS ~1,000 frames; native ~4,000+ | `sys.setrecursionlimit(3000)` | ~10⁵ frames (16 MB stack) | a few thousand frames |
| Network / DOM | none (native engine: `fetch`, `XMLHttpRequest`, `WebSocket`, `importScripts` and storage are removed from the worker) | Pyodide's `js` module can reach the worker's `fetch` | none | none |

After a time-limit failure the remaining tests are skipped, since the program would very likely time out again.

**Security model.** Each language runs in a dedicated worker with no DOM access. The code being run belongs to the person whose browser runs it, so the sandbox protects your page from accidents (infinite loops, memory blowups, crashes), not the user from themselves. **Results computed in the browser can be forged by the user**: if a verdict matters (leaderboards, certificates), re-check it on the server.

C++ exceptions (`try`/`catch`/`throw`, including the ones the standard library throws, such as `stoi` and `vector::at`) work: code that uses them is compiled with WebAssembly exception handling and linked against a C++ library built with exceptions on. That library (~1.7 MB, `dist/workers/cpp-eh/`) is downloaded only the first time such code runs, and that code skips the precompiled header, so it compiles in 3–4 s. It runs in Chrome 95+, Firefox 100+ and Safari 15.2+. An exception that escapes the solution is reported as a runtime error with its `what()` message.

Known gaps: a null-pointer read in C++ returns garbage instead of crashing, as in all WebAssembly. Java uses TeaVM's class library: most of `java.util` and `java.lang` work, reflection does not.

## Development

```bash
npm install
npm run build
npm test                                   # unit tests (Java harness tests use a local JDK when present)
CHROME_PATH=/usr/bin/google-chrome npm run test:e2e [javascript|python|cpp] [--isolated]
```

The end-to-end suite serves the package with a tiny static server and drives headless Chrome through ~40 cases: correct answers, wrong answers, runtime errors, infinite loops, memory bombs, linked lists, trees, stdin, and the precompiled-header path for C++. Java is exercised against TeaVM's hosted compiler and in the unit tests with a local JDK.

## License

MIT. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for the runtimes this package bundles or loads (quickjs-emscripten is bundled under its MIT license).
