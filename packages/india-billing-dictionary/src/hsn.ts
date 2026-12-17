import { getModule } from "./data.js";

interface HsnEntry {
  prefix: string;
  level: string;
  type: "hsn" | "sac";
  description?: string;
  verticals: string[];
  typical_gst_rates_pct?: number[];
  notes?: string;
}

let byPrefix: Map<string, HsnEntry> | undefined;

function table(): Map<string, HsnEntry> {
  if (!byPrefix) {
    const mod = getModule<{ entries: HsnEntry[] }>("hsn_vertical_map");
    byPrefix = new Map(mod.entries.map((e) => [e.prefix, e]));
  }
  return byPrefix;
}

export interface HsnMatch {
  code: string;
  matched_prefix: string;
  type: "hsn" | "sac";
  verticals: string[];
  chapter_description?: string;
  typical_gst_rates_pct?: number[];
  notes?: string;
}

/** Map an HSN/SAC code to candidate verticals by longest prefix (8 → 6 → 4 → 2 digits). */
export function hsnToVerticals(code: string): HsnMatch | undefined {
  const clean = code.replace(/[^0-9]/g, "");
  if (clean.length < 2) return undefined;
  const t = table();
  for (let n = Math.min(clean.length, 8); n >= 2; n--) {
    const e = t.get(clean.slice(0, n));
    if (!e) continue;
    const chapter = t.get(clean.slice(0, clean.startsWith("99") ? 4 : 2));
    return {
      code: clean,
      matched_prefix: e.prefix,
      type: clean.startsWith("99") ? "sac" : "hsn",
      verticals: e.verticals,
      chapter_description: e.description ?? chapter?.description,
      typical_gst_rates_pct: e.typical_gst_rates_pct ?? chapter?.typical_gst_rates_pct,
      notes: e.notes ?? chapter?.notes,
    };
  }
  return undefined;
}

/** Minimum HSN/SAC digits required on an invoice for this aggregate turnover (Rule 46). */
export function requiredHsnDigits(aatoInr: number): 4 | 6 {
  return aatoInr > 5_00_00_000 ? 6 : 4;
}
