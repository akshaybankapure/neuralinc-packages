// Each case: [name, request, check(result) -> true | string]
const twoSumTests = [
  { input: "JSON.stringify([[2,7,11,15], 9])", expected: "[0,1]" },
  { input: "[[3,2,4], 6]", expected: "[1,2]" },
  { input: "[[3,3], 6]", expected: "[0,1]" },
];
const status = (s) => (r) => r.status === s || `expected ${s}, got ${r.status}: ${JSON.stringify(r).slice(0, 600)}`;
const tl = { timeoutMs: 1500 };
// Cases for jsEngine: "native" (browser engine): the QuickJS list minus the memory limit, plus deep recursion.
export const nativeJsCases = () => [
  ...cases.javascript.filter(([n]) => !/MLE|recursion depth/.test(n)),
  ["recursion depth 3000", { code: `function d(n){ return n === 0 ? 0 : 1 + d(n - 1) }`, testCases: [{ input: "[3000]", expected: "3000" }] }, (r) => r.status === "accepted" || JSON.stringify(r)],
];

export const cases = {
  javascript: [
    ["two sum (function)", { code: `function twoSum(nums, target) { const m = new Map(); for (let i = 0; i < nums.length; i++) { if (m.has(target - nums[i])) return [m.get(target - nums[i]), i]; m.set(nums[i], i); } }`, testCases: twoSumTests }, status("accepted")],
    ["arrow + console.log captured", { code: `const add = (a, b) => { console.log("dbg", a); return a + b; }`, testCases: [{ input: "[1,2]", expected: "3" }] }, (r) => (r.status === "accepted" && r.testResults[0].stdout === "dbg 1\n") || JSON.stringify(r)],
    ["wrong answer", { code: `function f(a){ return a + 1 }`, testCases: [{ input: "[1]", expected: "3" }] }, status("wrong_answer")],
    ["runtime error", { code: `function f(a){ return a.b.c }`, testCases: [{ input: "[1]", expected: "3" }] }, status("runtime_error")],
    ["infinite loop -> TLE", { code: `function f(){ while(true){} }`, testCases: [{ input: "[]", expected: "1" }, { input: "[]", expected: "1" }], ...tl }, (r) => (r.status === "time_limit_exceeded" && r.testResults[1].status === "skipped") || JSON.stringify(r)],
    ["memory bomb -> MLE", { code: `function f(){ const a=[]; while(true) a.push(new Array(1e5).fill(1)); }`, testCases: [{ input: "[]", expected: "1" }], memoryLimitMb: 64, timeoutMs: 15000 }, status("memory_limit_exceeded")],
    ["linked list via JSDoc", { code: `/** @param {ListNode} head @return {ListNode} */\nvar reverseList = function(head) { let p = null; while (head) { const n = head.next; head.next = p; p = head; head = n; } return p; };`, testCases: [{ input: "[[1,2,3]]", expected: "[3,2,1]" }] }, status("accepted")],
    ["class Solution method", { code: `class Solution { maxDepth(root){ return root ? 1 + Math.max(this.maxDepth(root.left), this.maxDepth(root.right)) : 0; } }`, testCases: [{ input: "[[3,9,20,null,null,15,7]]", expected: "3" }], argTypes: ["TreeNode"] }, status("accepted")],
    ["stdio readline", { code: `const rl=require('readline').createInterface({input:process.stdin}); const L=[]; rl.on('line',l=>L.push(l)); rl.on('close',()=>{ const [a,b]=L[0].split(' ').map(Number); console.log(a+b); });`, mode: "stdio", testCases: [{ input: "2 3\n", expected: "5" }] }, status("accepted")],
    ["no sandbox escape", { code: `function f(){ return [typeof fetch, typeof XMLHttpRequest, typeof importScripts, typeof document]; }`, testCases: [{ input: "[]", expected: '["undefined","undefined","undefined","undefined"]' }] }, status("accepted")],
    ["recursion depth 800", { code: `function d(n){ return n === 0 ? 0 : 1 + d(n - 1) }`, testCases: [{ input: "[800]", expected: "800" }] }, status("accepted")],
    ["runaway recursion -> clean error, engine recovers", { code: `function d(n){ return 1 + d(n + 1) }`, testCases: [{ input: "[0]", expected: "1" }] }, (r) => (r.status === "runtime_error" && /stack overflow|call stack/i.test(r.testResults[0].actual)) || JSON.stringify(r)],
    ["works after stack overflow", { code: `function f(a){ return a * 2 }`, testCases: [{ input: "[21]", expected: "42" }] }, status("accepted")],
    ["plain run", { code: `console.log("hi")` }, (r) => (r.status === "finished" && r.output === "hi\n") || JSON.stringify(r)],
  ],
  python: [
    ["two sum (function)", { code: `def two_sum(nums, target):\n    seen = {}\n    for i, x in enumerate(nums):\n        if target - x in seen:\n            return [seen[target - x], i]\n        seen[x] = i`, testCases: twoSumTests }, status("accepted")],
    ["Solution + typing + print", { code: `class Solution:\n    def twoSum(self, nums: List[int], target: int) -> List[int]:\n        print("debug")\n        d = defaultdict(int)\n        for i, x in enumerate(nums):\n            if target - x in d: return [d[target - x], i]\n            d[x] = i`, testCases: twoSumTests }, (r) => (r.status === "accepted" && r.testResults[0].stdout === "debug\n") || JSON.stringify(r)],
    ["linked list via annotations", { code: `class Solution:\n    def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:\n        p = None\n        while head:\n            head.next, p, head = p, head, head.next\n        return p`, testCases: [{ input: "[[1,2,3]]", expected: "[3,2,1]" }] }, status("accepted")],
    ["in-place (returns None)", { code: `def sort_it(a):\n    a.sort()`, testCases: [{ input: "[[3,1,2]]", expected: "[1,2,3]" }] }, status("accepted")],
    ["runtime error has traceback", { code: `def f(a):\n    return a[10]`, testCases: [{ input: "[[1]]", expected: "1" }] }, (r) => (r.status === "runtime_error" && /IndexError/.test(r.testResults[0].actual) && /solution.py/.test(r.testResults[0].actual)) || JSON.stringify(r)],
    ["syntax error", { code: `def f(a)\n    return a`, testCases: [{ input: "[1]", expected: "1" }] }, (r) => (r.status === "compile_error" && /SyntaxError/.test(r.testResults[0].actual)) || JSON.stringify(r)],
    ["infinite loop -> TLE, then recovers", { code: `def f():\n    while True: pass`, testCases: [{ input: "[]", expected: "1" }], ...tl }, status("time_limit_exceeded")],
    ["after TLE runner still works", { code: `def f(x):\n    return x * 2`, testCases: [{ input: "[21]", expected: "42" }] }, status("accepted")],
    ["deep recursion ok", { code: `import sys\ndef f(n):\n    return 0 if n == 0 else 1 + f(n - 1)`, testCases: [{ input: "[2000]", expected: "2000" }] }, status("accepted")],
    ["stdio", { code: `a, b = map(int, input().split())\nprint(a + b)`, mode: "stdio", testCases: [{ input: "2 3\n", expected: "5\n" }] }, status("accepted")],
    ["heapq/bisect/Counter available", { code: `def f(a):\n    h = list(a); heapq.heapify(h)\n    return [heapq.heappop(h), bisect.bisect_left(sorted(a), 3), Counter(a).most_common(1)[0][0]]`, testCases: [{ input: "[[5,3,3,1]]", expected: "[1,1,3]" }] }, status("accepted")],
    ["float tolerance", { code: `def f():\n    return 0.1 + 0.2`, testCases: [{ input: "[]", expected: "0.3" }] }, status("accepted")],
  ],
  cpp: [
    ["two sum (Solution)", { code: `class Solution {\npublic:\n    vector<int> twoSum(vector<int>& nums, int target) {\n        unordered_map<int,int> m;\n        for (int i = 0; i < (int)nums.size(); i++) { if (m.count(target - nums[i])) return {m[target - nums[i]], i}; m[nums[i]] = i; }\n        return {};\n    }\n};`, testCases: twoSumTests }, status("accepted")],
    ["compile error", { code: `int f(int a) { return a +; }`, testCases: [{ input: "[1]", expected: "1" }] }, (r) => (r.status === "compile_error" && /solution\.cpp:1/.test(r.compile_output)) || JSON.stringify(r)],
    ["runtime: out of range vector -> no crash of page", { code: `int f(vector<int> a) { int* p = nullptr; return *p + a.at(0); }`, testCases: [{ input: "[[1]]", expected: "1" }] }, (r) => r.status !== "accepted" || JSON.stringify(r)],
    ["infinite loop -> TLE", { code: `int f() { volatile long long x = 0; while (true) x++; }`, testCases: [{ input: "[]", expected: "1" }], ...tl }, status("time_limit_exceeded")],
    ["memory -> MLE", { code: `long long f() { vector<vector<int>> v; while (true) v.emplace_back(1000000, 1); return v.size(); }`, testCases: [{ input: "[]", expected: "1" }], memoryLimitMb: 64 }, status("memory_limit_exceeded")],
    ["stdio + bits/stdc++.h", { code: `#include <bits/stdc++.h>\nusing namespace std;\nint main(){ long long a,b; cin>>a>>b; cout<<a+b<<"\\n"; }`, mode: "stdio", testCases: [{ input: "2 3\n", expected: "5" }] }, status("accepted")],
    ["user-defined ListNode + #define int long long", { code: `#define int long long\nstruct ListNode { int val; ListNode* next; ListNode(int x) : val(x), next(nullptr) {} };\nclass Solution { public: ListNode* reverseList(ListNode* h) { ListNode* p = nullptr; while (h) { auto n = h->next; h->next = p; p = h; h = n; } return p; } };`, testCases: [{ input: "[[1,2,3]]", expected: "[3,2,1]" }] }, status("accepted")],
    ["maps, strings, doubles, bool", { code: `class Solution { public: map<string,double> f(vector<string> w, bool b) { map<string,double> m; for (auto& s : w) m[s] += b ? 0.5 : 1; return m; } };`, testCases: [{ input: '[["a","b","a"], true]', expected: '{"a":1,"b":0.5}' }] }, status("accepted")],
    ["deep recursion 1e5", { code: `int depth(int n) { return n == 0 ? 0 : 1 + depth(n - 1); }`, testCases: [{ input: "[100000]", expected: "100000" }] }, status("accepted")],
    ["exceptions: throw/catch custom, std and rethrow", { code: `struct Bad : runtime_error { using runtime_error::runtime_error; };\nclass Solution { public: string f(int x) {\n  string s;\n  try { if (x < 0) throw Bad("neg"); s += "ok"; } catch (const exception& e) { s += e.what(); }\n  try { vector<int> v(2); (void)v.at(5); } catch (out_of_range&) { s += ",oor"; }\n  try { (void)stoi("x"); } catch (invalid_argument&) { s += ",stoi"; }\n  try { try { throw 7; } catch (...) { throw; } } catch (int n) { s += "," + to_string(n); }\n  return s; } };`, testCases: [{ input: "[-1]", expected: '"neg,oor,stoi,7"' }, { input: "[1]", expected: '"ok,oor,stoi,7"' }] }, status("accepted")],
    ["exceptions: uncaught -> runtime error", { code: `int f(int x) { if (x > 0) throw logic_error("boom"); return x; }`, testCases: [{ input: "[1]", expected: "1" }] }, (r) => (r.status === "runtime_error" && /Uncaught exception: boom/.test(r.testResults[0].actual)) || JSON.stringify(r)],
    ["exceptions: uncaught in stdio -> runtime error", { code: `#include <bits/stdc++.h>\nusing namespace std;\nint main(){ throw runtime_error("x"); }`, mode: "stdio", testCases: [{ input: "", expected: "" }] }, status("runtime_error")],
    ["exceptions: stdio mode", { code: `#include <bits/stdc++.h>\nusing namespace std;\nint main(){ string t; cin >> t; try { cout << stoi(t) * 2; } catch (...) { cout << "bad"; } }`, mode: "stdio", testCases: [{ input: "21\n", expected: "42" }, { input: "zz\n", expected: "bad" }] }, status("accepted")],
  ],
  java: [
    ["constructor and main before the method", { code: `class Solution {\n    private int base;\n    public Solution() { base = 1; }\n    public static void main(String[] args) { System.out.println(new Solution().addBase(1)); }\n    public int addBase(int n) { return n + base; }\n}`, testCases: [{ input: "[41]", expected: "42" }] }, status("accepted")],
    ["two sum (Solution)", { code: `import java.util.*;\nclass Solution {\n    public int[] twoSum(int[] nums, int target) {\n        Map<Integer,Integer> m = new HashMap<>();\n        for (int i = 0; i < nums.length; i++) { Integer j = m.get(target - nums[i]); if (j != null) return new int[]{j, i}; m.put(nums[i], i); }\n        return new int[0];\n    }\n}`, testCases: twoSumTests }, status("accepted")],
    ["stdio", { code: `import java.util.*;\npublic class Main { public static void main(String[] a) { Scanner s = new Scanner(System.in); long x = s.nextLong(), y = s.nextLong(); System.out.println(x + y); } }`, mode: "stdio", testCases: [{ input: "2 3\n", expected: "5" }] }, status("accepted")],
    ["compile error", { code: `class Solution { public int f(int a) { return a + ; } }`, testCases: [{ input: "[1]", expected: "1" }] }, status("compile_error")],
  ],
};
