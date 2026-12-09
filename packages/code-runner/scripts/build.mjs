import { build } from "esbuild";
import { cpSync, existsSync, mkdirSync, readdirSync, rmSync } from "node:fs";
import { createRequire } from "node:module";
import { join } from "node:path";
import { execSync } from "node:child_process";

const require = createRequire(import.meta.url);
rmSync("dist", { recursive: true, force: true });
mkdirSync("dist/workers", { recursive: true });

const common = { bundle: true, format: "esm", platform: "browser", target: "es2022", sourcemap: true, legalComments: "linked", logLevel: "warning" };
await build({ ...common, entryPoints: ["src/index.ts"], outfile: "dist/index.js" });
await build({
  ...common,
  entryPoints: ["javascript", "javascript-native", "python", "cpp-compiler", "wasi-exec", "java-compiler", "java-exec"].map((n) => `src/workers/${n}.worker.ts`),
  outdir: "dist/workers",
  minify: true,
});
cpSync(require.resolve("@jitl/quickjs-wasmfile-release-sync/wasm"), "dist/workers/quickjs.wasm");
// Exception-enabled C++ library, rebuilt by scripts/build-cpp-eh.sh.
cpSync("vendor/cpp-eh", "dist/workers/cpp-eh", { recursive: true });

// Finds an installed package's folder even when its "exports" hide package.json.
const pkgDir = (name) => {
  const dir = require.resolve.paths(name).map((p) => join(p, name)).find((d) => existsSync(join(d, "package.json")));
  if (!dir) throw new Error(`${name} is not installed`);
  return dir;
};

// Language engines ship inside the package, so a host never depends on a third-party CDN at runtime.
// Pyodide: only the interpreter and the standard library (no scientific packages).
const pyodideDir = pkgDir("pyodide");
mkdirSync("dist/pyodide", { recursive: true });
for (const f of ["pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"])
  cpSync(join(pyodideDir, f), join("dist/pyodide", f));
// Clang/LLD for C++ (YoWASP build of LLVM): bundle.js loads its .wasm and resource tarball relative to itself.
const clangDir = pkgDir("@yowasp/clang");
cpSync(join(clangDir, "gen"), "dist/clang", { recursive: true });
// TeaVM's in-browser javac for Java, committed under vendor/teavm (see .github/workflows/vendor-teavm.yml).
for (const f of ["compiler.wasm-runtime.js", "compiler.wasm", "compile-classlib-teavm.bin", "runtime-classlib-teavm.bin"])
  if (!existsSync(join("vendor/teavm", f))) throw new Error(`vendor/teavm/${f} is missing; run the "Vendor TeaVM" workflow`);
cpSync("vendor/teavm", "dist/teavm", { recursive: true });

execSync("npx tsc -p tsconfig.json", { stdio: "inherit" });
// Worker entry points have no public types.
for (const f of readdirSync("dist/workers")) if (f.endsWith(".d.ts")) rmSync(`dist/workers/${f}`);
console.log("built dist/");
