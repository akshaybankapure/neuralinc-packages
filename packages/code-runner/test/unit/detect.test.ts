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
  it("java: skips constructors, main, nested types and private helpers", () => {
    const entry = (body: string) => detectEntry(`import java.util.*;\nclass Solution {\n${body}\n}`, "java")?.name;
    const solve = "public int solve(int n) { return n; }";
    expect(entry(`private int[] memo;\npublic Solution() { memo = new int[5]; }\n${solve}`)).toBe("solve");
    expect(entry(`Solution() {}\n${solve}`)).toBe("solve");
    expect(entry(`public static void main(String[] args) { System.out.println(1); }\n${solve}`)).toBe("solve");
    expect(entry(`static class Node { int v; Node(int v) { this.v = v; } int get() { return v; } }\n${solve}`)).toBe("solve");
    expect(entry(`record Pair(int a, int b) {}\n${solve}`)).toBe("solve");
    expect(entry(`Object o = new Object() { public int f() { return 1; } };\n${solve}`)).toBe("solve");
    expect(entry(`private int helper(int n) { if (n > 0) { return 1; } else { return 0; } }\n${solve}`)).toBe("solve");
    expect(entry("public static void main(String[] args) {}")).toBeUndefined();
  });
  it("java: reads modifiers, annotations, generics and literals", () => {
    const entry = (body: string) => detectEntry(`class Solution {\n${body}\n}`, "java")?.name;
    expect(entry("int solve(int n) { return n; }")).toBe("solve");
    expect(entry('@SuppressWarnings({"unchecked", "rawtypes"})\n@Deprecated public static final int solve(final int... n) throws Exception { return 1; }')).toBe("solve");
    expect(entry("public <T extends Comparable<T> & Runnable> Map<String, List<? extends T>> solve(T[] a) { return null; }")).toBe("solve");
    expect(entry(`char q = '"', b = '}'; String s = "}'"; // }\npublic int solve(String s) { return s.indexOf('{'); }`)).toBe("solve");
  });
  it("java: no Solution class, or a syntax error before the method", () => {
    const other = "class Pair { int a; int sum() { return a; } }\npublic class Main { Main() {} public static int solve(int n) { return n; } }";
    expect(detectEntry(other, "java")).toEqual({ name: "solve", isMethod: false });
    expect(detectEntry("class Solution { Solution() { \n public int solve(int n) { return n; } }", "java")?.name).toBe("solve");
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
