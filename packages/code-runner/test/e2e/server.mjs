// Static server for e2e tests. Serves the package root; `?isolated` pages get COOP/COEP.
import http from "node:http";
import { createReadStream, existsSync, statSync } from "node:fs";
import { dirname, extname, join, normalize } from "node:path";
const root = new URL("../../", import.meta.url).pathname;
// /node_modules/<pkg>/... resolves through Node's resolution, so hoisted workspace installs work.
function resolveFile(pathname) {
  const m = /^\/node_modules\/((?:@[^/]+\/)?[^/]+)\/(.*)$/.exec(pathname);
  if (m) {
    // Walk up like Node does (handles hoisted workspace installs and packages without "./package.json" exports).
    for (let dir = root; ; dir = dirname(dir)) {
      const candidate = join(dir, "node_modules", m[1]);
      if (existsSync(candidate)) return join(candidate, m[2]);
      if (dirname(dir) === dir) throw new Error("not found");
    }
  }
  return normalize(join(root, pathname));
}
const types = { ".js": "text/javascript", ".mjs": "text/javascript", ".html": "text/html", ".wasm": "application/wasm", ".json": "application/json", ".zip": "application/zip", ".tar": "application/x-tar", ".map": "application/json" };
export function serve(port = 0) {
  const server = http.createServer((req, res) => {
    const url = new URL(req.url, "http://x");
    let file;
    try { file = resolveFile(decodeURIComponent(url.pathname)); } catch { res.writeHead(404).end(); return; }
    if (!file.startsWith(root) && !file.includes("/node_modules/")) { res.writeHead(403).end(); return; }
    let st; try { st = statSync(file); } catch { res.writeHead(404).end(); return; }
    if (st.isDirectory()) { res.writeHead(404).end(); return; }
    const h = { "content-type": types[extname(file)] ?? "application/octet-stream", "content-length": st.size, "cross-origin-resource-policy": "same-origin" };
    if (url.searchParams.has("isolated") || req.headers.referer?.includes("isolated")) { h["cross-origin-opener-policy"] = "same-origin"; h["cross-origin-embedder-policy"] = "require-corp"; }
    res.writeHead(200, h); createReadStream(file).pipe(res);
  });
  return new Promise((r) => server.listen(port, "127.0.0.1", () => r(server)));
}
