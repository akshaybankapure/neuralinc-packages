import { build } from "esbuild";
import { cpSync, mkdirSync, readdirSync, rmSync } from "node:fs";
import { createRequire } from "node:module";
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
execSync("npx tsc -p tsconfig.json", { stdio: "inherit" });
// Worker entry points have no public types.
for (const f of readdirSync("dist/workers")) if (f.endsWith(".d.ts")) rmSync(`dist/workers/${f}`);
console.log("built dist/");
