import { getModule, getVertical } from "./data.js";
import { getState } from "./states.js";
import type { BusinessProfile, Conflict, ResolvedProfile } from "./types.js";

interface RoleDef {
  id: string;
  documents: string[];
}

const COMPOSITION = ["gstreg.composition_goods", "gstreg.composition_restaurant", "gstreg.composition_services"];
const GST_LINES = ["chg.cgst", "chg.sgst", "chg.utgst", "chg.igst"];
const AGRI = ["vert.agri_mandi_apmc", "vert.agro_processing", "vert.agri_inputs"];

/** Charges and documents implied by a role (mirrors 09_combination_engine conditional_rules). */
const ROLE_RULES: Record<string, { rule: string; charges?: string[]; documents?: string[]; taxes?: string[] }> = {
  "role.distributor": { rule: "rule.combo.distributor_pricing", charges: ["chg.scheme_discount", "chg.free_goods", "chg.cash_discount", "chg.rate_difference", "chg.turnover_discount"], documents: ["doc.credit_note", "doc.statement_of_account"] },
  "role.super_stockist": { rule: "rule.combo.distributor_pricing", charges: ["chg.scheme_discount", "chg.free_goods", "chg.cash_discount", "chg.rate_difference"], documents: ["doc.credit_note"] },
  "role.c_and_f_agent": { rule: "rule.combo.distributor_pricing", documents: ["doc.branch_transfer_invoice"] },
  "role.retailer": { rule: "rule.combo.retail_pricing", charges: ["chg.coupon_discount", "chg.loyalty_redemption", "chg.carry_bag", "chg.round_off"], documents: ["doc.pos_receipt", "doc.cash_memo"] },
  "role.commission_agent": { rule: "rule.combo.commission_agent", charges: ["chg.brokerage_commission", "chg.hamali_labour", "chg.weighment", "chg.packing_material", "chg.dharmada_charity"], documents: ["doc.mandi_sale_bill", "doc.mandi_purchase_form", "doc.sauda_patrak"], taxes: ["tax.state.mandi_fee", "tax.state.rural_development_fee"] },
  "role.job_worker": { rule: "rule.combo.job_worker", documents: ["doc.job_work_challan", "doc.service_invoice"] },
  "role.contractor": { rule: "rule.combo.contractor", charges: ["chg.retention_money", "chg.security_deposit_deduction", "chg.liquidated_damages", "chg.advance_adjusted"], documents: ["doc.running_account_bill", "doc.measurement_book", "doc.work_order"], taxes: ["tax.it.tds", "tax.cess.bocw"] },
  "role.sub_contractor": { rule: "rule.combo.contractor", charges: ["chg.retention_money", "chg.security_deposit_deduction"], documents: ["doc.running_account_bill"], taxes: ["tax.it.tds"] },
  "role.transporter": { rule: "rule.combo.transporter", documents: ["doc.lorry_receipt", "doc.consignment_note", "doc.freight_bill", "doc.pod"], taxes: ["tax.gst.rcm", "tax.it.tds"] },
  "role.ecommerce_seller": { rule: "rule.combo.ecommerce_seller", documents: ["doc.marketplace_settlement"], taxes: ["tax.gst.tcs_sec52", "tax.it.tds"] },
  "role.exporter": { rule: "rule.combo.exporter", documents: ["doc.export_invoice", "doc.shipping_bill", "doc.packing_list", "doc.ebrc", "doc.lut"] },
  "role.merchant_exporter": { rule: "rule.combo.exporter", documents: ["doc.export_invoice", "doc.shipping_bill", "doc.packing_list"] },
  "role.importer": { rule: "rule.combo.importer", documents: ["doc.bill_of_entry", "doc.commercial_invoice", "doc.delivery_order"], taxes: ["tax.customs.bcd", "tax.customs.sws", "tax.customs.igst_import"] },
  "role.govt_supplier": { rule: "rule.combo.govt_buyer", charges: ["chg.liquidated_damages", "chg.security_deposit_deduction"], documents: ["doc.gem_contract"], taxes: ["tax.gst.tds_sec51", "tax.it.tds"] },
};

function add(set: Set<string>, items: Iterable<string | undefined> | undefined) {
  if (!items) return;
  for (const i of items) if (i) set.add(i);
}

/**
 * Resolve a business profile into the documents, charges, fields, taxes, compliance items
 * and checks that apply, with state and scale overlays and hard conflicts.
 */
export function resolveProfile(profile: BusinessProfile): ResolvedProfile {
  const regs = profile.gst_registration ?? ["gstreg.regular"];
  const roles = profile.roles ?? [];
  const channels = profile.channels ?? [];
  const customers = profile.customer_types ?? [];
  const states = profile.states ?? [];
  const isComposition = regs.some((r) => COMPOSITION.includes(r));
  const isUnregistered = regs.includes("gstreg.unregistered");

  const documents = new Set<string>();
  const charges = new Set<string>();
  const fields = new Set<string>();
  const taxes = new Set<string>();
  const compliance = new Set<string>();
  const validation = new Set<string>();
  const forbidden = new Set<string>();
  const texts = new Set<string>();
  const notes: string[] = [];
  const conflicts: Conflict[] = [];

  // Layer 2: registration
  if (isComposition || isUnregistered) {
    add(forbidden, GST_LINES);
    documents.add(isComposition ? "doc.bill_of_supply" : "doc.cash_memo");
    if (isComposition) texts.add("composition taxable person, not eligible to collect tax on supplies");
    if (isUnregistered) add(documents, ["doc.estimate_kacha_bill", "doc.ledger_khata"]);
  } else {
    documents.add("doc.tax_invoice");
    add(taxes, ["tax.gst.cgst", "tax.gst.sgst", "tax.gst.igst"]);
    if (states.some((s) => getState(s)?.gst_tax_type === "UTGST")) taxes.add("tax.gst.utgst");
  }

  // Layer 3: roles
  const roleDefs = getModule<{ roles: RoleDef[] }>("business_profile").roles;
  for (const r of roles) {
    const def = roleDefs.find((d) => d.id === r);
    if (!def) {
      conflicts.push({ id: "rule.resolve.unknown_role", severity: "warn", message: `Unknown role ${r}` });
      continue;
    }
    add(documents, def.documents);
    const rr = ROLE_RULES[r];
    if (rr) {
      add(charges, rr.charges);
      add(documents, rr.documents);
      add(taxes, rr.taxes);
      validation.add(rr.rule);
    }
  }
  if (roles.includes("role.retailer") && roles.includes("role.wholesaler")) {
    validation.add("rule.combo.retail_plus_wholesale");
    notes.push("Retail + wholesale: two price levels for the same SKU are expected; do not flag B2B/B2C price variance.");
  }

  // Layer 4: verticals
  for (const vid of profile.verticals) {
    const v = getVertical(vid);
    for (const d of v.documents) documents.add(d.doc);
    for (const c of v.charge_elements) charges.add(c.id);
    add(charges, v.uses_universal_charges);
    for (const f of [...(v.header_fields ?? []), ...v.line_item_fields]) fields.add(f.id);
    for (const t of v.taxes) taxes.add(t.tax);
    for (const c of v.compliance) compliance.add(c.id);
    for (const r of v.validation_rules) validation.add(r.id);
    if (profile.scale && v.scale_variations[profile.scale]) notes.push(`${v.id} @ ${profile.scale}: ${JSON.stringify(v.scale_variations[profile.scale])}`);
    for (const r of roles) {
      const rv = v.role_variations?.[r];
      if (rv) notes.push(`${v.id} as ${r}: ${typeof rv === "string" ? rv : JSON.stringify(rv)}`);
    }
  }

  // Layer 5: channels & customers
  const exports = channels.includes("chan.export") || customers.includes("cust.export_overseas");
  if (exports) {
    add(documents, ["doc.export_invoice", "doc.shipping_bill", "doc.packing_list"]);
    texts.add("Supply meant for export under LUT without payment of IGST (or with payment of IGST)");
  }
  if (customers.includes("cust.sez")) documents.add("doc.sez_invoice");
  if (customers.includes("cust.govt") || channels.includes("chan.b2g_tender") || channels.includes("chan.gem_portal")) {
    add(taxes, ["tax.gst.tds_sec51", "tax.it.tds"]);
    validation.add("rule.combo.govt_buyer");
  }
  if (channels.includes("chan.marketplace") || channels.includes("chan.quick_commerce")) add(taxes, ["tax.gst.tcs_sec52"]);

  // Layer 7: scale / turnover
  const aato = profile.aato_inr;
  const b2b = customers.length === 0 || customers.some((c) => ["cust.b2b_registered", "cust.sez", "cust.export_overseas", "cust.govt", "cust.deemed_export"].includes(c));
  if (aato !== undefined && !isComposition && !isUnregistered) {
    if (aato > 5_00_00_000 && b2b) {
      documents.add("doc.e_invoice_irn");
      validation.add("rule.combo.einvoice");
      notes.push("AATO > ₹5 cr: e-invoice (IRN) for B2B/exports/SEZ; HSN at 6 digits.");
    } else {
      documents.delete("doc.e_invoice_irn");
      notes.push("AATO ≤ ₹5 cr: HSN at 4 digits (B2B mandatory); no e-invoice.");
    }
    if (aato >= 10_00_00_000) notes.push("AATO ≥ ₹10 cr: report e-invoices within 30 days.");
    if (aato > 500_00_00_000 && customers.includes("cust.b2c_consumer")) notes.push("AATO > ₹500 cr: dynamic QR on B2C invoices.");
  }

  // Hard conflicts
  if (isComposition && (exports || customers.includes("cust.sez"))) {
    conflicts.push({ id: "rule.combo.composition_inter_state", severity: "error", message: "Composition taxpayers cannot make inter-state supplies, exports or SEZ supplies." });
  }
  if (isComposition && roles.includes("role.manufacturer") && profile.verticals.includes("vert.tobacco_pan_masala")) {
    conflicts.push({ id: "rule.combo.composition_barred_goods", severity: "error", message: "Manufacturers of pan masala/tobacco cannot opt for composition." });
  }
  if (isUnregistered && (exports || customers.includes("cust.sez"))) {
    conflicts.push({ id: "rule.combo.unregistered_inter_state_goods", severity: "warn", message: "Exports / SEZ supplies normally require GST registration." });
  }
  if (roles.includes("role.distributor") && roles.includes("role.retailer") && profile.verticals.includes("vert.pharma_medical_distribution")) {
    conflicts.push({ id: "rule.combo.pharma_licence_mismatch", severity: "warn", message: "Separate wholesale (20B/21B) and retail (20/21) drug licences needed; print the matching licence." });
  }
  const outsideGst = profile.verticals.filter((v) => v === "vert.liquor_alcobev" || v === "vert.petroleum_fuel_gas");
  if (outsideGst.length && profile.verticals.length > outsideGst.length) {
    validation.add("rule.combo.outside_gst_split");
    notes.push("Liquor / petrol / diesel are outside GST: bill them separately from GST goods (VAT/excise bill).");
  }
  if (profile.verticals.includes("vert.food_beverage_restaurants") && profile.verticals.includes("vert.hotels_hospitality")) {
    notes.push("Restaurant inside a hotel with any room tariff > ₹7,500: restaurant service at 18% with ITC.");
  }
  if (profile.verticals.some((v) => v === "vert.textiles_apparel" || v === "vert.footwear_leather")) {
    validation.add("rule.combo.apparel_threshold");
    notes.push("Apparel/footwear: ≤ ₹2,500 per piece → 5%, above → 18%; inclusive prices ₹2,625.01–₹2,950 default to 18%.");
  }

  for (const c of forbidden) charges.delete(c);
  if (isComposition || isUnregistered) {
    // industry files list the tax invoice/e-invoice for regular suppliers; these businesses issue bills of supply / cash memos
    documents.delete("doc.tax_invoice");
    documents.delete("doc.e_invoice_irn");
    for (const t of ["tax.gst.cgst", "tax.gst.sgst", "tax.gst.utgst", "tax.gst.igst"]) taxes.delete(t);
  }

  // Layer 6: states
  const state_overlays: ResolvedProfile["state_overlays"] = {};
  for (const sid of states) {
    const st = getState(sid);
    if (!st) {
      conflicts.push({ id: "rule.resolve.unknown_state", severity: "warn", message: `Unknown state ${sid}` });
      continue;
    }
    const vertical_notes: Array<{ vertical: string; detail: unknown }> = [];
    for (const vid of profile.verticals) {
      for (const sv of getVertical(vid).state_variations) if (sv.state === st.id) vertical_notes.push({ vertical: vid, detail: sv });
    }
    state_overlays[st.id] = {
      name: st.name,
      gst_state_code: st.gst_state_code,
      gst_tax_type: st.gst_tax_type,
      languages: st.languages ?? [],
      eway_bill: st.eway_bill,
      apmc_mandi: profile.verticals.some((v) => AGRI.includes(v)) ? st["apmc_mandi"] : undefined,
      vertical_notes,
    };
  }

  // national tax checks always apply
  const tax = getModule<{ validation_rules: Array<{ id: string }> }>("tax_india");
  for (const r of tax.validation_rules) validation.add(r.id);

  return {
    profile,
    conflicts,
    documents: [...documents].sort(),
    forbidden_charges: [...forbidden].sort(),
    charges: [...charges].sort(),
    fields: [...fields].sort(),
    taxes: [...taxes].sort(),
    compliance: [...compliance].sort(),
    validation_rules: [...validation].sort(),
    required_texts: [...texts],
    notes,
    state_overlays,
  };
}

/** Ready-made profiles (village kirana, Surat textile trader, Punjab arhatiya…). */
export function listArchetypes(): Array<{ id: string; name: string; profile: BusinessProfile; what_their_bills_look_like: string }> {
  return getModule<{ archetypes: Array<{ id: string; name: string; profile: BusinessProfile; what_their_bills_look_like: string }> }>("combination_engine").archetypes;
}

/** Resolve one of the archetypes by id, optionally adding states / turnover. */
export function resolveArchetype(id: string, extra: Partial<BusinessProfile> = {}): ResolvedProfile {
  const a = listArchetypes().find((x) => x.id === id);
  if (!a) throw new Error(`Unknown archetype: ${id}`);
  return resolveProfile({ ...a.profile, ...extra });
}
