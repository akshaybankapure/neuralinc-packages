import { ERROR_MARK, RESULT_MARK } from "./shared.js";
import { stripComments } from "../detect.js";

/**
 * Java support runs on TeaVM: OpenJDK's javac and TeaVM compiled to WebAssembly. TeaVM's class
 * library has no reflection, `Scanner` or `System.setIn`, so the harness is generated from the
 * method signature and stdin is provided by small shims.
 */
export const CM_JSON_JAVA = String.raw`
import java.util.*;

public final class CmJson {
  public static final class V {
    public int k; // 0 null, 1 bool, 2 num, 3 str, 4 arr, 5 obj
    public boolean b; public double d; public long i; public boolean isInt; public String s;
    public List<V> a = new ArrayList<>(); public List<String> keys = new ArrayList<>(); public List<V> vals = new ArrayList<>();
    public V get(int idx) { return a.get(idx); }
  }
  private final String t; private int p;
  private CmJson(String t) { this.t = t; }
  public static V parse(String s) { CmJson j = new CmJson(s); return j.val(); }
  private void ws() { while (p < t.length() && Character.isWhitespace(t.charAt(p))) p++; }
  private V val() {
    ws(); V v = new V(); char c = t.charAt(p);
    if (c == '[') { v.k = 4; p++; ws(); if (t.charAt(p) == ']') { p++; return v; }
      while (true) { v.a.add(val()); ws(); char e = t.charAt(p++); if (e == ']') return v; } }
    if (c == '{') { v.k = 5; p++; ws(); if (t.charAt(p) == '}') { p++; return v; }
      while (true) { ws(); V key = val(); ws(); p++; v.keys.add(key.s); v.vals.add(val()); ws(); char e = t.charAt(p++); if (e == '}') return v; } }
    if (c == '"') { v.k = 3; p++; StringBuilder sb = new StringBuilder();
      while (t.charAt(p) != '"') { char ch = t.charAt(p++);
        if (ch == '\\') { char e = t.charAt(p++);
          switch (e) { case 'n': ch = '\n'; break; case 't': ch = '\t'; break; case 'r': ch = '\r'; break; case 'b': ch = '\b'; break; case 'f': ch = '\f'; break;
            case 'u': ch = (char) Integer.parseInt(t.substring(p, p + 4), 16); p += 4; break; default: ch = e; } }
        sb.append(ch); }
      p++; v.s = sb.toString(); return v; }
    if (t.startsWith("true", p)) { p += 4; v.k = 1; v.b = true; return v; }
    if (t.startsWith("false", p)) { p += 5; v.k = 1; return v; }
    if (t.startsWith("null", p)) { p += 4; return v; }
    int st = p; while (p < t.length() && "+-0123456789.eE".indexOf(t.charAt(p)) >= 0) p++;
    String num = t.substring(st, p); v.k = 2; v.isInt = num.indexOf('.') < 0 && num.indexOf('e') < 0 && num.indexOf('E') < 0;
    if (v.isInt) { v.i = Long.parseLong(num); v.d = v.i; } else { v.d = Double.parseDouble(num); v.i = (long) v.d; }
    return v;
  }

  // ---- JSON -> Java, driven by the declared parameter type ----
  private static String elem(String type) {
    String t = type.trim();
    if (t.endsWith("[]")) return t.substring(0, t.length() - 2).trim();
    int lt = t.indexOf('<'); return lt < 0 ? "Object" : t.substring(lt + 1, t.lastIndexOf('>')).trim();
  }
  private static String[] kv(String type) {
    String inner = elem(type); int depth = 0;
    for (int i = 0; i < inner.length(); i++) { char c = inner.charAt(i);
      if (c == '<') depth++; else if (c == '>') depth--; else if (c == ',' && depth == 0) return new String[] { inner.substring(0, i).trim(), inner.substring(i + 1).trim() }; }
    return new String[] { "String", inner };
  }
  private static String raw(String type) { String t = type.trim(); int lt = t.indexOf('<'); return lt < 0 ? t : t.substring(0, lt).trim(); }

  public static Object conv(V v, String type) {
    String t = type.trim();
    if (t.startsWith("final ")) t = t.substring(6).trim();
    if (v.k == 0 && !t.equals("ListNode") && !t.equals("TreeNode")) return null;
    switch (t) {
      case "int": case "Integer": return Integer.valueOf((int) (v.k == 1 ? (v.b ? 1 : 0) : v.i));
      case "long": case "Long": return Long.valueOf(v.i);
      case "short": case "Short": return Short.valueOf((short) v.i);
      case "byte": case "Byte": return Byte.valueOf((byte) v.i);
      case "double": case "Double": return Double.valueOf(v.d);
      case "float": case "Float": return Float.valueOf((float) v.d);
      case "boolean": case "Boolean": return Boolean.valueOf(v.k == 1 ? v.b : v.d != 0);
      case "char": case "Character": return Character.valueOf(v.k == 3 ? (v.s.isEmpty() ? '\0' : v.s.charAt(0)) : (char) v.i);
      case "String": case "CharSequence": return v.k == 3 ? v.s : String.valueOf(v.k == 2 ? (v.isInt ? String.valueOf(v.i) : String.valueOf(v.d)) : v.b);
      case "ListNode": return CmNodes.list(v);
      case "TreeNode": return CmNodes.tree(v);
      case "Object": return v.k == 3 ? v.s : v.k == 2 ? (v.isInt ? (Object) Long.valueOf(v.i) : Double.valueOf(v.d)) : v.k == 1 ? Boolean.valueOf(v.b) : null;
    }
    if (t.endsWith("[]")) {
      String e = elem(t); int n = v.a.size();
      switch (e) {
        case "int": { int[] r = new int[n]; for (int i = 0; i < n; i++) r[i] = (Integer) conv(v.a.get(i), e); return r; }
        case "long": { long[] r = new long[n]; for (int i = 0; i < n; i++) r[i] = (Long) conv(v.a.get(i), e); return r; }
        case "double": { double[] r = new double[n]; for (int i = 0; i < n; i++) r[i] = (Double) conv(v.a.get(i), e); return r; }
        case "boolean": { boolean[] r = new boolean[n]; for (int i = 0; i < n; i++) r[i] = (Boolean) conv(v.a.get(i), e); return r; }
        case "char": { char[] r = new char[n]; for (int i = 0; i < n; i++) r[i] = (Character) conv(v.a.get(i), e); return r; }
        case "String": { String[] r = new String[n]; for (int i = 0; i < n; i++) r[i] = (String) conv(v.a.get(i), e); return r; }
        case "Integer": { Integer[] r = new Integer[n]; for (int i = 0; i < n; i++) r[i] = (Integer) conv(v.a.get(i), e); return r; }
        case "int[]": { int[][] r = new int[n][]; for (int i = 0; i < n; i++) r[i] = (int[]) conv(v.a.get(i), e); return r; }
        case "long[]": { long[][] r = new long[n][]; for (int i = 0; i < n; i++) r[i] = (long[]) conv(v.a.get(i), e); return r; }
        case "char[]": { char[][] r = new char[n][]; for (int i = 0; i < n; i++) r[i] = (char[]) conv(v.a.get(i), e); return r; }
        case "double[]": { double[][] r = new double[n][]; for (int i = 0; i < n; i++) r[i] = (double[]) conv(v.a.get(i), e); return r; }
        case "boolean[]": { boolean[][] r = new boolean[n][]; for (int i = 0; i < n; i++) r[i] = (boolean[]) conv(v.a.get(i), e); return r; }
        case "String[]": { String[][] r = new String[n][]; for (int i = 0; i < n; i++) r[i] = (String[]) conv(v.a.get(i), e); return r; }
        case "ListNode": { ListNode[] r = new ListNode[n]; for (int i = 0; i < n; i++) r[i] = (ListNode) conv(v.a.get(i), e); return r; }
      }
      throw new IllegalArgumentException("Unsupported parameter type " + t);
    }
    String r = raw(t);
    if (r.equals("List") || r.equals("ArrayList") || r.equals("LinkedList") || r.equals("Collection") || r.equals("Iterable")) {
      List<Object> out = r.equals("LinkedList") ? new LinkedList<>() : new ArrayList<>();
      for (V e : v.a) out.add(conv(e, elem(t))); return out; }
    if (r.equals("Set") || r.equals("HashSet") || r.equals("TreeSet") || r.equals("LinkedHashSet")) {
      Set<Object> out = r.equals("TreeSet") ? new TreeSet<>() : r.equals("HashSet") ? new HashSet<>() : new LinkedHashSet<>();
      for (V e : v.a) out.add(conv(e, elem(t))); return out; }
    if (r.equals("Map") || r.equals("HashMap") || r.equals("TreeMap") || r.equals("LinkedHashMap")) {
      String[] p = kv(t); Map<Object, Object> out = r.equals("TreeMap") ? new TreeMap<>() : r.equals("HashMap") ? new HashMap<>() : new LinkedHashMap<>();
      for (int i = 0; i < v.keys.size(); i++) { V key = new V(); key.k = 3; key.s = v.keys.get(i);
        if (!p[0].equals("String") && !p[0].equals("Character") && !p[0].equals("char")) { key = parse(v.keys.get(i)); }
        out.put(conv(key, p[0]), conv(v.vals.get(i), p[1])); }
      return out; }
    throw new IllegalArgumentException("Unsupported parameter type " + t);
  }

  // ---- Java -> JSON ----
  public static String ser(Object o) { StringBuilder sb = new StringBuilder(); ser(sb, o); return sb.toString(); }
  private static void str(StringBuilder sb, String s) {
    sb.append('"');
    for (int i = 0; i < s.length(); i++) { char c = s.charAt(i);
      switch (c) { case '"': sb.append("\\\""); break; case '\\': sb.append("\\\\"); break; case '\n': sb.append("\\n"); break;
        case '\t': sb.append("\\t"); break; case '\r': sb.append("\\r"); break;
        default: if (c < 0x20) { String h = Integer.toHexString(c); sb.append("\\u"); for (int z = h.length(); z < 4; z++) sb.append('0'); sb.append(h); } else sb.append(c); } }
    sb.append('"');
  }
  private static void num(StringBuilder sb, double d) {
    if (Double.isNaN(d) || Double.isInfinite(d)) { sb.append("null"); return; }
    if (d == Math.rint(d) && Math.abs(d) < 1e15) { sb.append((long) d); return; }
    sb.append(d);
  }
  private static void ser(StringBuilder sb, Object o) {
    if (o == null) { sb.append("null"); return; }
    if (o instanceof String) { str(sb, (String) o); return; }
    if (o instanceof Character) { str(sb, String.valueOf(o)); return; }
    if (o instanceof Boolean) { sb.append(((Boolean) o).booleanValue()); return; }
    if (o instanceof Double || o instanceof Float) { num(sb, ((Number) o).doubleValue()); return; }
    if (o instanceof Number) { sb.append(((Number) o).longValue()); return; }
    if (o instanceof ListNode) { sb.append(CmNodes.listJson((ListNode) o)); return; }
    if (o instanceof TreeNode) { sb.append(CmNodes.treeJson((TreeNode) o)); return; }
    if (o instanceof int[]) { int[] a = (int[]) o; sb.append('['); for (int i = 0; i < a.length; i++) { if (i > 0) sb.append(','); sb.append(a[i]); } sb.append(']'); return; }
    if (o instanceof long[]) { long[] a = (long[]) o; sb.append('['); for (int i = 0; i < a.length; i++) { if (i > 0) sb.append(','); sb.append(a[i]); } sb.append(']'); return; }
    if (o instanceof double[]) { double[] a = (double[]) o; sb.append('['); for (int i = 0; i < a.length; i++) { if (i > 0) sb.append(','); num(sb, a[i]); } sb.append(']'); return; }
    if (o instanceof boolean[]) { boolean[] a = (boolean[]) o; sb.append('['); for (int i = 0; i < a.length; i++) { if (i > 0) sb.append(','); sb.append(a[i]); } sb.append(']'); return; }
    if (o instanceof char[]) { char[] a = (char[]) o; sb.append('['); for (int i = 0; i < a.length; i++) { if (i > 0) sb.append(','); str(sb, String.valueOf(a[i])); } sb.append(']'); return; }
    if (o instanceof Object[]) { Object[] a = (Object[]) o; sb.append('['); for (int i = 0; i < a.length; i++) { if (i > 0) sb.append(','); ser(sb, a[i]); } sb.append(']'); return; }
    if (o instanceof Map) { sb.append('{'); boolean f = true;
      for (Object e : ((Map<?, ?>) o).entrySet()) { Map.Entry<?, ?> en = (Map.Entry<?, ?>) e; if (!f) sb.append(','); f = false;
        str(sb, String.valueOf(en.getKey())); sb.append(':'); ser(sb, en.getValue()); }
      sb.append('}'); return; }
    if (o instanceof Iterable) { sb.append('['); boolean f = true; for (Object e : (Iterable<?>) o) { if (!f) sb.append(','); f = false; ser(sb, e); } sb.append(']'); return; }
    str(sb, String.valueOf(o));
  }
}
`;

export const CM_NODES_JAVA = String.raw`
import java.util.*;

final class CmNodes {
  static ListNode list(CmJson.V v) { ListNode h = null, t = null; for (CmJson.V e : v.a) { ListNode n = new ListNode((int) e.i); if (t == null) h = n; else t.next = n; t = n; } return h; }
  static TreeNode tree(CmJson.V v) {
    if (v.a.isEmpty() || v.a.get(0).k == 0) return null;
    TreeNode root = new TreeNode((int) v.a.get(0).i); ArrayDeque<TreeNode> q = new ArrayDeque<>(); q.add(root); int i = 1;
    while (!q.isEmpty() && i < v.a.size()) { TreeNode n = q.poll();
      if (i < v.a.size() && v.a.get(i).k != 0) { n.left = new TreeNode((int) v.a.get(i).i); q.add(n.left); } i++;
      if (i < v.a.size() && v.a.get(i).k != 0) { n.right = new TreeNode((int) v.a.get(i).i); q.add(n.right); } i++; }
    return root; }
  static String listJson(ListNode h) { StringBuilder sb = new StringBuilder("["); int g = 0; for (; h != null && g < 100000; h = h.next, g++) { if (g > 0) sb.append(','); sb.append(h.val); } return sb.append(']').toString(); }
  static String treeJson(TreeNode r) { List<String> out = new ArrayList<>(); LinkedList<TreeNode> q = new LinkedList<>(); q.add(r);
    while (!q.isEmpty()) { TreeNode n = q.poll(); if (n == null) { out.add("null"); continue; } out.add(String.valueOf(n.val)); q.add(n.left); q.add(n.right); }
    while (!out.isEmpty() && out.get(out.size() - 1).equals("null")) out.remove(out.size() - 1);
    return "[" + String.join(",", out) + "]"; }
}
`;

export const LIST_NODE_JAVA = `class ListNode { int val; ListNode next; ListNode() {} ListNode(int val) { this.val = val; } ListNode(int val, ListNode next) { this.val = val; this.next = next; } }\n`;
export const TREE_NODE_JAVA = `class TreeNode { int val; TreeNode left; TreeNode right; TreeNode() {} TreeNode(int val) { this.val = val; } TreeNode(int val, TreeNode left, TreeNode right) { this.val = val; this.left = left; this.right = right; } }\n`;

/** Minimal `Scanner` / `BufferedReader` replacements over a stdin string (TeaVM has neither for System.in). */
export const CM_STDIN_JAVA = String.raw`
import java.util.*;

public final class CmStdin {
  public static String data = "";
  public static int pos = 0;
}
`;

export const CM_SCANNER_JAVA = String.raw`
import java.util.*;

public class CmScanner {
  public CmScanner(Object ignored) {}
  public CmScanner() {}
  private static boolean ws(char c) { return c == ' ' || c == '\n' || c == '\r' || c == '\t' || c == '\f'; }
  public boolean hasNext() { int p = CmStdin.pos; while (p < CmStdin.data.length() && ws(CmStdin.data.charAt(p))) p++; return p < CmStdin.data.length(); }
  public boolean hasNextLine() { return CmStdin.pos < CmStdin.data.length(); }
  public boolean hasNextInt() { if (!hasNext()) return false; int save = CmStdin.pos; try { Long.parseLong(next()); return true; } catch (NumberFormatException e) { return false; } finally { CmStdin.pos = save; } }
  public String next() { String d = CmStdin.data; int p = CmStdin.pos; while (p < d.length() && ws(d.charAt(p))) p++;
    if (p >= d.length()) throw new NoSuchElementException(); int s = p; while (p < d.length() && !ws(d.charAt(p))) p++; CmStdin.pos = p; return d.substring(s, p); }
  public int nextInt() { return Integer.parseInt(next()); }
  public long nextLong() { return Long.parseLong(next()); }
  public double nextDouble() { return Double.parseDouble(next()); }
  public boolean nextBoolean() { return Boolean.parseBoolean(next()); }
  public String nextLine() { String d = CmStdin.data; if (CmStdin.pos >= d.length()) throw new NoSuchElementException("No line found");
    int nl = d.indexOf('\n', CmStdin.pos); String line = nl < 0 ? d.substring(CmStdin.pos) : d.substring(CmStdin.pos, nl);
    CmStdin.pos = nl < 0 ? d.length() : nl + 1; return line.endsWith("\r") ? line.substring(0, line.length() - 1) : line; }
  public String readLine() { return hasNextLine() ? nextLine() : null; }
  public int read() { return CmStdin.pos < CmStdin.data.length() ? CmStdin.data.charAt(CmStdin.pos++) : -1; }
  public java.util.stream.Stream<String> lines() { List<String> l = new ArrayList<>(); String s; while ((s = readLine()) != null) l.add(s); return l.stream(); }
  public void close() {}
}
`;

const SHIM_PATTERNS: [RegExp, string][] = [
  [/^\s*import\s+java\.util\.Scanner\s*;\s*$/gm, ""],
  [/^\s*import\s+java\.io\.(BufferedReader|InputStreamReader)\s*;\s*$/gm, ""],
  [/new\s+(?:java\.util\.)?Scanner\s*\(\s*System\.in\s*\)/g, "new CmScanner()"],
  [/new\s+(?:java\.io\.)?BufferedReader\s*\(\s*new\s+(?:java\.io\.)?InputStreamReader\s*\(\s*System\.in\s*(?:,[^)]*)?\)\s*(?:,\s*\d+\s*)?\)/g, "new CmScanner()"],
  [/\b(?:java\.util\.)?Scanner\b(?=\s+\w+\s*[=;,)])/g, "CmScanner"],
  [/\b(?:java\.io\.)?BufferedReader\b(?=\s+\w+\s*[=;,)])/g, "CmScanner"],
];

/** Rewrites `new Scanner(System.in)` / `new BufferedReader(new InputStreamReader(System.in))` onto the shim. */
export function shimStdin(code: string): string {
  return SHIM_PATTERNS.reduce((c, [re, rep]) => c.replace(re, rep), code);
}

/** Name of the public top-level class (decides the file name), or null. */
export function publicClassName(code: string): string | null {
  const m = /\bpublic\s+(?:final\s+|abstract\s+)*(?:class|record|interface|enum)\s+([A-Za-z_]\w*)/.exec(stripComments(code, "java"));
  return m ? m[1] : null;
}

export interface JavaSignature {
  returnType: string;
  params: { type: string; name: string }[];
  isStatic: boolean;
}

function splitTopLevel(s: string): string[] {
  const out: string[] = [];
  let depth = 0;
  let cur = "";
  for (const ch of s) {
    if (ch === "<") depth++;
    if (ch === ">") depth--;
    if (ch === "," && depth === 0) {
      out.push(cur);
      cur = "";
    } else cur += ch;
  }
  if (cur.trim()) out.push(cur);
  return out;
}

export function javaSignature(code: string, entry: string): JavaSignature | null {
  const src = stripComments(code, "java");
  const re = new RegExp(String.raw`((?:(?:public|private|protected|static|final|synchronized)\s+)*)([\w$.<>\[\],?\s]+?)\s+${entry}\s*\(([^)]*)\)\s*(?:throws\s+[\w.,\s]+)?\{`);
  const m = re.exec(src);
  if (!m) return null;
  const params = splitTopLevel(m[3])
    .map((p) => p.trim().replace(/@\w+\s*/g, "").replace(/^final\s+/, ""))
    .filter(Boolean)
    .map((p) => {
      const mm = /^(.*?)\s*(\.\.\.)?\s*([A-Za-z_$][\w$]*)\s*((?:\[\s*\])*)$/.exec(p);
      if (!mm) return { type: p, name: "arg" };
      return { type: (mm[1] + (mm[2] ? "[]" : "") + (mm[4] ?? "").replace(/\s+/g, "")).replace(/\s+/g, " ").trim(), name: mm[3] };
    });
  const ret = m[2].trim().replace(/\s+/g, " ");
  const mods = /^((?:(?:public|private|protected|static|final|synchronized)\s+)*)/.exec(ret + " ")![1];
  return { returnType: ret.slice(mods.length).trim() || ret, params, isStatic: /\bstatic\b/.test(m[1] + " " + mods) };
}

function boxed(t: string): string {
  return ({ int: "Integer", long: "Long", double: "Double", float: "Float", boolean: "Boolean", char: "Character", short: "Short", byte: "Byte" } as Record<string, string>)[t] ?? t;
}


const CATCH = (indent: string) => `${indent}} catch (Throwable t) {
${indent}  System.out.flush();
${indent}  String m = t.getMessage();
${indent}  System.out.print(${JSON.stringify(ERROR_MARK)} + t.getClass().getName() + (m != null ? ": " + m : ""));
${indent}  System.out.flush();
${indent}  return;
${indent}}`;

export function buildJavaMain(o: { entry: string; isMethod: boolean; className: string; sig: JavaSignature }): string {
  const { sig } = o;
  const decls = sig.params
    .map((p, i) => {
      const t = p.type;
      const cast = /^(int|long|double|float|boolean|char|short|byte)$/.test(t) ? `(${boxed(t)})` : `(${t})`;
      return `    ${t} p${i} = ${cast} CmJson.conv(a.get(${i}), ${JSON.stringify(t)});`;
    })
    .join("\n");
  const args = sig.params.map((_, i) => `p${i}`).join(", ");
  const target = sig.isStatic ? o.className : `new ${o.className}()`;
  const call = `${target}.${o.entry}(${args})`;
  const body =
    sig.returnType === "void"
      ? `    ${call};\n    out = ${sig.params.length ? "CmJson.ser(p0)" : '"null"'};`
      : `    Object r = ${call};\n    out = CmJson.ser(r);`;
  return `import java.util.*;

@SuppressWarnings({"unchecked", "rawtypes"})
public class CmMain {
  public static void main(String[] args) throws Throwable {
    CmJson.V a = CmJson.parse(args[0]);
    if (a.a.size() != ${sig.params.length}) throw new IllegalArgumentException("expected ${sig.params.length} arguments, got " + a.a.size());
    String out;
${decls}
    try {
${body.replace(/^/gm, "  ")}
${CATCH("    ")}
    System.out.flush();
    System.out.print(${JSON.stringify(RESULT_MARK)} + out);
    System.out.flush();
  }
}
`;
}

export function buildJavaStdioMain(className: string): string {
  return `public class CmMain {
  public static void main(String[] args) throws Throwable {
    CmStdin.data = args[0];
    try {
      ${className}.main(new String[0]);
${CATCH("    ")}
    System.out.flush();
  }
}
`;
}
