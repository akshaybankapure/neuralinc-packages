# Changelog

## 0.2.0

- C++ exceptions: `try`/`catch`/`throw` now work, including exceptions thrown by the standard library (`stoi`, `vector::at`, ...). Code that uses them is compiled with WebAssembly exception handling and linked against an exception-enabled libc++ (~1.7 MB, downloaded only when needed; new option `cppExceptionsUrl`). Uncaught exceptions are reported as runtime errors with their message.
- `scripts/build-cpp-eh.sh` rebuilds that library from the pinned LLVM sources.

## 0.1.0

First release.

- `CodeRunner` runs JavaScript (QuickJS), Python (Pyodide 314), C++ (Clang 22 via YoWASP) and Java (TeaVM javac) in Web Workers.
- Function mode with automatic entry detection, `ListNode`/`TreeNode` support and JSON comparison; stdio mode for competitive-style programs.
- Per-test timeouts, memory limits, cancellation with `AbortSignal`, hidden tests.
- C++ precompiled header cached in IndexedDB (compiles drop from ~3-4 s to under 2 s).
- `runJudge0Compatible` drop-in for Judge0-style `{ code, languageId, testCases }` endpoints.
- `code-runner` CLI to self-host workers, Pyodide, Clang and the Java compiler.
