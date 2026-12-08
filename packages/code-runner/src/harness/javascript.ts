/** Code evaluated inside the QuickJS sandbox before the user's solution. */
export const JS_PRELUDE = String.raw`
var __cm_out = "";
var __cm_err = "";
(function () {
  function fmt(a) {
    if (typeof a === "string") return a;
    try { var s = JSON.stringify(a); return s === undefined ? String(a) : s; } catch (e) { return String(a); }
  }
  function w(kind) { return function () { var s = Array.prototype.map.call(arguments, fmt).join(" ") + "\n";
    if (kind) __cm_err += s; else __cm_out += s; if (__cm_out.length > 1048576) __cm_out = __cm_out.slice(0, 1048576); }; }
  globalThis.console = { log: w(0), info: w(0), debug: w(0), warn: w(1), error: w(1), table: w(0) };
  globalThis.print = w(0);
})();
`;

export const JS_NODE_TYPES = String.raw`
function ListNode(val, next) { this.val = val === undefined ? 0 : val; this.next = next === undefined ? null : next; }
function TreeNode(val, left, right) { this.val = val === undefined ? 0 : val; this.left = left === undefined ? null : left; this.right = right === undefined ? null : right; }
`;

export const JS_RUNNER = String.raw`
(function (__entryName, __resolve, __isMethod, __argsJson, __argTypes) {
  var LN = typeof ListNode === "function" ? ListNode : null, TN = typeof TreeNode === "function" ? TreeNode : null;
  function toList(a) { var d = new LN(0), t = d; for (var i = 0; i < a.length; i++) { t.next = new LN(a[i]); t = t.next; } return d.next; }
  function toTree(a) { if (!a.length || a[0] === null) return null; var root = new TN(a[0]), q = [root], i = 1, h = 0;
    while (h < q.length && i < a.length) { var n = q[h++];
      if (i < a.length && a[i] !== null) { n.left = new TN(a[i]); q.push(n.left); } i++;
      if (i < a.length && a[i] !== null) { n.right = new TN(a[i]); q.push(n.right); } i++; }
    return root; }
  function ser(v, seen) {
    if (v === undefined) return null;
    if (v === null || typeof v !== "object") return typeof v === "number" && !isFinite(v) ? null : typeof v === "bigint" ? Number(v) : v;
    if (LN && v instanceof LN) { var out = [], g = 0; while (v && g++ < 100000) { out.push(v.val); v = v.next; } return out; }
    if (TN && v instanceof TN) { var res = [], q = [v], h = 0; while (h < q.length) { var n = q[h++];
        if (!n) { res.push(null); continue; } res.push(n.val); q.push(n.left); q.push(n.right); }
      while (res.length && res[res.length - 1] === null) res.pop(); return res; }
    if (v instanceof Set) return Array.from(v, function (x) { return ser(x); });
    if (v instanceof Map) { var o = {}; v.forEach(function (x, k) { o[k] = ser(x); }); return o; }
    if (Array.isArray(v) || ArrayBuffer.isView(v)) return Array.from(v, function (x) { return ser(x); });
    var r = {}; for (var k in v) r[k] = ser(v[k]); return r;
  }
  var fn;
  if (__isMethod) { var S = new Solution(); fn = typeof S[__entryName] === "function" ? S[__entryName].bind(S) : undefined; }
  else { fn = __resolve(); }
  if (typeof fn !== "function") throw new ReferenceError("Function '" + __entryName + "' was not found in your code");
  var args = JSON.parse(__argsJson).map(function (a, i) {
    var t = __argTypes && __argTypes[i];
    if (t === "ListNode" && LN && Array.isArray(a)) return toList(a);
    if (t === "TreeNode" && TN && Array.isArray(a)) return toTree(a);
    return a; });
  var ret = fn.apply(null, args);
  if (ret === undefined && args.length) ret = args[0];
  return JSON.stringify(ser(ret));
})`;

/**
 * Arguments for JS_RUNNER: the entry is resolved by a generated closure rather than `eval`, because a
 * direct eval de-optimises every function around it (and cuts the usable recursion depth).
 */
export function jsRunnerCall(entry: string, isMethod: boolean, argsJson: string, argTypes: unknown): string {
  if (!/^[A-Za-z_$][\w$]*$/.test(entry)) throw new Error(`Invalid entry name: ${entry}`);
  const resolve = isMethod ? "null" : `function () { return typeof ${entry} === "undefined" ? undefined : ${entry}; }`;
  return `${JS_RUNNER}(${JSON.stringify(entry)}, ${resolve}, ${isMethod}, ${JSON.stringify(argsJson)}, ${JSON.stringify(argTypes ?? null)})`;
}

/** Reads `@param {ListNode} head` style JSDoc hints, for list/tree arguments. */
export function jsArgTypes(code: string, entry: string): (string | null)[] | undefined {
  const re = new RegExp(String.raw`/\*\*([\s\S]*?)\*/\s*(?:var|let|const|function)?\s*${entry}\b`);
  const m = re.exec(code);
  if (!m) return undefined;
  const types = [...m[1].matchAll(/@param\s*\{([^}]*)\}/g)].map((x) =>
    /ListNode/.test(x[1]) ? "ListNode" : /TreeNode/.test(x[1]) ? "TreeNode" : null,
  );
  return types.some(Boolean) ? types : undefined;
}

/**
 * Minimal Node-style stdin for stdio problems: `require("fs").readFileSync(0)`,
 * `require("readline").createInterface(...)` with `line`/`close` events, `process.stdout.write`.
 * `__cm_stdin` must be defined before this runs.
 */
export const JS_STDIO_PRELUDE = String.raw`
var __cm_rl = [];
var process = { stdout: { write: function (s) { __cm_out += String(s); return true; } },
  stderr: { write: function (s) { __cm_err += String(s); return true; } }, argv: [], env: {}, exit: function () { throw { __cm_exit: true }; },
  stdin: { on: function () {}, setEncoding: function () {}, resume: function () {} } };
function require(name) {
  if (name === "fs") return { readFileSync: function () { return __cm_stdin; } };
  if (name === "readline") return { createInterface: function () {
    var h = { line: [], close: [] }, rl = { on: function (ev, f) { (h[ev] = h[ev] || []).push(f); return rl; }, close: function () {} };
    rl[Symbol.asyncIterator] = undefined; __cm_rl.push(h); return rl; } };
  throw new Error("Module '" + name + "' is not available in the browser runner");
}
function __cm_flush_readline() {
  var lines = __cm_stdin.replace(/\r\n?/g, "\n").split("\n"); if (lines.length && lines[lines.length - 1] === "") lines.pop();
  for (var r = 0; r < __cm_rl.length; r++) { var h = __cm_rl[r];
    for (var i = 0; i < lines.length; i++) for (var j = 0; j < h.line.length; j++) h.line[j](lines[i]);
    for (var k = 0; k < h.close.length; k++) h.close[k](); }
}
`;
