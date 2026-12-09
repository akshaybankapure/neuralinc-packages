# Third-party notices

`@neuralinc1/code-runner` bundles the following projects. Their licenses apply to those parts.

| Component | Used for | License | Bundled? |
| --- | --- | --- | --- |
| [quickjs-emscripten](https://github.com/justjake/quickjs-emscripten) (`quickjs-emscripten-core`, `@jitl/quickjs-wasmfile-release-sync`) by Jake Teton-Landis | JavaScript sandbox | MIT | Yes, in `dist/workers/javascript.worker.js` and `quickjs.wasm` |
| [QuickJS](https://bellard.org/quickjs/) by Fabrice Bellard and Charlie Gordon | JavaScript engine inside quickjs-emscripten | MIT | Yes (inside `quickjs.wasm`) |
| [Pyodide](https://pyodide.org) | Python runtime | MPL-2.0 (CPython: PSF License) | Yes, interpreter and standard library in `dist/pyodide/` |
| [YoWASP Clang/LLD](https://github.com/YoWASP/clang) (`@yowasp/clang`) | C++ compiler | Apache-2.0 with LLVM exceptions (YoWASP packaging: ISC); includes wasi-libc (MIT/Apache-2.0) | Yes, in `dist/clang/` |
| [LLVM libc++, libc++abi, libunwind](https://github.com/llvm/llvm-project) | C++ standard library with exceptions | Apache-2.0 with LLVM exceptions | Yes, prebuilt in `dist/workers/cpp-eh/` (rebuild: `scripts/build-cpp-eh.sh`) |
| [teavm-javac](https://github.com/konsoletyper/teavm-javac) / [TeaVM](https://teavm.org) by Alexey Andreev | Java compiler and runtime | Apache-2.0; includes OpenJDK components under GPLv2 with the Classpath Exception | Yes, in `dist/teavm/` |

The full MIT license text of quickjs-emscripten is reproduced below, as its license requires.

```
The MIT License

quickjs-emscripten copyright (c) 2019-2024 Jake Teton-Landis

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
