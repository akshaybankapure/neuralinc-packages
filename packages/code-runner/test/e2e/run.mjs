import { chromium } from "playwright";
import { serve } from "./server.mjs";
import { cases, nativeJsCases } from "./cases.mjs";
// Every engine is loaded from the package's own dist/ with default options; any request to another
// origin fails the run, proving nothing depends on a CDN. Run with CHROME_PATH=... to use a system Chrome.
const only = process.argv[2];
const isolated = process.argv.includes("--isolated");
const server = await serve();
const base = `http://127.0.0.1:${server.address().port}`;
const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined, args: ["--no-sandbox"] });
const page = await browser.newPage();
const offsite = [];
await page.context().route("**/*", (route) => {
  const u = route.request().url();
  if (u.startsWith(base + "/") || u.startsWith("data:") || u.startsWith("blob:")) return route.continue();
  offsite.push(u);
  return route.abort();
});
page.on("console", (m) => m.type() === "error" && console.log("  [console]", m.text()));
page.on("pageerror", (e) => console.log("  [pageerror]", e.message));
await page.goto(`${base}/test/e2e/page.html${isolated ? "?isolated" : ""}`);
await page.waitForFunction(() => window.ready);
let fail = 0;
for (const [lang, list] of Object.entries(cases)) {
  if (only && only !== lang && !only.startsWith("--")) continue;
  const t0 = Date.now();
  await page.evaluate((l) => runner.preload(l), lang);
  console.log(`${lang}: runtime ready in ${Date.now() - t0} ms`);
  for (const [name, req, check] of list) {
    const r = await page.evaluate((q) => runner.run(q), { language: lang, ...req });
    const ok = check(r);
    if (ok !== true) fail++;
    console.log(`  ${ok === true ? "PASS" : "FAIL"} ${name}  [${r.status}; compile ${r.timings.compileMs} ms, run ${r.timings.runMs} ms]${ok === true ? "" : "\n      " + ok}`);
  }
}
if (!only || only === "javascript" || only.startsWith("--")) {
  await page.evaluate(() => { window.rn = new runner.constructor({ assetBaseUrl: "/dist/", jsEngine: "native" }); });
  console.log("javascript (native engine):");
  for (const [name, req, check] of nativeJsCases()) {
    const r = await page.evaluate((q) => rn.run(q), { language: "javascript", ...req });
    const ok = check(r);
    if (ok !== true) fail++;
    console.log(`  ${ok === true ? "PASS" : "FAIL"} [native] ${name} [${r.status}; run ${r.timings.runMs} ms]${ok === true ? "" : "\n      " + ok}`);
  }
}
if (!only || only === "cpp") {
  const t0 = Date.now();
  await page.evaluate(() => { window.r2 = new runner.constructor({ assetBaseUrl: "/dist/", cppPrecompiledHeader: "eager" }); return r2.preload("cpp"); });
  if (process.argv.includes("--quick")) { console.log("skipping PCH pass"); }
  console.log(`cpp with precompiled header: ready (incl. PCH build) in ${Date.now() - t0} ms`);
  for (const [name, req, check] of cases.cpp) {
    const r = await page.evaluate((q) => r2.run(q), { language: "cpp", ...req });
    const ok = check(r);
    if (ok !== true) fail++;
    console.log(`  ${ok === true ? "PASS" : "FAIL"} [PCH] ${name} [${r.status}; compile ${r.timings.compileMs} ms]${ok === true ? "" : "\n      " + ok}`);
  }
}
if (offsite.length) { fail++; console.log(`FAIL requests left the site:\n  ${[...new Set(offsite)].join("\n  ")}`); }
else console.log("no requests left the site");
console.log(isolated ? "(cross-origin isolated)" : "(not isolated)", fail ? `${fail} failed` : "all passed");
await browser.close(); server.close(); process.exit(fail ? 1 : 0);
