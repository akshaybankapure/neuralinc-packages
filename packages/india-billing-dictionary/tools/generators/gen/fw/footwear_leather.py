from footwear_leather_c import *
ROLES["retail_plus_wholesale_combo"] = ROLES.pop("role.retailer|role.wholesaler_combo")

def gst_split(taxable, rate, inter):
    if inter:
        return {"igst": r2(taxable * rate / 100)}
    h = r2(taxable * rate / 200)
    return {"cgst": h, "sgst": h}

EX = []
# 1. Agra manufacturer → MP retailer, size sets, inter-state
l1 = 100 * 640; l2 = 60 * 380
d1 = r2(l1 * 0.05); d2 = r2(l2 * 0.05)
n1 = l1 - d1; n2 = l2 - d2
pack = 8 * 60; frt = 1200
taxable = n1 + n2 + pack + frt
igst = r2(taxable * 0.05); tot = taxable + igst
EX.append({"title": "Agra leather shoe manufacturer to Indore retailer — size-set billing, inter-state",
 "scale": "scale.small", "state": "state.UP",
 "header": {"invoice_type": "tax_invoice", "invoice_no": "AF/26-27/1142", "date": "2026-11-18", "seller_gstin_state": "09 (UP)", "buyer_gstin_state": "23 (MP)", "place_of_supply": "Madhya Pradesh",
            "sale_basis": "per_set", "transporter_lr": "Agra–Indore Roadways GR 45821", "freight_terms": "paid_and_billed", "credit_days": 60, "e_way_bill": "required (value > 50,000)", "software": "Busy"},
 "lines": [
  {"article_no": "RC-3141 BLK", "footwear_type": "shoe", "upper_material": "leather", "construction": "cemented", "hsn": "6403", "size_run": "6-10", "size_ratio": "1-1-1-1-1", "pairs_per_set": 5, "sets": 20, "pairs": 100, "mrp_per_pair": 1999, "rate_per_pair": 640, "gross": l1, "discount_pct": 5, "discount": d1, "net": n1, "taxable_value_per_pair": r2(n1 / 100), "gst_rate": 5},
  {"article_no": "LS-208 TAN", "footwear_type": "sandal", "upper_material": "synthetic_PU", "hsn": "6402", "size_run": "4-8", "size_ratio": "1-1-1-1-1", "pairs_per_set": 5, "sets": 12, "pairs": 60, "mrp_per_pair": 1199, "rate_per_pair": 380, "gross": l2, "discount_pct": 5, "discount": d2, "net": n2, "taxable_value_per_pair": r2(n2 / 60), "gst_rate": 5},
  {"charge": "chg.footwear_leather.carton_packing_charge", "desc": "8 master cartons @ 60", "amount": pack, "gst_rate": 5},
  {"charge": "chg.freight_outward", "desc": "Freight to Indore (part of supply)", "amount": frt, "gst_rate": 5}],
 "totals": {"gross": l1 + l2, "trade_discount": d1 + d2, "taxable_value": taxable, "igst_5": igst, "round_off": 0.0, "invoice_total": tot,
            "check": "per-pair value after discount + apportioned packing/freight ≈ 616.6 and 366.1 → 5%"},
 "notes": "Same RC-3141 retails at MRP 1,999 → also 5% at retail. Buyer (retailer) not an MSE beneficiary vs seller? Seller is Udyam micro manufacturer → 60-day credit exceeds 45-day limit; interest exposure for buyer."})

# 2. Chennai showroom B2C POS, MRP inclusive, mixed rates
items = [("Sports shoe SPX-90", "6404", 1, 3499, 10), ("Formal shoe Derby-12", "6403", 1, 1999, 0), ("Socks 3-pack", "6115", 1, 399, 0), ("Shoe polish 40 g", "3405", 1, 120, 0)]
lines = []; T = {}
for name, hsn, q, mrp, disc in items:
    price = r2(mrp * (1 - disc / 100))
    if hsn == "3405": rate = 18
    elif price / 1.05 <= 2500: rate = 5
    else: rate = 18
    tv = r2(price / (1 + rate / 100)); g = r2(price - tv)
    cg = r2(g / 2); sg = r2(g - cg)
    lines.append({"item": name, "hsn": hsn, "qty": q, "mrp": mrp, "discount_pct": disc, "selling_price_incl": price, "gst_rate": rate, "taxable_value": tv, "cgst": cg, "sgst": sg})
    T.setdefault(rate, [0, 0, 0]); T[rate][0] += tv; T[rate][1] += cg; T[rate][2] += sg
total_incl = sum(l["selling_price_incl"] for l in lines)
EX.append({"title": "Chennai branded showroom POS bill — MRP inclusive, 5% and 18% pairs on one bill",
 "scale": "scale.small", "state": "state.TN",
 "header": {"invoice_type": "tax_invoice", "invoice_no": "TNG/POS/26/08812", "date": "2026-12-05", "pricing_mode": "mrp_inclusive", "customer": "walk-in (B2C)", "payment": "card", "software": "POS (Ginesys-type) + Tally"},
 "lines": lines,
 "totals": {"tax_summary": {f"{k}%": {"taxable": r2(v[0]), "cgst": r2(v[1]), "sgst": r2(v[2])} for k, v in T.items()}, "invoice_total_incl": r2(total_incl), "round_off": r2(r0(total_incl) - total_incl), "amount_paid": r0(total_incl)},
 "notes": "Sports shoe: 3,499 less 10% = 3,149.10 incl.; at 5% value 2,999.14 > 2,500 and at 18% value 2,668.73 > 2,500 → 18% consistent. Formal 1,999 → 5%. Polish 18% (verify). Socks pack Rs 399 → 5%."})

# 3. Kanpur tannery job work, intra UP
area = 4200; jw = area * 14; cetp = r2(area * 0.80); sp = r2(area * 1.50)
tx = jw + cetp + sp; cg = r2(tx * 0.025); tot3 = tx + 2 * cg; tds = r2(tx * 0.02)
EX.append({"title": "Kanpur (Jajmau) tannery job work — wet blue to finished buff leather, per sq ft",
 "scale": "scale.medium", "state": "state.UP",
 "header": {"invoice_type": "job_work_invoice", "invoice_no": "JT/JW/26-27/0317", "date": "2026-10-22", "principal": "Kanpur safety-shoe manufacturer (registered, private ltd)", "job_work_challan_ref": "PRN/JWC/26/221 dt 2026-09-10", "measurement_basis": "machine_measured", "cetp_member_id": "Jajmau CETP member", "software": "Tally Prime"},
 "lines": [
  {"desc": "Processing wet blue buff sides to finished (1.8–2.0 mm, black milled)", "hsn": "9988", "area_sqft": area, "rate_per_sqft": 14, "amount": jw, "gst_rate": 5},
  {"charge": "chg.footwear_leather.cetp_charge", "area_sqft": area, "rate_per_sqft": 0.80, "amount": cetp, "gst_rate": 5},
  {"charge": "chg.footwear_leather.special_finish_charge", "desc": "Special milling + wax finish", "area_sqft": area, "rate_per_sqft": 1.50, "amount": sp, "gst_rate": 5}],
 "totals": {"taxable_value": tx, "cgst_2_5": cg, "sgst_2_5": cg, "invoice_total": tot3, "tds_194C_by_principal_2pct": tds, "net_receivable": r2(tot3 - tds)},
 "notes": "TDS 194C (1961) / sec 393 table (2025 Act, verify sl. no.) 2% on value excluding GST (when GST shown separately). Leather returned under principal's challan; e-way bill for return movement if > 50,000 intra-UP limit (verify UP limit)."})

# 4. Kolhapuri artisan kacha bill
k = 3 * 650 + 1 * 350; kami = 100
EX.append({"title": "Kolhapur artisan stall — kacha parchi (unregistered)",
 "scale": "scale.nano", "state": "state.MH",
 "header": {"invoice_type": "kacha_estimate", "printed_heading": "पावती / Estimate", "seller": "Kolhapuri chappal karigar, Subhash Nagar", "gstin": "none (below threshold)", "payment": "UPI / cash"},
 "lines": [
  {"item": "Kolhapuri kapshi gents, veg-tan, size 9 in", "pairs": 3, "rate_per_pair": 650, "amount": 1950},
  {"item": "Kolhapuri kids, size 6 in", "pairs": 1, "rate_per_pair": 350, "amount": 350},
  {"charge": "chg.round_off", "desc": "कमी / kami (bargain)", "amount": -kami}],
 "totals": {"total": k - kami, "gst": 0},
 "notes": "No HSN/GST; handwritten 'jod' and 'kami'. Parser should classify as non-tax document; if buyer is a registered reseller, no ITC. GI authorised-user tag may be stamped."})

# 5. Ambur finished leather to Agra, inter-state
g = [("TR/A", 3000, 95), ("B", 1500, 80), ("C", 500, 62)]
sub = sum(a * r for _, a, r in g); cd = r2(sub * 0.02); fr = 3500
tx5 = sub - cd + fr; ig5 = r2(tx5 * 0.05); tot5 = tx5 + ig5
EX.append({"title": "Ambur tannery sells finished cow leather to Agra shoe unit — grade-wise per sq ft",
 "scale": "scale.medium", "state": "state.TN",
 "header": {"invoice_type": "tax_invoice", "invoice_no": "AMB/26-27/2210", "date": "2026-09-30", "place_of_supply": "Uttar Pradesh", "sale_basis": "per_sq_ft", "measurement_basis": "machine_measured", "selection_report_ref": "SEL-2210", "e_invoice": "IRN generated (AATO > 5 cr)", "e_way_bill": "required", "software": "SAP B1"},
 "lines": [{"article": "Cow finished, 1.4–1.6 mm, black full grain", "hsn": "4107", "grade": gname, "area_sqft": a, "rate_per_sqft": r, "amount": a * r, "gst_rate": 5} for gname, a, r in g] +
          [{"charge": "chg.cash_discount", "desc": "2% cash discount (pre-agreed, on invoice)", "amount": -cd}, {"charge": "chg.freight_outward", "amount": fr, "gst_rate": 5}],
 "totals": {"subtotal": sub, "taxable_value": tx5, "igst_5": ig5, "invoice_total": tot5},
 "notes": "Leather 5% — verify post-GST-2.0 rate. Later measurement shortage claim (buyer measured 4,930 sq ft vs 5,000; tolerance 1% = 50 sq ft) → shortage 20 sq ft credited by credit note at grade rates."})

# 6. Luxury handbag with TCS, Mumbai
price6 = 1180000; tv6 = r2(price6 / 1.18); g6 = r2(price6 - tv6); tcs6 = r2(price6 * 0.01)
EX.append({"title": "Mumbai luxury boutique — leather handbag above Rs 10 lakh with 1% TCS",
 "scale": "scale.enterprise_listed", "state": "state.MH",
 "header": {"invoice_type": "tax_invoice", "invoice_no": "LUX/BOM/26/0045", "date": "2026-12-12", "buyer_pan": "captured", "pricing_mode": "mrp_inclusive", "software": "SAP S/4 + POS"},
 "lines": [{"item": "Leather handbag (calf, exotic-embossed)", "hsn": "4202", "qty": 1, "price_incl": price6, "gst_rate": 18, "taxable_value": tv6, "cgst": r2(g6 / 2), "sgst": r2(g6 - r2(g6 / 2))}],
 "totals": {"price_incl_gst": price6, "tcs_1pct": tcs6, "amount_collected": price6 + tcs6},
 "notes": "TCS under 206C(1F) / 2025 Act sec 394 (verify base — computed here on GST-inclusive sale value, which is common for motor-vehicle TCS). Handbag rate 18% — verify GST 2.0 entry. Payment must be non-cash (≥ 2 lakh)."})

# 7. Composition dealer bill of supply
q = [("Hawai slipper assorted", 24, 85), ("School shoe black", 6, 349)]
bt = sum(a * b for _, a, b in q)
EX.append({"title": "Kozhikode-sourced chappal shop under composition — bill of supply (village bazaar, Bihar)",
 "scale": "scale.micro", "state": "state.BR",
 "header": {"invoice_type": "bill_of_supply", "legend": "composition taxable person, not eligible to collect tax on supplies", "gstin_type": "composition_goods", "software": "Vyapar"},
 "lines": [{"item": n, "hsn": "6402", "pairs": a, "rate_per_pair": b, "amount": a * b} for n, a, b in q],
 "totals": {"total": bt, "tax_shown": 0, "composition_tax_paid_by_dealer_1pct_quarterly": r2(bt * 0.01)},
 "notes": "Dealer pays 1% (0.5 CGST + 0.5 SGST) from own pocket on turnover via CMP-08; customer bill shows no tax."})

EDGE = [
 "Rs 2,500 test is per pair on transaction value after discount, not on MRP and not per set/carton — a set of 5 pairs billed at Rs 3,200 is Rs 640/pair (5%).",
 "MRP-inclusive dead band (Rs 2,625.01–2,950 incl. per pair): the rate is circular. Policy (decided 2026-12-16): default to 18%. A bill at 5% in this band is flagged.",
 "Same article: wholesale invoice 5% (value Rs 1,800) and retail B2C invoice 18% (selling price Rs 3,499 incl.) — not an error.",
 "EOSS discount can move a pair from 18% to 5%; post-sale discounts by credit note do not change the rate charged on the original invoice.",
 "BOGO: apportion price across both pairs; billing one pair at full price and one at zero inflates the first pair's value above Rs 2,500.",
 "Marketplace-funded discount (not on seller invoice) does not reduce taxable value; seller-funded discount on the invoice does.",
 "Accessories (polish, socks, laces, bags) sold together are not a composite supply — each line at its own rate.",
 "Leather measured wet vs dry, or by different machines, differs 1–3%; shortage claims settled by credit note within tolerance rules.",
 "Raw hides bought from unregistered butchers/collectors: no RCM; tannery records URD purchase bill; cash payment limits apply.",
 "Job worker retains leather scrap/katran — may be considered additional consideration; raw-material shortfall beyond agreed yield billed to job worker as deemed supply.",
 "Uppers sent to another state for fabrication need e-way bill irrespective of value (verify); return not made in 1 year → principal's deemed supply on original date.",
 "Warranty replacement pair goes on delivery challan, not a fresh invoice; replacement from retailer's own stock needs CN/DN alignment with brand.",
 "'Genuine croc/snake leather' on an invoice is a compliance red flag (Wildlife Protection Act) — likely embossed cow; classify by actual material.",
 "Kolhapuri/mojari/jutti may be claimed as handicraft (5%) — but footwear rule (5% ≤ 2,500 / 18% above) usually applies; luxury handmade juttis above Rs 2,500 → 18%.",
 "Safety shoes to a PSU: GST TDS 2% deducted if contract > Rs 2.5 lakh; plus income-tax TDS 194Q if buyer turnover > 10 cr and purchases > 50 L.",
 "Luxury TCS applies only when the notified item's sale value exceeds Rs 10 lakh — a pair of shoes at Rs 12 lakh triggers it; an order of 10 shoes at Rs 1.5 lakh each — per-item vs per-transaction reading — verify.",
 "Composition dealers cannot make inter-state outward supplies — an Agra composition fabricator invoicing an MP buyer is non-compliant.",
 "GST 2.0 transition (22 Sep 2025): stock with old MRP sold after rate cut — retailers re-stickered or sold at old MRP; credit notes for rate difference to distributors common.",
]

data = {
 "id": "vert.footwear_leather",
 "name": "Footwear, leather and leather goods",
 "sector": "mixed",
 "summary": "Covers raw hides & skins trade, tanneries and tannery job work (per piece / per sq ft with grade selection, CETP recovery), footwear manufacturing and fabrication job work (per pair labour), wholesale size-set/carton billing from Agra, Delhi, Kanpur, Kolkata, Chennai/Ambur, Kozhikode, Jalandhar and Bahadurgarh clusters, brand distribution off MRP, showroom POS billing with the Rs 2,500 per-pair 5%/18% rule, ethnic handmade footwear (Kolhapuri GI, mojari, Punjabi jutti), leather goods (bags, belts, wallets) incl. luxury TCS, cobbler/repair services and marketplace sellers — from kacha parchis to SAP-run listed brands.",
 "subsegments": SUBSEGMENTS,
 "typical_roles": ["role.manufacturer", "role.brand_owner", "role.contract_manufacturer", "role.job_worker", "role.c_and_f_agent", "role.super_stockist", "role.distributor", "role.wholesaler", "role.retailer", "role.franchisee", "role.ecommerce_seller", "role.d2c_brand", "role.exporter", "role.trader_stockist", "role.commission_agent", "role.repairer"],
 "typical_channels": ["chan.walk_in_counter", "chan.b2c_retail", "chan.b2b_credit", "chan.b2b_cash", "chan.general_trade", "chan.modern_trade", "chan.dealer_network", "chan.marketplace", "chan.d2c_website", "chan.van_sales", "chan.export", "chan.exhibition_fair", "chan.gem_portal", "chan.institutional", "chan.branch_transfer", "chan.csd_canteen"],
 "hsn_sac": HSN,
 "billing_models": ["bm.per_piece", "bm.mrp_based", "bm.area_based", "bm.weight_based", "bm.job_work_conversion", "bm.commission", "bm.consignment_sale", "bm.contract_rate"],
 "header_fields": HEADER,
 "line_item_fields": LINES,
 "charge_elements": CHARGES,
 "uses_universal_charges": UNIVERSAL,
 "computation_order": COMP_ORDER,
 "documents": DOCS,
 "taxes": TAXES,
 "compliance": COMPLIANCE,
 "scale_variations": SCALES,
 "role_variations": ROLES,
 "state_variations": STATES,
 "regional_terms": REG_TERMS,
 "detection_signals": DETECT,
 "validation_rules": VALID,
 "example_invoices": EX,
 "edge_cases": EDGE,
 "related_verticals": ["vert.textiles_apparel", "vert.ecommerce_marketplace_seller", "vert.manufacturing_job_work", "vert.chemicals_plastics_packaging", "vert.import_export_trade", "vert.optical_watches_accessories", "vert.kirana_general_retail", "vert.repair_maintenance_amc", "vert.government_supply_b2g", "vert.dairy_poultry_fisheries_meat"],
 "sources_to_verify": [
  "CBIC rate notifications under GST 2.0 (effective 22 Sep 2025) — footwear ch 64 Rs 2,500 per pair entry; ch 41 leather; 4202/4203 leather goods; 6406 parts",
  "Notification 11/2017-CTR (as amended) — job work entry for hides, skins and leather; footwear job work entry",
  "CBDT notification of luxury goods for TCS 206C(1F) (22 Apr 2025) and Income-tax Act 2025 section 394 table",
  "BIS Footwear Quality Control Orders (leather and other materials) — current dates, MSME extensions",
  "Legal Metrology (Packaged Commodities) Rules 2011 as amended — footwear declarations",
  "Customs tariff ch 41/64 — BCD, export duty on raw hides/skins and semi-finished leather (Budget 2025-26/2026-27)",
  "GI Registry — Kolhapuri chappal (application and authorised users)",
  "State APMC notifications covering hides and skins (market fee)",
  "Rule 138 CGST Rules — e-way bill for job work movements",
  "CBIC circular on warranty replacements (GST on replacement parts/goods)"
 ],
}
import sys
sys.exit(write(data, "footwear_leather"))
