#!/usr/bin/env node
// Helper CLI for self-hosting the runtime assets.
//   code-runner copy-assets <dir> [--with-pyodide] [--with-clang]
//   code-runner fetch-java <dir> [--from <url>]
import { cpSync, existsSync, mkdirSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const dist = resolve(here, "../dist");
const require = createRequire(import.meta.url);
const [cmd, target, ...rest] = process.argv.slice(2);
const flag = (f) => rest.includes(f);
const opt = (f) => (rest.includes(f) ? rest[rest.indexOf(f) + 1] : undefined);

const TEAVM_FILES = ["compiler.wasm-runtime.js", "compiler.wasm", "compile-classlib-teavm.bin", "runtime-classlib-teavm.bin"];
const TEAVM_DEFAULT = "https://teavm.org/playground/4/";

function usage(code = 1) {
  console.log(`Usage:
  code-runner copy-assets <dir> [--with-pyodide] [--with-clang]
      Copies the worker bundles into <dir> (serve it and pass its URL as assetBaseUrl).
      --with-pyodide  also copy the 'pyodide' package to <dir>/pyodide/ (install it first)
      --with-clang    also copy '@yowasp/clang' to <dir>/clang/ (install it first)
  code-runner fetch-java <dir> [--from <url>]
      Downloads TeaVM's in-browser Java compiler (~7.5 MB) into <dir>.
      teavm.org sends no CORS headers, so Java needs these files self-hosted.`);
  process.exit(code);
}

function pkgDir(name) {
  try {
    return dirname(require.resolve(`${name}/package.json`));
  } catch {
    console.error(`'${name}' is not installed. Run: npm install ${name}`);
    process.exit(1);
  }
}

if (!cmd || cmd === "--help" || cmd === "-h") usage(0);
if (!target) usage();
const out = resolve(target);
mkdirSync(out, { recursive: true });

if (cmd === "copy-assets") {
  cpSync(join(dist, "workers"), join(out, "workers"), { recursive: true, filter: (p) => !p.endsWith(".d.ts") });
  console.log(`workers -> ${join(out, "workers")}`);
  if (flag("--with-pyodide")) {
    const p = pkgDir("pyodide");
    cpSync(p, join(out, "pyodide"), { recursive: true, filter: (f) => !/\.(d\.ts|map|md|html)$/.test(f) });
    console.log(`pyodide -> ${join(out, "pyodide")}  (pass pyodideIndexUrl: "<assetBaseUrl>pyodide/")`);
  }
  if (flag("--with-clang")) {
    const p = pkgDir("@yowasp/clang");
    cpSync(join(p, "gen"), join(out, "clang"), { recursive: true });
    console.log(`clang -> ${join(out, "clang")}  (pass clangBundleUrl: "<assetBaseUrl>clang/bundle.js")`);
  }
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
  if (!existsSync(join(out, "NOTICE.txt"))) {
    writeFileSync(
      join(out, "NOTICE.txt"),
      "TeaVM and teavm-javac (https://github.com/konsoletyper/teavm-javac) are licensed under the Apache License 2.0.\n" +
        "The bundled javac and Java class library come from OpenJDK, licensed under GPLv2 with the Classpath Exception.\n",
    );
  }
  console.log(`Java assets -> ${out}  (pass teavmBaseUrl pointing at this folder)`);
} else usage();
