#!/usr/bin/env node
// Helper CLI for self-hosting the runtime assets.
//   code-runner copy-assets <dir> [--without-python] [--without-cpp] [--without-java]
//   code-runner fetch-java <dir> [--from <url>]
import { cpSync, existsSync, mkdirSync, writeFileSync } from "node:fs";
import { join, resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const dist = resolve(here, "../dist");
const [cmd, target, ...rest] = process.argv.slice(2);
const flag = (f) => rest.includes(f);
const opt = (f) => (rest.includes(f) ? rest[rest.indexOf(f) + 1] : undefined);

const TEAVM_FILES = ["compiler.wasm-runtime.js", "compiler.wasm", "compile-classlib-teavm.bin", "runtime-classlib-teavm.bin"];
const TEAVM_DEFAULT = "https://teavm.org/playground/4/";

function usage(code = 1) {
  console.log(`Usage:
  code-runner copy-assets <dir> [--without-python] [--without-cpp] [--without-java]
      Copies the workers and every language engine into <dir>, so your site serves all of them
      itself and nothing is loaded from a third-party CDN. Serve <dir> and pass its URL as
      assetBaseUrl. Sizes on disk: Python ~13 MB, C++ ~100 MB, Java ~7.5 MB. Leave out the
      languages you do not offer with the --without-* flags.
  code-runner fetch-java <dir> [--from <url>]
      Downloads a different build of TeaVM's in-browser Java compiler into <dir>.
      Not needed normally: the package already ships one in dist/teavm/.`);
  process.exit(code);
}

if (!cmd || cmd === "--help" || cmd === "-h") usage(0);
if (!target) usage();
const out = resolve(target);
mkdirSync(out, { recursive: true });

if (cmd === "copy-assets") {
  const parts = [
    ["workers", true],
    ["pyodide", !flag("--without-python")],
    ["clang", !flag("--without-cpp")],
    ["teavm", !flag("--without-java")],
  ];
  for (const [name, wanted] of parts) {
    if (!wanted) continue;
    const src = join(dist, name);
    if (!existsSync(src)) {
      console.error(`${src} is missing; reinstall @neuralinc1/code-runner.`);
      process.exit(1);
    }
    cpSync(src, join(out, name), { recursive: true, filter: (p) => !p.endsWith(".d.ts") });
    console.log(`${name} -> ${join(out, name)}`);
  }
  if (flag("--with-pyodide") || flag("--with-clang")) console.log("(--with-pyodide and --with-clang are no longer needed: engines are always copied.)");
  console.log(`Done. Pass assetBaseUrl pointing at ${out} as your site serves it (e.g. "/runner/").`);
} else if (cmd === "fetch-java") {
  const from = opt("--from") ?? TEAVM_DEFAULT;
  for (const f of TEAVM_FILES) {
    const url = new URL(f, from).href;
    const res = await fetch(url);
    if (!res.ok) {
      console.error(`Failed to download ${url}: HTTP ${res.status}`);
      process.exit(1);
    }
    const bytes = new Uint8Array(await res.arrayBuffer());
    writeFileSync(join(out, f), bytes);
    console.log(`${f} (${(bytes.length / 1048576).toFixed(1)} MB)`);
  }
  console.log(`Java assets -> ${out}  (pass teavmBaseUrl pointing at this folder)`);
} else usage();
