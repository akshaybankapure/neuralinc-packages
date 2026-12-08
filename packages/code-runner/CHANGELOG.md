# Changelog

## 0.1.0 (unreleased)

First release.

- `CodeRunner` runs JavaScript (QuickJS), Python (Pyodide 314), C++ (Clang 22 via YoWASP) and Java (TeaVM javac) in Web Workers.
- Function mode with automatic entry detection, `ListNode`/`TreeNode` support and JSON comparison; stdio mode for competitive-style programs.
- Per-test timeouts, memory limits, cancellation with `AbortSignal`, hidden tests.
- C++ precompiled header cached in IndexedDB (compiles drop from ~3-4 s to under 2 s).
- `runJudge0Compatible` drop-in for Judge0-style `{ code, languageId, testCases }` endpoints.
- `code-runner` CLI to self-host workers, Pyodide, Clang and the Java compiler.
