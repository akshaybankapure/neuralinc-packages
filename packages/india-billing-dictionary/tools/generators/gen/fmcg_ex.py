"""Example invoices for FMCG — arithmetic computed here."""
from decimal import Decimal as D, ROUND_HALF_UP

def r2(x): return float(D(str(x)).quantize(D("0.01"), ROUND_HALF_UP))
def r0(x): return float(D(str(x)).quantize(D("1"), ROUND_HALF_UP))


def gst_bill(lines, intra=True, cd_pct=0.0, extra=None):
    """lines: dict(desc,hsn,qty,rate,gst,sch_pct=0,td_pct=0,free=0,mrp=None,...)"""
    out, by_rate = [], {}
    tot_gross = tot_disc = tot_tax = tot_taxable = 0.0
    for l in lines:
        gross = r2(l["qty"] * l["rate"])
        sch = r2(gross * l.get("sch_pct", 0) / 100)
        td = r2((gross - sch) * l.get("td_pct", 0) / 100)
        cd = r2((gross - sch - td) * cd_pct / 100)
        taxable = r2(gross - sch - td - cd)
        tax = r2(taxable * l["gst"] / 100)
        row = {k: v for k, v in l.items()}
        row.update({"gross": gross, "scheme_disc": sch, "trade_disc": td})
        if cd_pct: row["cd"] = cd
        row["taxable"] = taxable
        if intra:
            half = r2(tax / 2)
            row["cgst"] = half; row["sgst"] = half; tax = r2(half * 2)
        else:
            row["igst"] = tax
        row["line_total"] = r2(taxable + tax)
        out.append(row)
        b = by_rate.setdefault(str(l["gst"]), {"taxable": 0.0, "tax": 0.0})
        b["taxable"] = r2(b["taxable"] + taxable); b["tax"] = r2(b["tax"] + tax)
        tot_gross += gross; tot_disc += sch + td + cd; tot_taxable += taxable; tot_tax += tax
    total = r2(tot_taxable + tot_tax)
    rounded = r0(total)
    totals = {"gross": r2(tot_gross), "discounts": r2(tot_disc), "taxable": r2(tot_taxable)}
    if intra:
        totals["cgst"] = r2(tot_tax / 2); totals["sgst"] = r2(tot_tax / 2)
    else:
        totals["igst"] = r2(tot_tax)
    totals.update({"total_tax": r2(tot_tax), "rate_wise_summary": by_rate, "invoice_total_before_round_off": total,
                   "round_off": r2(rounded - total), "invoice_total": rounded})
    return out, totals


EX = []

# 1. Primary e-invoice: company depot (Bhiwandi, MH) → distributor Pune, MH
lines1 = [
  dict(desc="Toilet soap 4x100g (MRP ₹140/pack)", hsn="34011190", sku="TS4X100", upc=36, cases=20, qty=720, rate=96.00, gst=5, sch_pct=3, mrp=140, batch="B2611A", mfg="2026-11", best_before="36 months"),
  dict(desc="Detergent powder 1 kg (MRP ₹125)", hsn="34022010", sku="DP1KG", upc=24, cases=30, qty=720, rate=85.50, gst=18, sch_pct=2, mrp=125, batch="D2611K"),
  dict(desc="Shampoo 180 ml (MRP ₹199)", hsn="33051090", sku="SH180", upc=48, cases=5, qty=240, rate=145.20, gst=5, mrp=199, batch="S2610C"),
  dict(desc="Toothpaste 150 g (MRP ₹110)", hsn="33061020", sku="TP150", upc=72, cases=10, qty=720, rate=79.50, gst=5, sch_pct=4, mrp=110, batch="T2611P"),
]
l1, t1 = gst_bill(lines1, intra=True)
EX.append({"title": "Primary e-invoice: FMCG company depot (Bhiwandi) to Pune distributor — case billing, on-invoice scheme, CD offered not deducted",
  "scale": "scale.enterprise_listed", "state": "state.MH",
  "header": {"doc": "doc.tax_invoice", "irn": "64-char hash + signed QR (e-invoice)", "invoice_no": "MH01/2627/0045871", "date": "2026-12-14",
             "seller": "XYZ Consumer Products Ltd, Bhiwandi depot (GSTIN 27AAACX0000X1Z5 — illustrative)", "buyer": "Shree Ganesh Distributors, Pune (RS code RS102345, GSTIN 27ABCPS1234D1Z8)",
             "place_of_supply": "27-Maharashtra", "e_way_bill": "required (value > ₹1 L intra-state MH — verify limit); Part B vehicle MH12AB1234",
             "credit_days": 7, "cd_terms": "CD 1% of taxable value if paid within 7 days (by CN after payment)", "fssai": "n/a (non-food)", "hsn_digits": 8},
  "lines": l1, "totals": t1,
  "notes": "Scheme discount shown on face of invoice → excluded from value (15(3)(a)). CD is not deducted because payment is uncertain; if earned, the CN is issued without GST unless 15(3)(b) conditions are met. Free-goods schemes and QPS accruals appear on the next month's claim CN. Units: 65 cases."})

# 2. Secondary DMS bill: distributor Indore MP → kirana retailer
lines2 = [
  dict(desc="Biscuits glucose 50 g (MRP ₹5) — 12 dozen", hsn="1905", qty=144, rate=4.10, gst=5, mrp=5, free=12, scheme="12+1 dozen", note="free 12 pcs at zero value"),
  dict(desc="Namkeen bhujia 200 g (MRP ₹50)", hsn="2106", qty=24, rate=40.80, gst=5, sch_pct=2.5, mrp=50),
  dict(desc="Detergent bar 250 g (MRP ₹20)", hsn="3402", qty=50, rate=15.25, gst=18, mrp=20),
  dict(desc="Cola PET 750 ml (MRP ₹45)", hsn="2202", qty=24, rate=27.05, gst=40, mrp=45),
  dict(desc="Hair oil 100 ml (MRP ₹80)", hsn="3305", qty=12, rate=60.95, gst=5, td_pct=1, mrp=80),
]
l2, t2 = gst_bill(lines2, intra=True)
EX.append({"title": "Secondary DMS bill: Indore distributor to kirana on Tuesday beat — mixed 5/18/40% GST, 12+1 free, scheme %, round-off",
  "scale": "scale.small", "state": "state.MP",
  "header": {"doc": "doc.tax_invoice", "invoice_no": "SGD/26-27/08812", "date": "2026-12-15", "software": "DMS (company-mandated) / Marg", "beat": "Tue - Rajwada", "salesman": "Ramesh (DSR 014)",
             "outlet_code": "OUT-77821", "retailer": "Maa Kirana Stores, Indore (unregistered — B2C, URP)", "place_of_supply": "23-Madhya Pradesh", "credit_days": 7,
             "previous_outstanding": 6240.00, "payment_mode": "cash/UPI on delivery"},
  "lines": l2, "totals": t2,
  "notes": "Retailer unregistered → B2C small, no ITC. Free biscuits (12 pcs) printed with zero value. Retailer margin check: biscuits PTR incl. tax 4.10×1.05 = 4.31 vs MRP 5 → 13.9% margin; cola 27.05×1.40 = 37.87 vs 45 → 15.8%. Total due after this bill: previous 6,240 + invoice total."})

# 3. Super stockist → rural sub-stockist (UP), PTSS/PTS
lines3 = [
  dict(desc="Tea 250 g (MRP ₹150) — 10 cases × 40", hsn="0902", qty=400, rate=118.60, gst=5, sch_pct=1.5, mrp=150),
  dict(desc="Salt 1 kg (MRP ₹28) — 20 bags × 25", hsn="2501", qty=500, rate=21.90, gst=0, mrp=28, note="iodised salt nil"),
  dict(desc="Glucose biscuit ₹10 pack — 15 cases × 96", hsn="1905", qty=1440, rate=7.95, gst=5, mrp=10),
  dict(desc="Mosquito coil 10 pc (MRP ₹40) — 4 cases × 60", hsn="3808", qty=240, rate=28.40, gst=18, mrp=40),
]
l3, t3 = gst_bill(lines3, intra=True)
EX.append({"title": "Super stockist (Gorakhpur) to rural sub-stockist (Deoria) — PTS billing by full cases, Busy software",
  "scale": "scale.medium", "state": "state.UP",
  "header": {"doc": "doc.tax_invoice", "invoice_no": "GKP/2627/1932", "date": "2026-12-12", "seller": "Super stockist, Gorakhpur (GSTIN 09…)", "buyer": "Sub-stockist, Deoria (GSTIN 09…, regular)",
             "transport": "own tempo UP53 xx 4421", "e_way_bill": "required (value > ₹50,000 intra-state UP — verify limit in 06_states)", "credit_days": 15, "transport_subsidy": "claimed from company at ₹6/case"},
  "lines": l3, "totals": t3,
  "notes": "SS margin ≈ 3% between PTSS and PTS; tea scheme 1.5% passed down on invoice. Salt nil-rated but on same tax invoice (combined invoice-cum-bill of supply permitted for registered person supplying taxable + exempt to unregistered; here buyer is registered so tax invoice lists nil line)."})

# 4. Modern trade invoice against PO (Bengaluru) + settlement
lines4 = [
  dict(desc="Instant noodles 4-pack 280 g (MRP ₹60)", hsn="1902", po_line=10, article="A100234", qty=600, rate=44.29, gst=5, mrp=60),
  dict(desc="Ketchup 1 kg (MRP ₹160)", hsn="2103", po_line=20, article="A100877", qty=240, rate=112.38, gst=5, mrp=160),
  dict(desc="Dishwash liquid 750 ml (MRP ₹199)", hsn="3402", po_line=30, article="A209911", qty=180, rate=126.54, gst=18, mrp=199),
]
l4, t4 = gst_bill(lines4, intra=True)
grn_short_units = 12  # ketchup short at GRN
short_val = round(grn_short_units * 112.38, 2)
short_tax = round(short_val * 0.05, 2)
cn_short = round(short_val + short_tax, 2)
bm_pct = 2.0
back_margin = round(t4["taxable"] * bm_pct / 100, 2)
listing_fee = 25000.00; listing_gst = round(listing_fee * 0.18, 2)
payable = round(t4["invoice_total"] - cn_short - back_margin - (listing_fee + listing_gst), 2)
EX.append({"title": "Modern trade: distributor invoice to a hypermarket DC (Bengaluru) against PO, ASN; GRN shortage CN, back margin and listing fee netted at payment",
  "scale": "scale.medium", "state": "state.KA",
  "header": {"doc": "doc.tax_invoice", "invoice_no": "KA/MT/2627/0311", "date": "2026-12-10", "po_no": "PO 4500987612 (valid till 2026-12-17)", "asn_no": "ASN-778120",
             "appointment": "2026-12-11 07:00 slot DC-Hoskote", "grn_no": "GRN 5009912 (2026-12-11)", "payment_terms": "GRN + 30 days", "e_invoice": "IRN (supplier AATO > ₹5 cr)", "shelf_life_at_receipt": "≥ 70% required (chain policy — verify)"},
  "lines": l4, "totals": t4,
  "settlement": {"grn_shortage": {"units": grn_short_units, "sku": "Ketchup 1 kg", "credit_note_sec34": {"taxable": short_val, "gst_5pct": short_tax, "total": cn_short}},
                 "back_margin_cn": {"pct": bm_pct, "amount": back_margin, "gst": "commercial CN without GST (15(3)(b) conditions not met)"},
                 "listing_fee_invoice_by_chain": {"amount": listing_fee, "gst_18pct": listing_gst, "total": round(listing_fee + listing_gst, 2), "itc": "available to distributor"},
                 "net_payment_received": payable},
  "notes": "Cost prices are MRP-ex-tax less ~22–26% front margin. Payment = invoice total − GRN shortage CN − back margin − listing fee (incl. GST). Each deduction must be matched: shortage → supplier CN with GST; back margin → CN; listing fee → chain's tax invoice."})

# 5. Nano: village sub-wholesaler kacha parchi (Bihar)
p_lines = [
  {"desc": "Parle-G type biscuit ₹5 — 2 dozen", "qty": "24 nag", "rate": "₹51/dozen", "amount": 102},
  {"desc": "Shampoo sachet ₹2 — 2 ladi (16 pc each)", "qty": "32 nag", "rate": "₹26/ladi", "amount": 52},
  {"desc": "Detergent ₹10 pouch — 1 dozen", "qty": "12", "rate": "₹105/dozen", "amount": 105},
  {"desc": "Matchbox — 1 bandal (10 pkt × 10)", "qty": "1 bandal", "rate": "₹90", "amount": 90},
  {"desc": "Mustard oil 1 L pouch", "qty": "5 L", "rate": "₹168/L", "amount": 840},
]
tot5 = sum(x["amount"] for x in p_lines)
EX.append({"title": "Nano: village sub-wholesaler's kacha parchi to a gaon dukaan (Samastipur, Bihar) — dozen/ladi/bandal, no GST, part udhaar",
  "scale": "scale.nano", "state": "state.BR",
  "header": {"doc": "doc.estimate_kacha_bill", "printed": "hand-written on a carbon parchi pad, shop name stamp only", "gstin": "none (unregistered, turnover < ₹40 L)", "date": "16/12", "party": "Ramu ji, Bhagwanpur"},
  "lines": p_lines,
  "totals": {"total": tot5, "kasar_round_off": -9, "net": tot5 - 9, "paid_cash_upi": 800, "udhaar_to_khata": tot5 - 9 - 800},
  "notes": "No HSN, no tax, rates per dozen/ladi (string of sachets)/bandal (bundle). 'Kasar' ₹9 knocked off to round. Balance written in the bahi-khata. MRP back-calc impossible; detection relies on units (dozen, ladi, bandal, peti) and brand names. Supplier above (distributor) bills him as unregistered B2C."})

# 6. Claim CN: company → distributor (Tamil Nadu), with GST vs without GST
qps_units = 1800; qps_rate = 1.50
qps_val = round(qps_units * qps_rate, 2); qps_tax = round(qps_val * 0.05, 2)
disp = 6000.00
dmg_units = 96; dmg_rate = 38.10; dmg_val = round(dmg_units * dmg_rate, 2); dmg_tax = round(dmg_val * 0.05, 2)
EX.append({"title": "Monthly claim settlement credit notes: company to Madurai distributor — QPS CN with GST (15(3)(b)), display pass-through as financial CN, damage CN",
  "scale": "scale.large", "state": "state.TN",
  "header": {"doc": "doc.credit_note", "cn_no": "CN/TN/2627/00981", "date": "2026-12-05", "against": "Nov-2026 primary invoices TN01/2627/…", "claim_ref": "CLM-NOV26-RS40211"},
  "lines": [
    {"desc": "QPS Nov-26: 1,800 units soap × ₹1.50 (scheme circular issued 25-Oct-2026; invoices listed)", "taxable": qps_val, "cgst_2_5": round(qps_tax/2, 2), "sgst_2_5": round(qps_tax/2, 2), "total": round(qps_val + qps_tax, 2), "gst_treatment": "sec 15(3)(b) — distributor must reverse ITC"},
    {"desc": "Display scheme pass-through to 40 outlets × ₹150", "amount": disp, "gst_treatment": "financial CN, no GST (outlets' display service, not a price reduction)"},
    {"desc": "Non-salable (expired) return: 96 units × ₹38.10 PTD", "taxable": dmg_val, "cgst_2_5": round(dmg_tax/2, 2), "sgst_2_5": round(dmg_tax/2, 2), "total": round(dmg_val + dmg_tax, 2), "gst_treatment": "sec 34 CN within 30 Nov of next FY"},
  ],
  "totals": {"gst_cn_taxable": round(qps_val + dmg_val, 2), "gst_cn_tax": round(qps_tax + dmg_tax, 2), "financial_cn": disp,
             "total_credit": round(qps_val + qps_tax + dmg_val + dmg_tax + disp, 2)},
  "notes": "One settlement, two kinds of credit: GST-bearing CNs reduce company's output tax and require the distributor's ITC reversal; financial CNs leave both untouched. Engine must split them."})
