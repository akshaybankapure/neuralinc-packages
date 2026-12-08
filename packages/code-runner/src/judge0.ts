import type { CodeRunner } from "./runner.js";
import type { Language, RunRequest, RunResult } from "./types.js";

/** Judge0 language ids used by codemamaa (and Judge0 CE in general). */
export const JUDGE0_LANGUAGES: Record<number, Language> = {
  71: "python", 70: "python", 92: "python", 100: "python", 109: "python",
  63: "javascript", 93: "javascript", 97: "javascript", 102: "javascript",
  54: "cpp", 52: "cpp", 53: "cpp", 76: "cpp", 105: "cpp",
  62: "java", 91: "java",
};

export interface ExecutePhpBody {
  code: string;
  languageId: number | string;
  testCases?: { input: string; expected?: string }[];
}

/**
 * Drop-in replacement for a `POST /execute.php` call: same request body, same response shape
 * (`testResults[]` with `id/passed/input/expected/actual`, plus `output/stderr/compile_output`).
 */
export function runJudge0Compatible(runner: CodeRunner, body: ExecutePhpBody, extra: Partial<RunRequest> = {}): Promise<RunResult> {
  const language = JUDGE0_LANGUAGES[Number(body.languageId)];
  if (!language) return Promise.reject(new Error(`Unknown Judge0 language id ${body.languageId}`));
  return runner.run({ language, code: body.code, testCases: body.testCases, mode: "function", ...extra });
}
