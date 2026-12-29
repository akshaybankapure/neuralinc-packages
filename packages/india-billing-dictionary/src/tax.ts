import { stateIdFromCode } from "./gstin.js";

/** Date GST 2.0 rates took effect (12% and 28% slabs removed). */
export const GST_2_0_DATE = "2025-09-22";
/** Date compensation cess ended for all goods (tobacco & pan masala moved to 40%). */
export const CESS_END_DATE = "2026-02-01";

const RATES_BEFORE_2_0 = [0, 0.1, 0.25, 1.5, 3, 5, 6, 7.5, 12, 18, 28];
const RATES_FROM_2_0 = [0, 0.1, 0.25, 1, 1.5, 3, 5, 6, 18, 40];

/** GST state codes of UTs without legislature (UTGST instead of SGST). */
export const UTGST_STATE_CODES = ["04", "26", "31", "35", "38"];

/** India is UTC+05:30 all year. */
const IST_OFFSET_MS = 330 * 60_000;

/**
 * Indian calendar date (YYYY-MM-DD) for a date. A string without a time zone names a calendar date
 * and is used as written. A `Date`, or a string with a time zone, is a moment in time and becomes
 * the date in India at that moment. Throws a RangeError if the date cannot be parsed.
 */
function indianDate(date: string | Date): string {
  const d = typeof date === "string" ? new Date(date) : date;
  if (typeof date === "string") {
    // JavaScript reads date-only ISO strings as UTC, and other strings without a zone as local time.
    if (/^\d{4}(?:-\d{2}){0,2}$/.test(date)) return d.toISOString().slice(0, 10);
    const hasZone = /:\d{2}.*(?:Z|[+-]\d{2}:?\d{2})|\b(?:GMT|UTC?|[ECMP][SD]T)\b/i.test(date);
    if (!hasZone) return new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate())).toISOString().slice(0, 10);
  }
  return new Date(d.getTime() + IST_OFFSET_MS).toISOString().slice(0, 10);
}

/** GST rates (%) that can legitimately appear on an invoice of this date. Includes composition and special rates. */
export function validGstRates(date: string | Date): number[] {
  return indianDate(date) >= GST_2_0_DATE ? [...RATES_FROM_2_0] : [...RATES_BEFORE_2_0];
}

/** True if `ratePct` is a valid GST rate on `date` (e.g. 12% is invalid from 22 Sep 2025). */
export function isValidGstRate(ratePct: number, date: string | Date): boolean {
  return validGstRates(date).includes(ratePct);
}

/** True if a compensation-cess line is plausible on this date for this kind of goods. */
export function compensationCessAllowed(date: string | Date, goods: "tobacco_pan_masala" | "other" = "other"): boolean {
  const d = indianDate(date);
  return goods === "tobacco_pan_masala" ? d < CESS_END_DATE : d < GST_2_0_DATE;
}

export interface TaxSplit {
  type: "intra" | "inter";
  taxable_value: number;
  rate_pct: number;
  cgst: number;
  sgst: number;
  utgst: number;
  igst: number;
  total_tax: number;
}

/**
 * Round to paise, halves away from zero so credit notes mirror invoices.
 * Trimming to 15 significant digits first removes binary noise: 10.075 * 100 is 1007.4999999999999.
 */
function round2(n: number): number {
  const paise = Math.round(Number((Math.abs(n) * 100).toPrecision(15)));
  return (Math.sign(n) * paise) / 100 + 0; // + 0 turns -0 into 0
}

/**
 * Split GST for a line or invoice.
 * Intra-state when supplier state code equals place-of-supply code (and recipient is not SEZ):
 * CGST + SGST (or UTGST for codes 04/26/31/35/38). Otherwise IGST.
 * CGST and SGST are each computed at half the rate and rounded to paise on their own, so an
 * intra-state total can differ from the IGST on the same value by one paisa.
 */
export function splitGst(opts: {
  taxableValue: number;
  ratePct: number;
  supplierStateCode: string;
  placeOfSupplyCode: string;
  sezRecipient?: boolean;
}): TaxSplit {
  const sup = opts.supplierStateCode.padStart(2, "0");
  const pos = opts.placeOfSupplyCode.padStart(2, "0");
  const intra = sup === pos && !opts.sezRecipient;
  if (!intra) {
    const total = round2((opts.taxableValue * opts.ratePct) / 100);
    return { type: "inter", taxable_value: opts.taxableValue, rate_pct: opts.ratePct, cgst: 0, sgst: 0, utgst: 0, igst: total, total_tax: total };
  }
  const half = round2((opts.taxableValue * opts.ratePct) / 200);
  const ut = UTGST_STATE_CODES.includes(pos);
  return {
    type: "intra",
    taxable_value: opts.taxableValue,
    rate_pct: opts.ratePct,
    cgst: half,
    sgst: ut ? 0 : half,
    utgst: ut ? half : 0,
    igst: 0,
    total_tax: round2(half * 2),
  };
}

/** Value excluding GST from a tax-inclusive price. */
export function backCalculate(inclusivePrice: number, ratePct: number): number {
  return round2(inclusivePrice / (1 + ratePct / 100));
}

export interface ApparelRateResult {
  rate_pct: 5 | 18;
  taxable_value: number;
  /** True when the inclusive price falls in the circular band and the 18% policy default was applied. */
  band_default: boolean;
  note?: string;
}

/**
 * GST rate for apparel (ch. 61/62) and footwear (ch. 64) per piece/pair, GST 2.0:
 * value ≤ ₹2,500 → 5%, above → 18%.
 * For tax-inclusive prices of ₹2,625.01–₹2,950 the rate is circular; policy default is 18%.
 */
export function apparelGstRate(input: { valuePerPiece: number } | { inclusivePricePerPiece: number }): ApparelRateResult {
  if ("valuePerPiece" in input) {
    const r = input.valuePerPiece <= 2500 ? 5 : 18;
    return { rate_pct: r, taxable_value: input.valuePerPiece, band_default: false };
  }
  const p = input.inclusivePricePerPiece;
  if (p <= 2625) return { rate_pct: 5, taxable_value: backCalculate(p, 5), band_default: false };
  if (p > 2950) return { rate_pct: 18, taxable_value: backCalculate(p, 18), band_default: false };
  return {
    rate_pct: 18,
    taxable_value: backCalculate(p, 18),
    band_default: true,
    note: "Inclusive price ₹2,625.01–₹2,950: rate is circular; policy default 18%. A bill at 5% here should be flagged.",
  };
}

/** Intra-state if both GST state codes match. Handy before calling splitGst. */
export function isIntraState(supplierStateCode: string, placeOfSupplyCode: string): boolean {
  return supplierStateCode.padStart(2, "0") === placeOfSupplyCode.padStart(2, "0");
}

/** State id for a place-of-supply code, e.g. "27" → "state.MH". */
export { stateIdFromCode };
