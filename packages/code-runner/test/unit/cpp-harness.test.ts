import { describe, expect, it } from "vitest";
import { buildCppSource, JUDGE_HEADER } from "../../src/harness/cpp";

describe("buildCppSource", () => {
  const base = { userDefinesListNode: false, userDefinesTreeNode: false };
  it("uses the precompilable judge header for LeetCode-style code", () => {
    const r = buildCppSource({ ...base, code: "class Solution { public: int f(int a) { return a; } };", mode: "function", entry: "f", isMethod: true });
    expect(r.usesJudgeHeader).toBe(true);
    expect(r.source).toContain('#include "cm/judge.h"');
    expect(r.source).toContain("decltype(&Solution::f)");
  });
  it("inlines the JSON layer after user-defined ListNode", () => {
    const r = buildCppSource({ ...base, userDefinesListNode: true, code: "struct ListNode { int val; ListNode* next; };\nListNode* f(ListNode* h) { return h; }", mode: "function", entry: "f", isMethod: false });
    expect(r.usesJudgeHeader).toBe(false);
    expect(r.source.indexOf("namespace cmj")).toBeGreaterThan(r.source.indexOf("struct ListNode { int val; ListNode* next; }"));
  });
  it("leaves stdio programs alone unless they already use namespace std", () => {
    expect(buildCppSource({ ...base, code: "int main(){}", mode: "stdio" })).toEqual({ source: "int main(){}", usesJudgeHeader: false });
    expect(buildCppSource({ ...base, code: "using namespace std;\nint main(){}", mode: "stdio" }).usesJudgeHeader).toBe(true);
  });
  it("guards against `#define int long long`", () => {
    expect(JUDGE_HEADER).toContain('#pragma push_macro("int")');
    expect(buildCppSource({ ...base, code: "#define int long long\nint f(int a){return a;}", mode: "function", entry: "f", isMethod: false }).source).toMatch(/#undef int\nint main\(\)/);
  });
});
