import { readJson } from "./data.js";
import { findGstins, parseGstin } from "./gstin.js";
import { hsnToVerticals } from "./hsn.js";
import { findAliases, normalise, verticalOfId } from "./lookup.js";
import { stateFromPin } from "./states.js";
import type { DetectInput, DetectResult, Scored } from "./types.js";

interface DetectionEntry {
  name: string;
  strong: string[];
  medium: string[];
  weak: string[];
  negative: string[];
  hsn_prefixes: string[];
  units: string[];
}

const W = { hsn: 0.9, signal: 0.8, alias: 0.5 } as const;
const STRENGTH = { strong: 1, medium: 0.6, weak: 0.25, negative: -1 } as const;

function detectionIndex(): Record<string, DetectionEntry> {
  return readJson<Record<string, DetectionEntry>>("generated/detection_index.json");
}

function bump(map: Map<string, Scored>, key: string, by: number, why: string) {
  const s = map.get(key) ?? { value: key, score: 0, evidence: [] };
  s.score += by;
  if (s.evidence.length < 12) s.evidence.push(why);
  map.set(key, s);
}

function signalHit(textNorm: string, signal: string): boolean {
  const s = normalise(signal);
  if (s.length < 3 || s.split(" ").length > 4) return false; // long descriptive signals are for humans
  return ` ${textNorm} `.includes(` ${s} `);
}

/**
 * Infer verticals, state and registration type from a bill.
 * Multi-label: every vertical scoring ≥ 35% of the top score (and ≥ 1.0) is returned.
 */
export function detect(input: DetectInput): DetectResult {
  const text = input.text ?? "";
  const textNorm = normalise(text);
  const verticals = new Map<string, Scored>();

  // 1. HSN/SAC — structured lines first, else "HSN 1234" patterns in text
  const lines = [...(input.lines ?? [])];
  if (lines.length === 0) {
    for (const m of text.matchAll(/\b(?:HSN|SAC)(?:\s*(?:\/|or)\s*SAC)?\s*(?:code)?\s*[:#-]?\s*(\d{4,8})\b/gi)) lines.push({ hsn: m[1] });
  }
  const total = lines.reduce((a, l) => a + (l.amount ?? 0), 0);
  for (const l of lines) {
    if (l.hsn) {
      const hit = hsnToVerticals(l.hsn);
      if (hit) {
        const share = total > 0 ? (l.amount ?? 0) / total : 1 / lines.length;
        const each = (W.hsn * 3 * share) / Math.max(1, hit.verticals.length) ** 0.5;
        for (const v of hit.verticals) bump(verticals, v, each, `HSN/SAC ${l.hsn} → ${hit.matched_prefix}`);
      }
    }
  }

  // 2. Vertical detection signals (strong/medium/weak/negative phrases)
  const idx = detectionIndex();
  const allText = `${textNorm} ${normalise(lines.map((l) => l.description ?? "").join(" "))}`;
  for (const [vid, e] of Object.entries(idx)) {
    for (const tier of ["strong", "medium", "weak", "negative"] as const) {
      for (const sig of e[tier]) {
        if (signalHit(allText, sig)) bump(verticals, vid, W.signal * STRENGTH[tier], `${tier}: "${sig}"`);
      }
    }
  }

  // 3. Aliases of vertical-specific ids
  const aliasHits = findAliases(allText);
  const matched_ids: Scored[] = [];
  const perVertical = new Map<string, number>();
  for (const [id, phrases] of aliasHits) {
    matched_ids.push({ value: id, score: phrases.length, evidence: phrases });
    const v = verticalOfId(id);
    if (!v) continue;
    const n = perVertical.get(v) ?? 0;
    if (n >= 8) continue; // cap alias contribution per vertical
    perVertical.set(v, n + 1);
    bump(verticals, v, W.alias, `alias "${phrases[0]}" → ${id}`);
  }

  const ranked = [...verticals.values()].filter((s) => s.score > 0).sort((a, b) => b.score - a.score);
  const top = ranked[0]?.score ?? 0;
  const chosen = ranked.filter((s) => s.score >= 1 && s.score >= 0.35 * top).map((s) => ({ ...s, score: Math.round(s.score * 100) / 100 }));

  // 4. State: GSTIN beats PIN
  const gstins = findGstins(text);
  let state: Scored | undefined;
  const validG = gstins.map(parseGstin).find((g) => g.valid) ?? gstins.map(parseGstin).find((g) => g.state_id);
  if (validG?.state_id) state = { value: validG.state_id, score: validG.valid ? 1 : 0.7, evidence: [`GSTIN ${validG.gstin}`] };
  if (!state) {
    const pin = text.match(/(?:pin\s*(?:code)?\s*[:.-]?\s*|[-–]\s?)(\d{3}\s?\d{3})\b/i)?.[1];
    const st = pin ? stateFromPin(pin) : undefined;
    if (st && pin) state = { value: st.id, score: 0.5, evidence: [`PIN ${pin}`] };
  }

  // 5. Registration type
  let gst_registration: Scored | undefined;
  if (/composition taxable person/i.test(text)) gst_registration = { value: "gstreg.composition_goods", score: 0.9, evidence: ["composition legend"] };
  else if (gstins.length && /\b(cgst|sgst|igst|utgst)\b/i.test(text)) gst_registration = { value: "gstreg.regular", score: 0.8, evidence: ["GSTIN + tax lines"] };
  else if (/bill of supply/i.test(text)) gst_registration = { value: "gstreg.composition_goods", score: 0.5, evidence: ["'Bill of Supply' title (composition or exempt supplies)"] };
  else if (!gstins.length && text.trim()) gst_registration = { value: "gstreg.unregistered", score: 0.4, evidence: ["no GSTIN found"] };
  if (validG?.registration_hint === "D") gst_registration = { value: "gstreg.tds_deductor", score: 0.9, evidence: ["GSTIN 14th char D"] };
  if (validG?.registration_hint === "C") gst_registration = { value: "gstreg.tcs_eco", score: 0.9, evidence: ["GSTIN 14th char C"] };

  matched_ids.sort((a, b) => b.score - a.score);
  return {
    verticals: chosen,
    primary_vertical: chosen[0]?.value,
    state,
    gst_registration,
    gstins,
    matched_ids: matched_ids.slice(0, 60),
  };
}
