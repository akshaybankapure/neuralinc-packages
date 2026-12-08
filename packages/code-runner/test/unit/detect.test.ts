import { describe, expect, it } from "vitest";
import { definesType, detectEntry } from "../../src/detect";

describe("detectEntry", () => {
  it("python: top-level def and Solution methods", () => {
    expect(detectEntry("def two_sum(nums, target):\n    pass", "python")).toEqual({ name: "two_sum", isMethod: false });
    expect(detectEntry("class Solution:\n    def _h(self): pass\n    def twoSum(self, a):\n        pass", "python")).toEqual({ name: "twoSum", isMethod: true });
    expect(detectEntry("# def nope():\ndef yes(): pass", "python")?.name).toBe("yes");
  });
  it("javascript: function, arrow, var function and class methods", () => {
    expect(detectEntry("function twoSum(nums, target) {}", "javascript")?.name).toBe("twoSum");
    expect(detectEntry("const add = (a, b) => a + b;", "javascript")?.name).toBe("add");
    expect(detectEntry("var reverseList = function(head) {};", "javascript")?.name).toBe("reverseList");
    expect(detectEntry("class Solution { constructor(){}\n maxDepth(root) { return 0 } }", "javascript")).toEqual({ name: "maxDepth", isMethod: true });
  });
  it("cpp: Solution public method or first top-level function", () => {
    const sol = "class Solution {\nprivate:\n int helper(int x) { return x; }\npublic:\n vector<int> twoSum(vector<int>& nums, int target) { return {}; }\n};";
    expect(detectEntry(sol, "cpp")).toEqual({ name: "twoSum", isMethod: true });
    expect(detectEntry("#include <vector>\nstruct X { int f() { return 1; } };\nint solve(int n) { if (n) { return 1; } return 0; }", "cpp")).toEqual({ name: "solve", isMethod: false });
  });
  it("java: method of class Solution", () => {
    expect(detectEntry("class Solution {\n  public int[] twoSum(int[] nums, int target) { return null; }\n}", "java")).toEqual({ name: "twoSum", isMethod: true });
  });
  it("explicit entry wins", () => {
    expect(detectEntry("def a(): pass\ndef b(): pass", "python", "b")).toEqual({ name: "b", isMethod: false });
  });
});

describe("definesType", () => {
  it("ignores commented-out LeetCode definitions", () => {
    expect(definesType("/** struct ListNode { int val; }; */\nint f();", "cpp", "ListNode")).toBe(false);
    expect(definesType("struct ListNode { int val; };", "cpp", "ListNode")).toBe(true);
    expect(definesType("# class TreeNode:\nclass Solution: pass", "python", "TreeNode")).toBe(false);
  });
});

describe("usesCppExceptions", () => {
  it("finds try/catch/throw in code only", async () => {
    const { usesCppExceptions } = await import("../../src/detect.js");
    expect(usesCppExceptions("int f(){ try { g(); } catch (...) {} }")).toBe(true);
    expect(usesCppExceptions("void f(){ throw 1; }")).toBe(true);
    expect(usesCppExceptions('// try this\nint f(){ string s = "throw"; return 0; }')).toBe(false);
    expect(usesCppExceptions("int retry(int tries){ return tries; }")).toBe(false);
  });
});
