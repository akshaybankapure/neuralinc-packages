import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[4] / "tools/generators/gen/cem"))
from cemlib import *
from cem_a import META, SUBSEGMENTS, HSN, HEADER_FIELDS, LINE_FIELDS
from cem_b import CH
from cem_c import UNIVERSAL, COMPUTATION, DOCUMENTS, TAXES, COMPLIANCE, SCALES, ROLES, STATES, TERMS, DETECTION, RULES
V = "cement_building_materials"
P = f"chg.{V}."

def r2(x): return round(x + 1e-9, 2)
def line(desc, qty, unit, rate, hsn_, gst, charge, **kw):
    d = {"desc": desc, "qty": qty, "unit": unit, "rate": rate, "amount": r2(qty * rate), "hsn": hsn_, "gst_pct": gst, "charge": charge}
    d.update(kw); return d
def totals(lines, inter=False, extra=None):
    by = {}
    for l in lines:
        if l.get("gst_pct") is None: continue
        by.setdefault(l["gst_pct"], 0.0); by[l["gst_pct"]] += l["amount"]
    t = {"taxable_by_rate": {str(k): r2(v) for k, v in by.items()}}
    taxable = r2(sum(by.values())); tax_total = 0.0
    if inter:
        ig = r2(sum(r2(v * k / 100) for k, v in by.items())); t["igst"] = ig; tax_total = ig
    else:
        c = r2(sum(r2(v * k / 200) for k, v in by.items())); t["cgst"] = c; t["sgst"] = c; tax_total = 2 * c
    gross = r2(taxable + tax_total); gt = round(gross)
    t.update({"taxable_value": taxable, "total_gst": r2(tax_total), "gross": gross, "round_off": r2(gt - gross), "grand_total": float(gt)})
    if extra: t.update(extra)
    return t

EX = []
# 1 enterprise company -> dealer, FOR destination, MH intra
l1 = [line("PPC 50 kg HDPE bags — FOR destination billing price", 500, "BAG", 268.00, "252329", 18, P + "cement_basic_value", mt=25.0),
      line("Less: on-invoice discount (OID) ₹6/bag", 500, "BAG", -6.00, "252329", 18, P + "on_invoice_discount")]
t1 = totals(l1)
cd = 500 * 5.0; ti = 500 * 7.0
EX.append({"title": "Listed cement major → company dealer, one 25 MT truck, FOR destination (Maharashtra, intra-state)", "scale": "scale.enterprise_listed", "state": "state.MH",
 "header": {"doc": "doc.tax_invoice", "irn": "present (AATO > ₹5 cr)", "supplier": "Cement Ltd — CFA depot Chakan, Pune (MH GSTIN 27…)", "buyer": "Shree Balaji Traders, Baramati (dealer, GSTIN 27…)",
            "price_basis": "for_destination", "dispatch_point": "CFA depot Chakan", "vehicle_number": "MH42AQ7781", "truck_capacity_class": "14_wheeler_25MT", "lr_number": "LR 88213", "eway_bill_number": "391204556712", "distance_km": 105, "ewb_validity_days": 1, "packing_week": "WK 48/2026", "delivery_order_no": "DO 7100452291"},
 "lines": l1, "totals": t1,
 "post_supply": {"cash_discount_cn_commercial": {"basis": "paid within 7 days @ ₹5/bag", "amount": cd, "gst": "commercial CN, no GST reduction"},
                 "monthly_target_incentive_cn": {"basis": "₹7/bag on achieving Dec target", "amount": ti, "gst": "commercial CN"},
                 "dealer_landed_rate_per_bag_incl_gst": r2((t1["grand_total"] - cd - ti) / 500), "embedded_freight_info": "₹380/MT (informational, already inside FOR price)"},
 "notes": "500 bags × 50 kg = 25.000 MT. Freight to Baramati is embedded in the FOR billing price — not added. Dealer's landed rate after CNs ≈ ₹297/bag incl. GST vs his selling price ₹330–345 incl. GST."})
# 2 small dealer -> house owner, UP, mixed rates, GST-inclusive back-calc
cem_rate = r2(390 / 1.18)
l2 = [line("OPC 53 cement 50 kg (quoted ₹390/bag incl. GST; back-calculated)", 200, "BAG", cem_rate, "252329", 18, P + "cement_basic_value"),
      line("Gaadi bhada (cartage) — 1 trip 6-wheeler, cement", 1, "TRIP", 1200.00, "252329", 18, P + "secondary_freight"),
      line("Utrai (unloading) ₹5/bag", 200, "BAG", 5.00, "252329", 18, P + "unloading_utrai"),
      line("Morang (coarse sand), delivered, royalty-paid (MM-11 attached)", 300, "CFT", 55.00, "2505", 5, P + "sand_value")]
t2 = totals(l2)
EX.append({"title": "Small cement dealer → individual house owner, cement + morang, GST-inclusive quote back-calculated (Lucknow, UP)", "scale": "scale.small", "state": "state.UP",
 "header": {"doc": "doc.tax_invoice", "buyer": "Individual (B2C, unregistered), Gomti Nagar site", "price_basis": "delivered", "vehicle_number": "UP32HN4471", "eway_bill_number": "required — value > ₹50,000 (check UP intra-state limit)", "mineral_transit_pass_no": "e-MM11 of quarry lessee for 300 cft morang"},
 "lines": l2, "totals": t2,
 "notes": f"₹390 / 1.18 = ₹{cem_rate}/bag. Cartage and unloading are for the cement delivery → composite with cement at 18%. Sand is delivered all-in at 5%. A mixed truck of cement + sand would raise mixed vs composite supply questions — here sand came separately from the yard."})
# 3 nano kacha MH
l3 = [{"desc": "Reti (sand) 1 brass", "qty": 1, "unit": "brass", "rate": 7000, "amount": 7000, "charge": P + "sand_value"},
      {"desc": "Khadi 20 mm 1 brass", "qty": 1, "unit": "brass", "rate": 3600, "amount": 3600, "charge": P + "aggregate_value"},
      {"desc": "Cement 10 bori", "qty": 10, "unit": "bag", "rate": 370, "amount": 3700, "charge": P + "cement_basic_value"},
      {"desc": "Tractor bhada 2 khep", "qty": 2, "unit": "trip", "rate": 350, "amount": 700, "charge": P + "secondary_freight"},
      {"desc": "Utrai", "qty": 1, "unit": "lot", "rate": 300, "amount": 300, "charge": P + "unloading_utrai"}]
tot3 = sum(x["amount"] for x in l3)
EX.append({"title": "Village building-material yard, handwritten chitthi (kacha) — Satara district, Maharashtra", "scale": "scale.nano", "state": "state.MH",
 "header": {"doc": "doc.estimate_kacha_bill", "gstin": None, "buyer": "Patil (mistri for a house extension)", "language": "Marathi/Hinglish mixed"},
 "lines": l3, "totals": {"total": tot3, "jama_received": 10000, "baaki_due": tot3 - 10000, "gst": "none (unregistered)"},
 "notes": "Rates are all-in; no royalty pass handed over for sand (risk of seizure if checked). Typical OCR text: 'reti 1 bras 7000 / khadi 1 bras 3600 / siment 10×370 3700 / bhade 700 / utrai 300 / ekun 15300 / jama 10000 / baki 5300'."})
# 4 Karnataka crusher per ton
l4 = [line("M-sand (VSI), delivered ≤20 km — weighbridge net", 30.0, "MTS", 950.00, "2517", 5, P + "sand_value"),
      line("P-sand (plaster), delivered", 10.0, "MTS", 1150.00, "2517", 5, P + "sand_value"),
      line("20 mm jelly, delivered", 15.5, "MTS", 850.00, "2517", 5, P + "aggregate_value")]
t4 = totals(l4)
EX.append({"title": "Stone crusher / M-sand plant → builder, per ton off weighbridge, 3 trips with MDP (Bengaluru Rural, Karnataka)", "scale": "scale.small", "state": "state.KA",
 "header": {"doc": "doc.tax_invoice", "price_basis": "delivered", "weighbridge_slip_no": "WB 5521/5522/5523", "mineral_transit_pass_no": "MDP per trip (3)", "trip_count": 3, "vehicles": ["KA43A1180 (tipper)", "KA43A1181", "KA43A1180"]},
 "lines": l4, "totals": t4,
 "notes": "Royalty on boulders is embedded in the crusher's rate (crusher holds lease or bought boulders on royalty pass). M-sand classified under 2517 here (verify). Transport by crusher's own tippers → composite at 5%."})
# 5 RMC Hyderabad
cum = 6 * 6 + 4
pump = max(cum * 300, 15000)
l5 = [line("RMC M25 (OPC + fly ash, 20 mm, slump 120) — 7 TMs", cum, "CBM", 5200.00, "382450", 18, P + "rmc_concrete_value"),
      line("Boom pump: max(40 × ₹300, min ₹15,000)", 1, "POUR", float(pump), "382450", 18, P + "rmc_pump_charges"),
      line("Waterproofing admixture @ ₹150/cum", cum, "CBM", 150.00, "382450", 18, P + "rmc_admixture_extra"),
      line("Waiting charges beyond free time (2.5 h × ₹800)", 2.5, "HRS", 800.00, "382450", 18, P + "rmc_waiting_charges"),
      line("Short load: last TM 4 cum vs min 6 cum (2 × ₹1,000)", 2, "CBM", 1000.00, "382450", 18, P + "rmc_short_load")]
t5 = totals(l5)
EX.append({"title": "RMC plant → builder, single slab pour with pump, waiting and short-load (Hyderabad, Telangana)", "scale": "scale.medium", "state": "state.TS",
 "header": {"doc": "doc.tax_invoice", "irn": "present", "project_name": "G+5 residential, Kompally", "delivery_tickets": ["DT-4411..DT-4417"], "pump_type": "boom_pump"},
 "lines": l5, "totals": t5,
 "memo": {"tds_194Q_by_buyer": "0.1% only if buyer turnover > ₹10 cr and FY purchases from this supplier > ₹50 L (2025 Act sec 393) — not on invoice"},
 "notes": f"Pump at ₹300 × {cum} = ₹{cum*300:,} is below the ₹15,000 minimum → minimum applies. All lines 18% as one composite supply of RMC."})
# 6 non-trade bulk inter-state with GST TDS
wts = [31.15, 30.90, 31.40]; mt = r2(sum(wts))
l6 = [line("OPC 53 bulk (bulker), FOR site — weighbridge net 31.15 + 30.90 + 31.40 MT", mt, "MTS", 5350.00, "252329", 18, P + "cement_basic_value"),
      line("Bulker detention beyond 2 free hours (3 h × ₹500)", 3, "HRS", 500.00, "252329", 18, P + "site_detention")]
t6 = totals(l6, inter=True)
gtds = r2(t6["taxable_value"] * 0.02)
t6["gst_tds_2pct_memo"] = gtds; t6["net_receivable_after_gst_tds"] = r2(t6["grand_total"] - gtds)
EX.append({"title": "Non-trade bulk cement, Gujarat plant → State PSU road project in Rajasthan (IGST, GST TDS 2%)", "scale": "scale.large", "state": "state.GJ",
 "header": {"doc": "doc.tax_invoice", "irn": "present", "trade_channel": "government", "price_basis": "for_site", "po_reference": "Rate contract RC/2026-27/014 with monthly price variation", "place_of_supply": "state.RJ", "vehicles": 3, "eway_bills": 3},
 "lines": l6, "totals": t6,
 "notes": "One invoice per bulker is the usual practice; consolidated here for illustration (three EWBs still needed). GST TDS 2% on taxable value (IGST) deducted by the PSU at payment; 194Q may also apply (verify PSU turnover). Price-variation DN/CN raised monthly under the contract."})
# 7 scheme CNs
qps = 4200 * 7.0
pp_tax = 600 * 10.0
EX.append({"title": "Month-end scheme settlement: target incentive (commercial CN) + price protection (GST CN) — dealer in Madhya Pradesh", "scale": "scale.enterprise_listed", "state": "state.MP",
 "header": {"doc": "doc.credit_note", "scheme_period": "Nov-2026", "dealer_code": "D-401188"},
 "lines": [{"desc": "Target incentive: 4,200 bags lifted ≥ target 4,000 → ₹7/bag", "qty": 4200, "unit": "BAG", "rate": 7.0, "amount": qps, "charge": P + "monthly_target_incentive", "gst_pct": None, "note": "commercial CN — no GST adjustment"},
           {"desc": "Price protection on 600 bags in dealer stock: rate cut ₹10/bag", "qty": 600, "unit": "BAG", "rate": 10.0, "amount": pp_tax, "charge": P + "price_difference_cn", "gst_pct": 18, "note": "sec 34 CN linked to Nov invoices"}],
 "totals": {"commercial_cn": qps, "gst_cn_taxable": pp_tax, "cgst_reversed": r2(pp_tax * 0.09), "sgst_reversed": r2(pp_tax * 0.09), "gst_cn_total": r2(pp_tax * 1.18), "total_credit_to_dealer": r2(qps + pp_tax * 1.18)},
 "notes": "Dealer must reverse ITC of ₹1,080 for the GST CN; the commercial CN leaves ITC untouched. CN count/value must reconcile with company's dealer statement of account."})

EDGE = [
 "GST-inclusive per-bag quotes ('₹390 with bill') — back-calculation creates paise differences; reconcile with round-off, not by changing the rate.",
 "Cement invoices after 22 Sep 2025 still showing 28% (old ERP masters) — error; CNs for price drops on pre-22 Sep stock must use the rate of the original invoice (28%).",
 "Mixed truck of cement (18%) and sand (5%) with one freight line: freight follows the principal supply; if no principal is identifiable, mixed supply rules may push the whole bundle to 18% — split lines and apportion freight by value/weight.",
 "FOR destination price with embedded freight — never treat the 'freight included' note as an extra charge; but if the dealer collects from depot he may claim a freight CN (commercial).",
 "Ex-depot sale where buyer's truck is a GTA: buyer (registered) may owe GST under RCM on freight; seller's invoice shows no freight.",
 "Target/QPS/festive CNs issued without GST (commercial) vs with GST — dealer ITC reversal depends on which; mismatched treatment between company and dealer is the #1 reconciliation gap.",
 "Price protection on dealer stock when prices fall: CN against invoices already sold onward — value of supply to dealer reduced, but dealer's onward invoice unchanged.",
 "'Bajri' = sand in Rajasthan, gravel in Punjab/HP/J&K; 'metal' = aggregate in Kerala; 'chips' = aggregate in east — classification must use state context.",
 "Brass vs cft vs ton vs 'unit' for sand — a quote '₹6,500' may be per brass (MH), per unit (TN) or per trip (UP) — need unit or truck type to normalise.",
 "Sand bought without royalty pass (cheaper) — invoice may exist but e-TP absent; government contractors face royalty deduction on RA bills and seizure risk.",
 "Bags torn in transit: free replacement (no CN) vs financial CN vs transporter claim — three different accounting outcomes for the same event.",
 "Set/hardened cement returned after monsoon — return CN with GST only if goods actually returned; write-off requires ITC reversal.",
 "Overloaded truck fined: dealer demanded 700 bags in a 25 MT truck — fine recovery is not consideration; e-way bill quantity must still match actual.",
 "Rake-point dispatch: supplier's GSTIN is the plant/depot state, but dispatch-from address is the rake point — EWB 'dispatch from' differs from supplier address; if rake point is in another state, inter-state movement from rake point may require a depot GSTIN.",
 "RMC short-load and waiting charges billed in a later supplementary invoice/DN — still 18%, linked to original delivery tickets.",
 "RMC buyers sometimes deduct 194C (works) instead of 194Q (goods) — TDS mismatch in Form 26AS/AIS; RMC supply with placing/laying may be argued as works contract (verify).",
 "Brick kilns: clay-brick rate regime (special scheme) uncertain after GST 2.0 — capture the rate as printed and flag 'verify' rather than computing.",
 "A composition sub-dealer may buy inter-state but cannot sell inter-state; his bill of supply shows no GST and his buyer gets no ITC.",
 "Dealer's sale to a sub-dealer in another state at 'dealer price' with freight — IGST; if dealer is composition this is not allowed at all.",
 "Monthly price circular raises rate mid-month — orders booked but dispatched after the change get the new rate; disputes resolved via DN/CN.",
 "Empty bag sale by contractor/dealer is a separate taxable supply (scrap sacks), not a reduction of cement cost.",
]

RELATED = ["vert.steel_metals_scrap", "vert.hardware_paints_sanitary_tiles_plywood", "vert.construction_contracting_real_estate", "vert.mining_coal_minerals",
           "vert.road_transport_gta", "vert.rail_freight_multimodal", "vert.equipment_rental_hire", "vert.government_supply_b2g", "vert.warehousing_cold_storage_3pl"]

SOURCES = [
 "CBIC GST rate notifications effective 22 Sep 2025 (GST 2.0) — schedule entries for 2523 (cement 18%), 2505/2517/2516/2520/2522/2621, 6904/6815/6810, 3824 50",
 "CBIC notification(s) for brick-kiln special scheme (from 1 Apr 2022) and its status after GST 2.0",
 "GST Council 56th meeting press release (Sep 2025) — cement 28% → 18%, rough marble/granite blocks and sand-lime bricks to 5%",
 "Sec 15(3) CGST Act and CBIC circulars on post-supply discounts / secondary discounts by credit note",
 "CBIC circular on mixed vs composite supply (freight by supplier) and on GTA (5%/18% option, RCM)",
 "Cement (Quality Control) Order — BIS (product list and dates)",
 "Legal Metrology (Packaged Commodities) Rules — declarations on cement bags",
 "State minor mineral concession rules & royalty schedules: Maharashtra, Karnataka, Tamil Nadu, Telangana, Andhra Pradesh, Uttar Pradesh, Rajasthan, Madhya Pradesh, Bihar, Jharkhand, West Bengal, Punjab, Haryana",
 "State sand policies / portals (MH, TS, AP, TN, KA, PB, BR) — current rates and booking systems",
 "MoEFCC Sustainable Sand Mining Management Guidelines 2016 and Enforcement & Monitoring Guidelines for Sand Mining 2020; NGT monsoon-ban orders",
 "MoEFCC fly ash utilisation notification (current version)",
 "Maharashtra Mathadi, Hamal and Other Manual Workers Act 1969 — levy rates by board",
 "Kerala Headload Workers Act and rules",
 "IS 4926 (RMC), IS 456, IS 269 / 1489 / 455 / 16415 / 12330 / 8042 / 3466 (cement), IS 383 (aggregates), IS 2185 (blocks), IS 1077 (clay bricks), IS 12894 (fly ash bricks)",
 "Income-tax Act 2025 sec 393 table entries for 194Q/194C equivalents; sec 51 CGST (GST TDS)",
 "Supreme Court, Mineral Area Development Authority v. SAIL (2024) — royalty not a tax; subsequent GST position on royalty (RCM)",
]

data = dict(META)
data.update({
 "subsegments": SUBSEGMENTS,
 "typical_roles": ["role.manufacturer", "role.c_and_f_agent", "role.super_stockist", "role.dealer", "role.sub_dealer", "role.retailer", "role.trader_stockist",
                   "role.contractor", "role.transporter", "role.institutional_supplier", "role.govt_supplier", "role.job_worker"],
 "typical_channels": ["chan.dealer_network", "chan.b2b_credit", "chan.b2b_cash", "chan.walk_in_counter", "chan.institutional", "chan.b2g_tender", "chan.gem_portal", "chan.branch_transfer", "chan.tele_order", "chan.general_trade"],
 "hsn_sac": HSN,
 "billing_models": ["bm.per_piece", "bm.weight_based", "bm.volume_based", "bm.per_trip", "bm.per_km", "bm.contract_rate", "bm.mrp_based", "bm.time_based", "bm.running_account"],
 "header_fields": HEADER_FIELDS,
 "line_item_fields": LINE_FIELDS,
 "charge_elements": CH,
 "uses_universal_charges": UNIVERSAL,
 "computation_order": COMPUTATION,
 "documents": DOCUMENTS,
 "taxes": TAXES,
 "compliance": COMPLIANCE,
 "scale_variations": SCALES,
 "role_variations": ROLES,
 "state_variations": STATES,
 "regional_terms": TERMS,
 "detection_signals": DETECTION,
 "validation_rules": RULES,
 "example_invoices": EX,
 "edge_cases": EDGE,
 "related_verticals": RELATED,
 "sources_to_verify": SOURCES,
})
sys.exit(write(data, "cement_building_materials"))
