import type { CompareFn, CompareMode, TestCase } from "./types.js";

const LEGACY_WRAPPER = /^\s*JSON\.stringify\(\s*([\s\S]*)\s*\)\s*$/;

/**
 * Normalises a function-mode input to a JSON array string.
 * Accepts `[[2,7], 9]`, and codemamaa's legacy `JSON.stringify([[2,7], 9])` form.
 */
export function normaliseArgs(input: string): string {
  const m = LEGACY_WRAPPER.exec(input);
  const body = (m ? m[1] : input).trim();
  let parsed: unknown;
  try {
    parsed = JSON.parse(body);
  } catch {
    throw new Error(`Test input is not valid JSON: ${input.slice(0, 200)}`);
  }
  if (!Array.isArray(parsed)) parsed = [parsed];
  return JSON.stringify(parsed);
}

export function normaliseText(s: string): string {
  return s
    .replace(/\r\n?/g, "\n")
    .split("\n")
    .map((l) => l.replace(/\s+$/, ""))
    .join("\n")
    .replace(/\n+$/, "");
}

function tryParse(s: string): { ok: true; v: unknown } | { ok: false } {
  try {
    return { ok: true, v: JSON.parse(s) };
  } catch {
    return { ok: false };
  }
}

export function deepEqual(a: unknown, b: unknown, tol: number): boolean {
  if (typeof a === "number" && typeof b === "number") {
    if (Number.isNaN(a) && Number.isNaN(b)) return true;
    return a === b || Math.abs(a - b) <= tol * Math.max(1, Math.abs(b));
  }
  if (Array.isArray(a) && Array.isArray(b)) {
    return a.length === b.length && a.every((x, i) => deepEqual(x, b[i], tol));
  }
  if (a && b && typeof a === "object" && typeof b === "object") {
    const ka = Object.keys(a as object).sort();
    const kb = Object.keys(b as object).sort();
    return (
      deepEqual(ka, kb, tol) &&
      ka.every((k) => deepEqual((a as Record<string, unknown>)[k], (b as Record<string, unknown>)[k], tol))
    );
  }
  return a === b;
}

function canonical(v: unknown): string {
  return JSON.stringify(v, (_k, x) =>
    x && typeof x === "object" && !Array.isArray(x)
      ? Object.fromEntries(Object.entries(x).sort(([p], [q]) => (p < q ? -1 : 1)))
      : x,
  );
}

function unorderedEqual(a: unknown, b: unknown, tol: number): boolean {
  if (!Array.isArray(a) || !Array.isArray(b) || a.length !== b.length) return deepEqual(a, b, tol);
  const sa = a.map(canonical).sort();
  const sb = b.map(canonical).sort();
  return sa.every((x, i) => x === sb[i]) || deepEqual(a, b, tol);
}

export function compareOutputs(
  actual: string,
  expected: string,
  test: TestCase,
  mode: CompareMode | CompareFn = "json",
  tol = 1e-6,
): boolean {
  if (typeof mode === "function") return mode(actual, expected, test);
  if (mode === "exact") return actual === expected;
  if (mode === "trimmed") return normaliseText(actual) === normaliseText(expected);
  const a = tryParse(actual.trim());
  const e = tryParse(expected.trim());
  if (a.ok && e.ok) return mode === "json-unordered" ? unorderedEqual(a.v, e.v, tol) : deepEqual(a.v, e.v, tol);
  return normaliseText(actual) === normaliseText(expected);
}
