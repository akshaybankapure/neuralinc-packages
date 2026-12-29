import type { Language } from "./types.js";

/** Removes comments and string/char literals so regexes see only code. Keeps line structure. */
export function stripComments(code: string, lang: Language): string {
  if (lang === "python") {
    return code
      .replace(/("""|''')[\s\S]*?\1/g, (m) => m.replace(/[^\n]/g, " "))
      .replace(/#.*$/gm, "");
  }
  return code
    .replace(/\/\*[\s\S]*?\*\//g, (m) => m.replace(/[^\n]/g, " "))
    .replace(/\/\/.*$/gm, "")
    .replace(/"(?:\\.|[^"\\\n])*"/g, '""');
}

const CPP_KEYWORDS = new Set(["if", "for", "while", "switch", "return", "main", "catch", "sizeof", "operator"]);

export interface EntryPoint {
  name: string;
  /** True when the entry is a method on `class Solution`. */
  isMethod: boolean;
}

function solutionBody(code: string): string | null {
  const m = /\bclass\s+Solution\b[^{:]*[:{]/.exec(code);
  if (!m) return null;
  return code.slice(m.index + m[0].length);
}

/** Blanks comments, strings, text blocks and char literals in one pass, so a quote or brace inside one cannot confuse the rest. */
function blankJavaLiterals(code: string): string {
  return code.replace(
    /\/\*[\s\S]*?\*\/|\/\/.*|"""[\s\S]*?"""|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'/g,
    (m) => (m[0] === "/" ? " " : m[0] + m[0]),
  );
}

/** Text after `open` (the index of a `{`) up to its closing brace, with nested blocks emptied to `{}`. */
function javaClassMembers(src: string, open: number): { members: string; closed: boolean } {
  let members = "";
  let depth = 0;
  for (let i = open + 1; i < src.length; i++) {
    const c = src[i];
    if (c === "}") {
      if (depth === 0) return { members, closed: true };
      depth--;
    }
    if (depth === 0) members += c;
    if (c === "{") depth++;
  }
  return { members, closed: false };
}

/** Names of the methods declared in `src`, in order. Constructors, records, anonymous classes and `main` are left out. */
function javaMethods(src: string): { name: string; access: string }[] {
  const out: { name: string; access: string }[] = [];
  for (const head of src.replace(/@(?!interface\b)[\w.]+(?:\s*\([^)]*\))?/g, " ").matchAll(/[^;{}]+(?=\{)/g)) {
    const m = /^([\w$.<>\[\],?&\s]*[\w$>\]])\s+([A-Za-z_$][\w$]*)\s*\([^()]*\)\s*(?:throws\s[\w$.,\s]+)?$/.exec(head[0].trim());
    if (!m || m[2] === "main") continue;
    const type = m[1].replace(/\b(?:public|protected|private|static|final|synchronized|strictfp)\b/g, "").trim();
    // A constructor has no return type.
    if (!type || /^(?:new|record)\b/.test(type)) continue;
    out.push({ name: m[2], access: /\b(?:public|private)\b/.exec(m[1])?.[0] ?? "" });
  }
  return out;
}

function javaEntryName(code: string): string | null {
  const src = blankJavaLiterals(code);
  const cls =
    /\bclass\s+Solution\b[^{]*\{/.exec(src) ??
    /\bpublic\s+(?:(?:final|abstract)\s+)*class\s[^{]*\{/.exec(src) ??
    /\bclass\s[^{]*\{/.exec(src);
  let methods: { name: string; access: string }[];
  if (cls) {
    const open = cls.index + cls[0].length - 1;
    const { members, closed } = javaClassMembers(src, open);
    methods = javaMethods(members);
    // Unbalanced braces: take any method, so that the compiler gets to report the syntax error.
    if (!methods.length && !closed) methods = javaMethods(src.slice(open + 1));
  } else {
    methods = javaMethods(src);
  }
  const best = methods.find((m) => m.access === "public") ?? methods.find((m) => m.access !== "private") ?? methods[0];
  return best?.name ?? null;
}

export function detectEntry(code: string, lang: Language, explicit?: string): EntryPoint | null {
  const src = stripComments(code, lang);
  const hasSolution = /\bclass\s+Solution\b/.test(src);
  if (explicit) {
    return { name: explicit, isMethod: hasSolution && new RegExp(`\\b${explicit}\\s*\\(`).test(solutionBody(src) ?? "") };
  }
  switch (lang) {
    case "python": {
      if (hasSolution) {
        const body = solutionBody(src)!;
        for (const m of body.matchAll(/^[ \t]+def\s+([A-Za-z_]\w*)\s*\(/gm)) {
          if (!m[1].startsWith("_")) return { name: m[1], isMethod: true };
        }
      }
      const m = /^def\s+([A-Za-z_]\w*)\s*\(/m.exec(src);
      return m ? { name: m[1], isMethod: false } : null;
    }
    case "javascript": {
      if (hasSolution) {
        const body = solutionBody(src)!;
        for (const m of body.matchAll(/^\s*(?:async\s+)?([A-Za-z_$][\w$]*)\s*\([^)]*\)\s*\{/gm)) {
          if (!["constructor", "if", "for", "while", "switch", "catch", "function"].includes(m[1])) return { name: m[1], isMethod: true };
        }
      }
      const patterns = [
        /^\s*(?:async\s+)?function\s*\*?\s*([A-Za-z_$][\w$]*)\s*\(/m,
        /^\s*(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s+)?(?:function\b|\([^)]*\)\s*=>|[A-Za-z_$][\w$]*\s*=>)/m,
      ];
      const hits = patterns
        .map((p) => p.exec(src))
        .filter((m): m is RegExpExecArray => !!m)
        .sort((a, b) => a.index - b.index);
      return hits.length ? { name: hits[0][1], isMethod: false } : null;
    }
    case "cpp": {
      const fn = /([A-Za-z_]\w*)\s*\(([^;{}()]|\([^()]*\))*\)\s*(?:const\s*)?(?:noexcept\s*)?\{/g;
      if (hasSolution) {
        const body = solutionBody(src)!;
        const pub = body.search(/\bpublic\s*:/);
        const scan = pub >= 0 ? body.slice(pub) : body;
        for (const m of scan.matchAll(fn)) {
          if (!CPP_KEYWORDS.has(m[1]) && m[1] !== "Solution") return { name: m[1], isMethod: true };
        }
      }
      // Top-level functions only: track brace depth.
      let depth = 0;
      for (let i = 0; i < src.length; i++) {
        const c = src[i];
        if (c === "{") depth++;
        else if (c === "}") depth--;
        else if (depth === 0 && /[A-Za-z_]/.test(c) && (i === 0 || /[\s;}*&>]/.test(src[i - 1]))) {
          fn.lastIndex = i;
          const m = fn.exec(src);
          if (m && m.index === i && !CPP_KEYWORDS.has(m[1]) && !/\bstruct\b|\bclass\b/.test(src.slice(src.lastIndexOf("\n", i), i))) {
            return { name: m[1], isMethod: false };
          }
        }
      }
      return null;
    }
    case "java": {
      const name = javaEntryName(code);
      return name ? { name, isMethod: hasSolution } : null;
    }
  }
}

export function definesType(code: string, lang: Language, type: "ListNode" | "TreeNode"): boolean {
  const src = stripComments(code, lang);
  if (lang === "python") return new RegExp(`^class\\s+${type}\\b`, "m").test(src);
  if (lang === "javascript") return new RegExp(`\\b(?:class|function)\\s+${type}\\b`).test(src);
  return new RegExp(`\\b(?:struct|class)\\s+${type}\\s*\\{`).test(src);
}

/** True when C++ code uses exceptions (try/catch/throw), which need the exception-enabled C++ library. */
export function usesCppExceptions(code: string): boolean {
  return /\b(?:try|catch|throw)\b/.test(stripComments(code, "cpp").replace(/'(?:\\.|[^'\\\n])*'/g, "''"));
}
