/**
 * C++ function-mode harness. The user's code is compiled together with a tiny JSON layer and a
 * generated `main` that reads one JSON array of arguments from stdin, calls the entry point with
 * argument types deduced from its signature, and prints the JSON result between markers.
 */

export const STDCPP_HEADERS = [
  "algorithm", "array", "bitset", "cassert", "cctype", "cfloat", "climits", "cmath", "cstdint",
  "cstdio", "cstdlib", "cstring", "deque", "functional", "iomanip", "iostream", "iterator",
  "limits", "list", "map", "memory", "numeric", "optional", "queue", "set", "sstream", "stack",
  "string", "string_view", "tuple", "unordered_map", "unordered_set", "utility", "vector",
];

export const BITS_STDCPP = STDCPP_HEADERS.map((h) => `#include <${h}>`).join("\n") + "\n";

import { RESULT_MARK } from "./shared.js";
export { RESULT_MARK };

const NODE_TYPES = `
struct ListNode { int val; ListNode *next; ListNode() : val(0), next(nullptr) {} ListNode(int x) : val(x), next(nullptr) {} ListNode(int x, ListNode *n) : val(x), next(n) {} };
struct TreeNode { int val; TreeNode *left; TreeNode *right; TreeNode() : val(0), left(nullptr), right(nullptr) {} TreeNode(int x) : val(x), left(nullptr), right(nullptr) {} TreeNode(int x, TreeNode *l, TreeNode *r) : val(x), left(l), right(r) {} };
`;

const JSON_LAYER = String.raw`
namespace cmj {
struct V { enum K { Null, Bool, Num, Str, Arr, Obj } k = Null; bool b = false; double d = 0; long long i = 0; bool isInt = false;
  std::string s; std::vector<V> a; std::vector<std::pair<std::string, V>> o; };
struct P { const std::string& t; size_t p = 0;
  [[noreturn]] void fail(const char* m) { std::fprintf(stderr, "harness: bad JSON input (%s at %zu)\n", m, p); std::exit(70); }
  void ws() { while (p < t.size() && std::isspace((unsigned char)t[p])) p++; }
  V val() { ws(); if (p >= t.size()) fail("eof"); char c = t[p]; V v;
    if (c == '[') { v.k = V::Arr; p++; ws(); if (t[p] == ']') { p++; return v; }
      for (;;) { v.a.push_back(val()); ws(); if (t[p] == ',') { p++; continue; } if (t[p] == ']') { p++; return v; } fail("array"); } }
    if (c == '{') { v.k = V::Obj; p++; ws(); if (t[p] == '}') { p++; return v; }
      for (;;) { ws(); V key = val(); ws(); if (t[p] != ':') fail("colon"); p++; v.o.emplace_back(key.s, val()); ws();
        if (t[p] == ',') { p++; continue; } if (t[p] == '}') { p++; return v; } fail("object"); } }
    if (c == '"') { v.k = V::Str; p++; while (p < t.size() && t[p] != '"') { char ch = t[p++];
        if (ch == '\\') { char e = t[p++]; switch (e) { case 'n': ch = '\n'; break; case 't': ch = '\t'; break; case 'r': ch = '\r'; break;
          case 'b': ch = '\b'; break; case 'f': ch = '\f'; break; case 'u': { unsigned cp = std::stoul(t.substr(p, 4), nullptr, 16); p += 4;
            if (cp < 0x80) ch = (char)cp; else if (cp < 0x800) { v.s += (char)(0xC0 | (cp >> 6)); ch = (char)(0x80 | (cp & 0x3F)); }
            else { v.s += (char)(0xE0 | (cp >> 12)); v.s += (char)(0x80 | ((cp >> 6) & 0x3F)); ch = (char)(0x80 | (cp & 0x3F)); } break; }
          default: ch = e; } }
        v.s += ch; } p++; return v; }
    if (t.compare(p, 4, "true") == 0) { p += 4; v.k = V::Bool; v.b = true; return v; }
    if (t.compare(p, 5, "false") == 0) { p += 5; v.k = V::Bool; return v; }
    if (t.compare(p, 4, "null") == 0) { p += 4; return v; }
    size_t st = p; while (p < t.size() && std::strchr("+-0123456789.eE", t[p])) p++;
    if (st == p) fail("value"); std::string num = t.substr(st, p - st); v.k = V::Num; v.d = std::strtod(num.c_str(), nullptr);
    v.isInt = num.find_first_of(".eE") == std::string::npos; if (v.isInt) v.i = std::strtoll(num.c_str(), nullptr, 10); return v; } };

template <class T, class = void> struct Conv;
template <class T> T from(const V& v) { return Conv<T>::from(v); }
template <class T> void to(std::string& out, const T& x) { Conv<T>::to(out, x); }

template <class T> struct Conv<T, std::enable_if_t<std::is_integral_v<T> && !std::is_same_v<T, bool> && !std::is_same_v<T, char>>> {
  static T from(const V& v) { return v.k == V::Bool ? (T)v.b : v.isInt ? (T)v.i : (T)v.d; }
  static void to(std::string& o, T x) { o += std::to_string(x); } };
template <> struct Conv<bool> { static bool from(const V& v) { return v.k == V::Bool ? v.b : v.d != 0; }
  static void to(std::string& o, bool x) { o += x ? "true" : "false"; } };
template <class T> struct Conv<T, std::enable_if_t<std::is_floating_point_v<T>>> {
  static T from(const V& v) { return (T)v.d; }
  static void to(std::string& o, T x) { if (std::isnan(x) || std::isinf(x)) { o += "null"; return; }
    char buf[64]; std::snprintf(buf, sizeof buf, "%.10g", (double)x); o += buf; } };
inline void str(std::string& o, const std::string& s) { o += '"'; for (unsigned char c : s) { switch (c) {
  case '"': o += "\\\""; break; case '\\': o += "\\\\"; break; case '\n': o += "\\n"; break; case '\t': o += "\\t"; break; case '\r': o += "\\r"; break;
  default: if (c < 0x20) { char b[8]; std::snprintf(b, sizeof b, "\\u%04x", c); o += b; } else o += (char)c; } } o += '"'; }
template <> struct Conv<char> { static char from(const V& v) { return v.k == V::Str ? (v.s.empty() ? '\0' : v.s[0]) : (char)v.i; }
  static void to(std::string& o, char c) { str(o, std::string(1, c)); } };
template <> struct Conv<std::string> { static std::string from(const V& v) { return v.s; }
  static void to(std::string& o, const std::string& s) { str(o, s); } };
template <class T, class A> struct Conv<std::vector<T, A>> {
  static std::vector<T, A> from(const V& v) { std::vector<T, A> r; r.reserve(v.a.size()); for (auto& e : v.a) r.push_back(cmj::from<T>(e)); return r; }
  static void to(std::string& o, const std::vector<T, A>& x) { o += '['; bool f = true; for (const auto& e : x) { if (!f) o += ','; f = false; cmj::to<T>(o, e); } o += ']'; } };
template <class A, class B> struct Conv<std::pair<A, B>> {
  static std::pair<A, B> from(const V& v) { return { cmj::from<A>(v.a.at(0)), cmj::from<B>(v.a.at(1)) }; }
  static void to(std::string& o, const std::pair<A, B>& x) { o += '['; cmj::to<A>(o, x.first); o += ','; cmj::to<B>(o, x.second); o += ']'; } };
template <class T> struct Conv<std::optional<T>> {
  static std::optional<T> from(const V& v) { if (v.k == V::Null) return std::nullopt; return cmj::from<T>(v); }
  static void to(std::string& o, const std::optional<T>& x) { if (x) cmj::to<T>(o, *x); else o += "null"; } };
template <class C> struct SeqConv { // set, unordered_set, list, deque ...
  static C from(const V& v) { C r; for (auto& e : v.a) r.insert(r.end(), cmj::from<typename C::value_type>(e)); return r; }
  static void to(std::string& o, const C& x) { o += '['; bool f = true; for (const auto& e : x) { if (!f) o += ','; f = false; cmj::to<typename C::value_type>(o, e); } o += ']'; } };
template <class T, class... R> struct Conv<std::set<T, R...>> : SeqConv<std::set<T, R...>> {};
template <class T, class... R> struct Conv<std::unordered_set<T, R...>> : SeqConv<std::unordered_set<T, R...>> {};
template <class T, class... R> struct Conv<std::list<T, R...>> : SeqConv<std::list<T, R...>> {};
template <class T, class... R> struct Conv<std::deque<T, R...>> : SeqConv<std::deque<T, R...>> {};
template <class M> struct MapConv {
  static M from(const V& v) { M r; for (auto& [k, e] : v.o) r.emplace(cmj::from<typename M::key_type>(V{V::Str, false, 0, 0, false, k}), cmj::from<typename M::mapped_type>(e)); return r; }
  static void to(std::string& o, const M& x) { o += '{'; bool f = true; for (const auto& [k, e] : x) { if (!f) o += ','; f = false;
    std::string ks; cmj::to<typename M::key_type>(ks, k); if (ks.empty() || ks[0] != '"') ks = "\"" + ks + "\""; o += ks; o += ':'; cmj::to<typename M::mapped_type>(o, e); } o += '}'; } };
template <class K, class T, class... R> struct Conv<std::map<K, T, R...>> : MapConv<std::map<K, T, R...>> {};
template <class K, class T, class... R> struct Conv<std::unordered_map<K, T, R...>> : MapConv<std::unordered_map<K, T, R...>> {};
template <> struct Conv<ListNode*> {
  static ListNode* from(const V& v) { ListNode *h = nullptr, *t = nullptr; for (auto& e : v.a) { auto* n = new ListNode((int)e.i); if (t) t->next = n; else h = n; t = n; } return h; }
  static void to(std::string& o, ListNode* h) { o += '['; bool f = true; int guard = 0; for (; h && guard < 100000; h = h->next, ++guard) { if (!f) o += ','; f = false; o += std::to_string(h->val); } o += ']'; } };
template <> struct Conv<TreeNode*> {
  static TreeNode* from(const V& v) { if (v.a.empty() || v.a[0].k == V::Null) return nullptr; auto* root = new TreeNode((int)v.a[0].i);
    std::queue<TreeNode*> q; q.push(root); size_t i = 1;
    while (!q.empty() && i < v.a.size()) { TreeNode* n = q.front(); q.pop();
      if (i < v.a.size() && v.a[i].k != V::Null) { n->left = new TreeNode((int)v.a[i].i); q.push(n->left); } i++;
      if (i < v.a.size() && v.a[i].k != V::Null) { n->right = new TreeNode((int)v.a[i].i); q.push(n->right); } i++; }
    return root; }
  static void to(std::string& o, TreeNode* r) { std::vector<std::string> out; std::queue<TreeNode*> q; q.push(r);
    while (!q.empty()) { TreeNode* n = q.front(); q.pop(); if (!n) { out.push_back("null"); continue; } out.push_back(std::to_string(n->val)); q.push(n->left); q.push(n->right); }
    while (!out.empty() && out.back() == "null") out.pop_back();
    o += '['; for (size_t i = 0; i < out.size(); ++i) { if (i) o += ','; o += out[i]; } o += ']'; } };

template <class F> struct Fn;
template <class R, class... A> struct Fn<R (*)(A...)> { using Ret = R; using Args = std::tuple<std::remove_cv_t<std::remove_reference_t<A>>...>; };
template <class R, class C, class... A> struct Fn<R (C::*)(A...)> { using Ret = R; using Args = std::tuple<std::remove_cv_t<std::remove_reference_t<A>>...>; };
template <class R, class C, class... A> struct Fn<R (C::*)(A...) const> : Fn<R (C::*)(A...)> {};

template <class Tuple, size_t... I> Tuple build(const V& args, std::index_sequence<I...>) {
  if (args.a.size() != sizeof...(I)) { std::fprintf(stderr, "harness: expected %zu arguments, got %zu\n", sizeof...(I), args.a.size()); std::exit(70); }
  return Tuple{ from<std::tuple_element_t<I, Tuple>>(args.a[I])... }; }

template <class F, class Call> void run(Call call) {
  std::string in((std::istreambuf_iterator<char>(std::cin)), std::istreambuf_iterator<char>());
  P p{in}; V args = p.val();
  using Args = typename Fn<F>::Args; using Ret = typename Fn<F>::Ret;
  Args tup = build<Args>(args, std::make_index_sequence<std::tuple_size_v<Args>>{});
  std::string out;
  if constexpr (std::is_void_v<Ret>) { std::apply(call, tup); if constexpr (std::tuple_size_v<Args> > 0) to(out, std::get<0>(tup)); else out = "null"; }
  else { Ret r = std::apply(call, tup); to<std::remove_cv_t<std::remove_reference_t<Ret>>>(out, r); }
  std::cout.flush(); std::fflush(stdout);
  std::fputs("${RESULT_MARK}", stdout); std::fputs(out.c_str(), stdout); std::fflush(stdout); }
} // namespace cmj
`;

export interface CppHarnessInput {
  code: string;
  mode: "function" | "stdio";
  entry?: string;
  isMethod?: boolean;
  userDefinesListNode: boolean;
  userDefinesTreeNode: boolean;
  /** Compiled with exceptions on: catch what escapes the solution and report it. */
  exceptions?: boolean;
}

/**
 * Everything the generated program needs before the user's code: the standard library, LeetCode's
 * implicit `using namespace std`, ListNode/TreeNode and the JSON layer. Compiled once into a
 * precompiled header when possible.
 */
export const JUDGE_HEADER =
  "#pragma once\n" + BITS_STDCPP + "using namespace std;\n" + NODE_TYPES + "#pragma push_macro(\"int\")\n#undef int\n" + JSON_LAYER + "#pragma pop_macro(\"int\")\n";

function callFor(o: CppHarnessInput): string {
  const call = callBody(o);
  // With exceptions on, report an exception that escapes the solution the way a native run would
  // (exit code 70 makes the runner show stderr as the error).
  return o.exceptions
    ? `try ${call} catch (const std::exception& __e) { std::fprintf(stderr, "Uncaught exception: %s\\n", __e.what()); return 70; } catch (...) { std::fprintf(stderr, "Uncaught exception\\n"); return 70; }`
    : call;
}

function callBody(o: CppHarnessInput): string {
  return o.isMethod
    ? `{ Solution __s; using F = decltype(&Solution::${o.entry}); cmj::run<F>([&](auto&&... a) -> decltype(auto) { return __s.${o.entry}(a...); }); }`
    : `{ using F = decltype(&${o.entry}); cmj::run<F>([&](auto&&... a) -> decltype(auto) { return ${o.entry}(a...); }); }`;
}

/** Returns the translation unit to compile and whether it can use the precompiled judge header. */
export function buildCppSource(o: CppHarnessInput): { source: string; usesJudgeHeader: boolean } {
  const ownNodes = o.userDefinesListNode || o.userDefinesTreeNode;
  if (o.mode === "stdio") {
    if (!ownNodes && /\busing\s+namespace\s+std\s*;/.test(o.code)) {
      return { source: `#include "cm/judge.h"\n#line 1 "solution.cpp"\n${o.code}\n`, usesJudgeHeader: true };
    }
    return { source: o.code, usesJudgeHeader: false };
  }
  if (!ownNodes) {
    return {
      source: `#include "cm/judge.h"\n#line 1 "solution.cpp"\n${o.code}\n#line 1 "harness.cpp"\n#undef int\nint main() ${callFor(o)}\n`,
      usesJudgeHeader: true,
    };
  }
  // The user brought their own ListNode/TreeNode: the JSON layer must come after their definitions.
  const [, listDef, treeDef] = NODE_TYPES.split("\n");
  const prelude =
    `#include <bits/stdc++.h>\nusing namespace std;\n` +
    (o.userDefinesListNode ? "" : listDef + "\n") +
    (o.userDefinesTreeNode ? "" : treeDef + "\n") +
    `#line 1 "solution.cpp"\n`;
  return {
    source: `${prelude}${o.code}\n#line 1 "harness.cpp"\n#pragma push_macro("int")\n#undef int\n${JSON_LAYER}\nint main() ${callFor(o)}\n`,
    usesJudgeHeader: false,
  };
}
