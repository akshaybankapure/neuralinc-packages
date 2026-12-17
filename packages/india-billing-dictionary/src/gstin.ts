const CHARS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ";
const GSTIN_RE = /^[0-9]{2}[A-Z0-9]{10}[0-9A-Z]{3}$/;
const PAN_RE = /^[A-Z]{3}[ABCFGHJLPT][A-Z][0-9]{4}[A-Z]$/;

/** PAN 4th character → holder type. */
export const PAN_HOLDER_TYPES: Record<string, { constitution: string; label: string }> = {
  P: { constitution: "const.proprietorship", label: "Individual / proprietor" },
  H: { constitution: "const.huf", label: "Hindu Undivided Family" },
  F: { constitution: "const.partnership", label: "Firm / LLP" },
  C: { constitution: "const.private_ltd", label: "Company" },
  A: { constitution: "const.aop_boi", label: "Association of persons (incl. societies, co-ops)" },
  B: { constitution: "const.aop_boi", label: "Body of individuals" },
  T: { constitution: "const.trust", label: "Trust" },
  G: { constitution: "const.govt_dept", label: "Government" },
  L: { constitution: "const.local_authority", label: "Local authority" },
  J: { constitution: "const.individual", label: "Artificial juridical person" },
};

/** GSTIN checksum character for the first 14 characters. */
export function gstinCheckChar(first14: string): string {
  let sum = 0;
  for (let i = 0; i < 14; i++) {
    const v = CHARS.indexOf(first14[i] ?? "");
    if (v < 0) throw new Error(`Invalid GSTIN character: ${first14[i]}`);
    const p = v * (i % 2 === 0 ? 1 : 2);
    sum += Math.floor(p / 36) + (p % 36);
  }
  return CHARS[(36 - (sum % 36)) % 36] as string;
}

export interface GstinInfo {
  gstin: string;
  valid: boolean;
  errors: string[];
  state_code: string;
  state_id?: string;
  pan: string;
  pan_valid: boolean;
  holder_type?: string;
  constitution?: string;
  entity_number: string;
  /** 'Z' for normal; 'D' TDS deductor; 'C' TCS collector (e-commerce operator). */
  registration_hint: string;
}

const STATE_CODES: Record<string, string> = {
  "01": "state.JK", "02": "state.HP", "03": "state.PB", "04": "state.CH", "05": "state.UK", "06": "state.HR", "07": "state.DL",
  "08": "state.RJ", "09": "state.UP", "10": "state.BR", "11": "state.SK", "12": "state.AR", "13": "state.NL", "14": "state.MN",
  "15": "state.MZ", "16": "state.TR", "17": "state.ML", "18": "state.AS", "19": "state.WB", "20": "state.JH", "21": "state.OD",
  "22": "state.CG", "23": "state.MP", "24": "state.GJ", "25": "state.DH", "26": "state.DH", "27": "state.MH", "28": "state.AP",
  "29": "state.KA", "30": "state.GA", "31": "state.LD", "32": "state.KL", "33": "state.TN", "34": "state.PY", "35": "state.AN",
  "36": "state.TS", "37": "state.AP", "38": "state.LA", "97": "state.OT", "96": "state.FX",
};

/** GST state code (2 digits) → state id. Includes legacy 25 (Daman & Diu) and 28 (undivided AP). */
export function stateIdFromCode(code: string): string | undefined {
  return STATE_CODES[code.padStart(2, "0")];
}

/** Validate and decode a GSTIN (format, state code, embedded PAN, checksum). */
export function parseGstin(input: string): GstinInfo {
  const gstin = input.trim().toUpperCase().replace(/\s+/g, "");
  const errors: string[] = [];
  if (gstin.length !== 15) errors.push("must be 15 characters");
  if (!GSTIN_RE.test(gstin)) errors.push("bad format");
  const state_code = gstin.slice(0, 2);
  const state_id = stateIdFromCode(state_code);
  if (!state_id && gstin.length >= 2) errors.push(`unknown state code ${state_code}`);
  const pan = gstin.slice(2, 12);
  const pan_valid = PAN_RE.test(pan);
  if (!pan_valid) errors.push("embedded PAN invalid");
  if (gstin.length === 15 && errors.length === 0) {
    const expected = gstinCheckChar(gstin.slice(0, 14));
    if (gstin[14] !== expected) errors.push(`checksum mismatch (expected ${expected})`);
  }
  const holder = PAN_HOLDER_TYPES[pan[3] ?? ""];
  return {
    gstin,
    valid: errors.length === 0,
    errors,
    state_code,
    state_id,
    pan,
    pan_valid,
    holder_type: holder?.label,
    constitution: holder?.constitution,
    entity_number: gstin.slice(12, 13),
    registration_hint: gstin.slice(13, 14),
  };
}

/** True if the GSTIN is well-formed with a correct checksum. */
export function isValidGstin(input: string): boolean {
  return parseGstin(input).valid;
}

/** Find GSTIN-looking strings in free text (does not validate). */
export function findGstins(text: string): string[] {
  return [...new Set(text.toUpperCase().match(/\b[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][0-9A-Z][A-Z0-9][0-9A-Z]\b/g) ?? [])];
}
