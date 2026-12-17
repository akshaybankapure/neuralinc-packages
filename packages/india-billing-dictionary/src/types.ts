/** Confidence of a fact: law, practice, or "check before relying". */
export type Confidence = "statutory" | "common_practice" | "regional_practice" | "verify";

export type ModuleName =
  | "registry"
  | "business_profile"
  | "tax_india"
  | "documents"
  | "units_and_fields"
  | "universal_charges"
  | "states"
  | "hsn_vertical_map"
  | "regional_lexicon"
  | "combination_engine";

/** Aliases keyed by language code; `<lang>_latn` holds romanised spellings. */
export type Aliases = Record<string, string[]>;

export interface ChargeElement {
  id: string;
  name: string;
  kind: string;
  description?: string;
  aliases: Aliases;
  detect?: { keywords?: string[]; regex?: string[]; co_occurs_with?: string[]; negative_keywords?: string[] };
  calc?: { methods?: string[]; basis?: string; formula?: string; typical_range?: Record<string, unknown>; rounding?: string; [k: string]: unknown };
  tax_treatment?: {
    in_taxable_value?: boolean;
    gst?: string;
    rate_pct?: number | number[] | string;
    hsn_sac?: string;
    itc?: string;
    notes?: string;
    confidence?: Confidence;
    [k: string]: unknown;
  };
  applies_to?: Record<string, unknown>;
  accounting?: Record<string, unknown>;
  edge_cases?: string[];
  [k: string]: unknown;
}

export interface Field {
  id: string;
  name: string;
  type?: string;
  unit?: string;
  enum?: string[];
  required?: boolean;
  aliases?: Aliases;
  validation?: string;
  examples?: unknown[];
  [k: string]: unknown;
}

export interface Vertical {
  id: string;
  name: string;
  sector: string;
  summary: string;
  subsegments: Array<{ id: string; name: string; [k: string]: unknown }>;
  typical_roles: string[];
  typical_channels?: string[];
  hsn_sac: Array<{ code: string; description?: string; gst_rate_pct?: unknown; [k: string]: unknown }>;
  billing_models: string[];
  header_fields?: Field[];
  line_item_fields: Field[];
  charge_elements: ChargeElement[];
  uses_universal_charges?: string[];
  computation_order: Array<{ step: number; name: string; formula?: string; output?: string; [k: string]: unknown }>;
  documents: Array<{ doc: string; when?: string; mandatory?: boolean; [k: string]: unknown }>;
  taxes: Array<{ tax: string; when?: string; notes?: string; [k: string]: unknown }>;
  compliance: Array<{ id: string; name: string; [k: string]: unknown }>;
  scale_variations: Record<string, unknown>;
  role_variations?: Record<string, unknown>;
  state_variations: Array<{ state: string; detail?: string; [k: string]: unknown }>;
  detection_signals: Record<string, unknown>;
  validation_rules: Array<{ id: string; check: string; severity?: string; [k: string]: unknown }>;
  example_invoices: Array<Record<string, unknown>>;
  edge_cases: string[];
  [k: string]: unknown;
}

export interface Registry {
  module: "registry";
  version: string;
  as_of: string;
  kinds: Record<string, string>;
  calc_methods: Record<string, string>;
  billing_models: Record<string, string>;
  scales: Record<string, string>;
  footprints: Record<string, string>;
  constitutions: Record<string, string>;
  gst_registration_types: Record<string, string>;
  roles: Record<string, string>;
  channels: Record<string, string>;
  customer_types: Record<string, string>;
  documents: Record<string, string>;
  units: Record<string, string>;
  universal_charges: Record<string, string>;
  taxes: Record<string, string>;
  verticals: Record<string, string>;
  states: Record<string, string>;
  languages: Record<string, string>;
}

export interface StateInfo {
  id: string;
  name: string;
  type: string;
  gst_state_code: string;
  gst_tax_type: "SGST" | "UTGST" | string;
  languages?: string[];
  eway_bill?: Record<string, unknown>;
  [k: string]: unknown;
}

/** A business profile — see modules/01_business_profile.json → profile_shape. */
export interface BusinessProfile {
  scale?: string;
  footprint?: string;
  constitution?: string;
  gst_registration?: string[];
  roles?: string[];
  verticals: string[];
  channels?: string[];
  customer_types?: string[];
  states?: string[];
  /** Aggregate annual turnover in rupees; drives e-invoice/HSN-digit/B2C-QR rules. */
  aato_inr?: number;
}

export interface Conflict {
  id: string;
  severity: "error" | "warn";
  message: string;
}

export interface ResolvedProfile {
  profile: BusinessProfile;
  conflicts: Conflict[];
  documents: string[];
  forbidden_charges: string[];
  charges: string[];
  fields: string[];
  taxes: string[];
  compliance: string[];
  validation_rules: string[];
  required_texts: string[];
  notes: string[];
  state_overlays: Record<string, {
    name: string;
    gst_state_code: string;
    gst_tax_type: string;
    languages: string[];
    eway_bill?: unknown;
    apmc_mandi?: unknown;
    vertical_notes: Array<{ vertical: string; detail: unknown }>;
  }>;
}

export interface DetectInput {
  /** Raw text of the bill (OCR or PDF text). */
  text?: string;
  /** Structured lines, if available. */
  lines?: Array<{ hsn?: string; description?: string; amount?: number }>;
}

export interface Scored<T = string> {
  value: T;
  score: number;
  evidence: string[];
}

export interface DetectResult {
  verticals: Scored[];
  primary_vertical?: string;
  state?: Scored;
  gst_registration?: Scored;
  gstins: string[];
  matched_ids: Scored[];
}
