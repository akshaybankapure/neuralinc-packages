import { execFileSync, spawnSync } from "node:child_process";
import { mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import {
  CM_JSON_JAVA, CM_NODES_JAVA, CM_SCANNER_JAVA, CM_STDIN_JAVA, LIST_NODE_JAVA, TREE_NODE_JAVA,
  buildJavaMain, buildJavaStdioMain, javaSignature, shimStdin,
} from "../../src/harness/java";
import { ERROR_MARK, RESULT_MARK } from "../../src/harness/shared";

const hasJavac = spawnSync("javac", ["-version"]).status === 0;

describe("javaSignature", () => {
  it("parses generic, array and varargs parameters", () => {
    const sig = javaSignature(
      "class Solution { public List<List<Integer>> f(List<String> w, Map<String, Integer> m, char[][] g, final int k, int... rest) { return null; } }",
      "f",
    )!;
    expect(sig.returnType).toBe("List<List<Integer>>");
    expect(sig.params.map((p) => p.type)).toEqual(["List<String>", "Map<String, Integer>", "char[][]", "int", "int[]"]);
    expect(sig.isStatic).toBe(false);
  });
});

describe("shimStdin", () => {
  it("routes Scanner and BufferedReader on System.in to the shim", () => {
    const out = shimStdin("import java.util.Scanner;\nScanner sc = new Scanner(System.in);\nBufferedReader br = new BufferedReader(new InputStreamReader(System.in));");
    expect(out).toContain("CmScanner sc = new CmScanner()");
    expect(out).toContain("CmScanner br = new CmScanner()");
    expect(out).not.toContain("import java.util.Scanner");
  });
});

// The browser uses TeaVM's javac; a local JDK compiles the same sources, which catches harness bugs cheaply.
describe.skipIf(!hasJavac)("generated Java harness (local JDK)", () => {
  function runJava(files: Record<string, string>, arg: string): string {
    const dir = mkdtempSync(join(tmpdir(), "cm-java-"));
    for (const [name, src] of Object.entries(files)) writeFileSync(join(dir, name), src);
    execFileSync("javac", ["-nowarn", "-d", dir, ...Object.keys(files).map((f) => join(dir, f))], { stdio: "pipe" });
    return execFileSync("java", ["-cp", dir, "CmMain", arg], { stdio: ["pipe", "pipe", "pipe"] }).toString();
  }
  const support = { "CmJson.java": CM_JSON_JAVA, "CmNodes.java": CM_NODES_JAVA, "ListNode.java": LIST_NODE_JAVA, "TreeNode.java": TREE_NODE_JAVA };

  it("converts arguments and serialises results", () => {
    const code = `import java.util.*;
class Solution {
  public List<List<Integer>> f(List<String> w, Map<String,Integer> m, TreeNode t, ListNode l, char[][] g, double d, int[] a) {
    List<List<Integer>> r = new ArrayList<>();
    r.add(Arrays.asList(w.size(), m.get("a"), t.left.val, l.next.val, (int) g[1][0], (int) Math.round(d), a[2]));
    return r;
  }
}`;
    const main = buildJavaMain({ entry: "f", isMethod: true, className: "Solution", sig: javaSignature(code, "f")! });
    const out = runJava({ "Solution.java": code, ...support, "CmMain.java": main }, '[["x","y"],{"a":7},[3,9,20],[1,2],[["a","b"],["c"]],2.6,[1,2,3]]');
    expect(out).toBe(`${RESULT_MARK}[[2,7,9,2,99,3,3]]`);
  });

  it("returns the first argument for void methods and reports exceptions", () => {
    const code = "import java.util.*;\nclass Solution { public void sortIt(int[] a) { Arrays.sort(a); } public int boom(int[] a) { return a[5]; } }";
    const sortMain = buildJavaMain({ entry: "sortIt", isMethod: true, className: "Solution", sig: javaSignature(code, "sortIt")! });
    expect(runJava({ "Solution.java": code, ...support, "CmMain.java": sortMain }, "[[3,1,2]]")).toBe(`${RESULT_MARK}[1,2,3]`);
    const boomMain = buildJavaMain({ entry: "boom", isMethod: true, className: "Solution", sig: javaSignature(code, "boom")! });
    expect(runJava({ "Solution.java": code, ...support, "CmMain.java": boomMain }, "[[1]]")).toMatch(
      new RegExp(`^${ERROR_MARK}java.lang.ArrayIndexOutOfBoundsException`),
    );
  });

  it("feeds stdin through the Scanner shim", () => {
    const code = "import java.util.*;\npublic class Main { public static void main(String[] a) { Scanner sc = new Scanner(System.in); int n = sc.nextInt(); long s = 0; for (int i = 0; i < n; i++) s += sc.nextLong(); sc.nextLine(); System.out.println(s + \" \" + sc.nextLine()); } }";
    const out = runJava({ "Main.java": shimStdin(code), "CmStdin.java": CM_STDIN_JAVA, "CmScanner.java": CM_SCANNER_JAVA, "CmMain.java": buildJavaStdioMain("Main") }, "3\n1 2 3\nhello world\n");
    expect(out).toBe("6 hello world\n");
  });
});
