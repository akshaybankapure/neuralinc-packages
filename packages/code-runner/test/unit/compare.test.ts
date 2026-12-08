import { describe, expect, it } from "vitest";
import { compareOutputs, deepEqual, normaliseArgs, normaliseText } from "../../src/compare";

describe("normaliseArgs", () => {
  it("accepts a JSON array of arguments", () => {
    expect(normaliseArgs("[[2,7,11,15], 9]")).toBe("[[2,7,11,15],9]");
  });
  it("unwraps codemamaa's legacy JSON.stringify(...) form", () => {
    expect(normaliseArgs("JSON.stringify([[2,7,11,15], 9])")).toBe("[[2,7,11,15],9]");
  });
  it("wraps a single non-array value", () => {
    expect(normaliseArgs('"abc"')).toBe('["abc"]');
  });
  it("rejects invalid JSON with a clear message", () => {
    expect(() => normaliseArgs("[1,")).toThrow(/not valid JSON/);
  });
});

describe("compareOutputs", () => {
  const t = { input: "[]" };
  it("compares JSON structurally", () => {
    expect(compareOutputs("[0, 1]", "[0,1]", t)).toBe(true);
    expect(compareOutputs('{"b":1,"a":2}', '{"a":2,"b":1}', t)).toBe(true);
    expect(compareOutputs("[1,0]", "[0,1]", t)).toBe(false);
  });
  it("tolerates float error", () => {
    expect(compareOutputs("0.30000000000000004", "0.3", t)).toBe(true);
    expect(compareOutputs("0.31", "0.3", t)).toBe(false);
  });
  it("supports unordered comparison", () => {
    expect(compareOutputs("[[1,2],[0]]", "[[0],[1,2]]", t, "json-unordered")).toBe(true);
  });
  it("falls back to trimmed text when either side is not JSON", () => {
    expect(compareOutputs("hello  \nworld\n\n", "hello\nworld", t)).toBe(true);
  });
  it("accepts a custom comparator", () => {
    expect(compareOutputs("x", "y", t, () => true)).toBe(true);
  });
});

describe("helpers", () => {
  it("normaliseText strips trailing whitespace and CRLF", () => {
    expect(normaliseText("a \r\nb\t\r\n")).toBe("a\nb");
  });
  it("deepEqual handles NaN and nesting", () => {
    expect(deepEqual([NaN, { a: [1] }], [NaN, { a: [1] }], 0)).toBe(true);
  });
});
