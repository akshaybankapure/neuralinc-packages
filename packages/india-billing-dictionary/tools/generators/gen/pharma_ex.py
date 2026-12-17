from decimal import Decimal as D, ROUND_HALF_UP
from pharma_a import V, F, C

def r2(x): return float(D(str(x)).quantize(D("0.01"), ROUND_HALF_UP))
def r0(x): return float(D(str(x)).quantize(D("1"), ROUND_HALF_UP))

def retail_lines(items, disc_pct):
    lines, T = [], dict(gross=0, disc=0, taxable=0, cgst=0, sgst=0)
    for it in items:
        if it.get("loose"):
            gross = r2(it["loose"] * it["mrp"] / it["per_pack"])
        else:
            gross = r2(it["qty"] * it["mrp"])
        disc = r2(gross * disc_pct / 100)
        net = r2(gross - disc)
        g = it["gst"]
        taxable = r2(net / (1 + g / 100))
        half = r2((net - taxable) / 2)
        cg, sg = half, r2(net - taxable - half)
        L = dict(it); L.update(gross_mrp_value=gross, discount=disc, net_incl=net, taxable_value=taxable, cgst=cg, sgst=sg)
        lines.append(L)
        T["gross"] += gross; T["disc"] += disc; T["taxable"] += taxable; T["cgst"] += cg; T["sgst"] += sg
    T = {k: r2(v) for k, v in T.items()}
    net = r2(T["gross"] - T["disc"])
    rnd = r2(r0(net) - net)
    T.update(net_payable_before_round=net, round_off=rnd, bill_total=r0(net))
    return lines, T

def trade_lines(items, igst=False, extra_charges=()):
    lines, T = [], dict(goods_value=0, discount=0, taxable=0, cgst=0, sgst=0, igst=0, free_qty_mrp_value=0)
    by_rate = {}
    for it in items:
        gv = r2(it["qty"] * it["rate"])
        disc = r2(gv * it.get("disc", 0) / 100) + r2(it.get("sch_val", 0))
        taxable = r2(gv - disc)
        g = it["gst"]
        L = dict(it); L.update(goods_value=gv, discount=r2(disc), taxable_value=taxable, free_value=0.0)
        if igst:
            L["igst"] = r2(taxable * g / 100)
        else:
            L["cgst"] = r2(taxable * g / 200); L["sgst"] = r2(taxable * g / 200)
        L["line_total"] = r2(taxable + L.get("igst", 0) + L.get("cgst", 0) + L.get("sgst", 0))
        lines.append(L)
        T["goods_value"] += gv; T["discount"] += disc; T["taxable"] += taxable
        T["free_qty_mrp_value"] += it.get("free", 0) * it["mrp"]
        by_rate[g] = by_rate.get(g, 0) + taxable
    for name, amt, g in extra_charges:
        T["taxable"] += amt; by_rate[g] = by_rate.get(g, 0) + amt
    # tax computed per rate on summary (as most pharma ERPs print GST summary by slab)
    summary = []
    for g, tv in sorted(by_rate.items()):
        tv = r2(tv)
        if igst:
            t = r2(tv * g / 100); T["igst"] += t; summary.append({"rate_pct": g, "taxable": tv, "igst": t})
        else:
            h = r2(tv * g / 200); T["cgst"] += h; T["sgst"] += h; summary.append({"rate_pct": g, "taxable": tv, "cgst": h, "sgst": h})
    T = {k: r2(v) for k, v in T.items()}
    gross = r2(T["taxable"] + T["cgst"] + T["sgst"] + T["igst"])
    T["gst_summary"] = summary
    T["invoice_value_before_round"] = gross
    T["round_off"] = r2(r0(gross) - gross)
    T["invoice_total"] = r0(gross)
    return lines, T

def ptr(mrp, g, m=0.80): return r2(mrp / (1 + g / 100) * m)
def pts(p, m=0.90): return r2(p * m)

def examples():
    ex = []
    # 1. Micro chemist, Pune
    items = [
        dict(product="Paracetamol 650mg Tab", pack="15's", schedule="OTC/H (verify)", batch="PCM2511A", exp="10/28", mrp=30.91, qty=2, gst=5, hsn="3004"),
        dict(product="Azithromycin 500mg Tab", pack="3's", schedule="H1", batch="AZ25092", exp="08/27", mrp=71.00, qty=1, gst=5, hsn="3004"),
        dict(product="Pantoprazole 40mg Tab", pack="15's", schedule="H", batch="PT24117", exp="11/27", mrp=155.00, qty=1, gst=5, hsn="3004"),
        dict(product="Cetirizine 10mg Tab (loose)", pack="10's", schedule="H", batch="CT26013", exp="12/28", mrp=19.50, per_pack=10, loose=5, gst=5, hsn="3004"),
    ]
    lines, T = retail_lines(items, 10)
    ex.append({"title": "Retail chemist counter bill with H1 drug, Pune (Marg-type thermal print)", "scale": "scale.micro", "state": "state.MH",
        "header": {"seller": "Shree Samarth Medical & General Stores, Kothrud, Pune", "gstin": "27ABCPJ1234K1Z5", "registration": "gstreg.regular",
                   F("seller_drug_licence_no"): "20-MH-PZ5-123456 / 21-MH-PZ5-123457", F("pharmacist_name_reg"): "R. Jadhav, MSPC 123456",
                   "invoice_no": "CS/2526/04812", "date": "2026-12-16", "doc": "doc.tax_invoice", F("patient_name"): "Sunita Patil", F("patient_age_sex"): "54/F",
                   F("doctor_name"): "Dr. A. Kulkarni", F("doctor_reg_no"): "MMC 2009/03/1234", "payment": "UPI"},
        "lines": lines, "totals": T,
        "notes": "Bill is MRP-inclusive: taxable = (MRP×qty − 10% discount)/1.05; CGST/SGST 2.5% each back-calculated per line. Loose cetirizine = 5 × 19.50/10. Azithromycin (H1) entry also made in H1 register with patient, doctor and quantity. HSN 4-digit (AATO ≤ ₹5 cr)."})
    # 2. Stockist -> retailer, Lucknow
    p1, p2, p3, p4 = ptr(223, 5), ptr(155, 5), ptr(650, 5), ptr(499, 18)
    items = [
        dict(product="Amoxycillin+Clav 625 Tab", pack="1x10", mfr="ABC Pharma", hsn="30042019", batch="AC25061", exp="05/27", mrp=223.00, rate=p1, qty=10, free=1, scheme="10+1", disc=0, gst=5),
        dict(product="Pantoprazole 40mg Tab", pack="1x15", mfr="XYZ Labs", hsn="30049099", batch="PT24117", exp="11/27", mrp=155.00, rate=p2, qty=20, free=2, scheme="10+1", disc=2, gst=5),
        dict(product="Insulin Glargine 100IU/ml 3ml cartridge", pack="1 cart", mfr="Bio Co", hsn="30043110", batch="IG2608C", exp="06/27", mrp=650.00, rate=p3, qty=5, free=0, disc=0, gst=5, storage="cold_2_8"),
        dict(product="Nitrile examination gloves (M)", pack="100's box", mfr="Safe Gloves", hsn="40151900", batch="NG2510", exp="09/30", mrp=450.00, rate=ptr(450, 5, 0.70), qty=4, free=0, disc=0, gst=5),
        dict(product="Whey protein health supplement 200 g (FSSAI)", pack="200 g jar", mfr="NutriWell", hsn="21069099", batch="WP2611", exp="10/27", mrp=499.00, rate=p4, qty=3, free=0, disc=0, gst=18),
    ]
    lines, T = trade_lines(items, extra_charges=[("cold_chain_packing", 150.0, 5)])
    ex.append({"title": "Stockist (20B/21B) → retail chemist credit invoice, Lucknow — PTR, 10+1 scheme, cold chain, mixed 5%/18%", "scale": "scale.small", "state": "state.UP",
        "header": {"seller": "Awadh Pharma Distributors, Aminabad, Lucknow", "gstin": "09AAKFA4321M1Z2", F("seller_drug_licence_no"): "UP3220B000123 / UP3221B000124",
                   F("buyer_drug_licence_no"): "UP3220000456 / UP3221000457", F("fssai_licence_no"): "12725999000123", "buyer": "New Life Medicos, Indira Nagar", "buyer_gstin": "09BXYPS9876L1Z1",
                   "invoice_no": "APD/25-26/7741", "date": "2026-12-16", F("credit_days_due"): "21 days (due 06-01-2027)", F("salesman_mr"): "Ravi / Route 4", "doc": "doc.tax_invoice"},
        "lines": lines, "totals": T,
        "notes": f"PTR = MRP/(1+GST)×0.80 (gloves at 70%): Amoxyclav {p1}, Pantoprazole {p2}, Insulin {p3}, protein (18%) {p4}. Free packs valued 0, no GST (Circ. 92/11/2019-GST). Cold-chain packing ₹150 taxed at the insulin's 5% as part of composite supply. GST computed on rate-wise summary. Supplement rate 18% marked verify. Under ₹50,000 → no e-way bill. CD 1% for payment within 7 days settled later by credit note (no GST reduction unless sec 15(3)(b) met)."})
    # 3. Manufacturer Baddi -> distributor Ludhiana (IGST, e-invoice)
    pr1 = ptr(30.91, 5, 0.84); ps1 = pts(pr1, 0.92)
    pr2 = ptr(109.00, 5); ps2 = pts(pr2)
    pr3 = ptr(120.00, 5); ps3 = pts(pr3)
    items = [
        dict(product="Paracetamol 650mg Tab (NLEM, DPCO scheduled)", pack="1x15", hsn="300490", batch="P6B26112", mfg="11/26", exp="10/29", mrp=30.91, ptr=pr1, rate=ps1, qty=2000, free=0, gst=5),
        dict(product="Cefixime 200mg Tab", pack="1x10", hsn="300420", batch="CF26115", mfg="11/26", exp="10/28", mrp=109.00, ptr=pr2, rate=ps2, qty=1000, free=100, scheme="10+1", gst=5),
        dict(product="Ambroxol+Levosalbutamol+Guaiphenesin syrup 100ml", pack="100 ml", hsn="300490", batch="AL26098", mfg="09/26", exp="08/28", mrp=120.00, ptr=pr3, rate=ps3, qty=600, free=60, scheme="10+1", gst=5),
    ]
    lines, T = trade_lines(items, igst=True)
    ex.append({"title": "Manufacturer (Baddi, HP) → distributor (Ludhiana, PB): PTS invoice, IGST, e-invoice + e-way bill", "scale": "scale.medium", "state": "state.HP",
        "header": {"seller": "Himalaya Formulations Pvt Ltd, Baddi (Solan)", "gstin": "02AACCH5678P1ZQ", "manufacturing_licence": "MNB/12/345 (Form 25) — format illustrative",
                   "buyer": "Punjab Medical Agencies, Ludhiana", "buyer_gstin": "03AAFFP2468Q1Z9", F("buyer_drug_licence_no"): "20B-LDH-1234 / 21B-LDH-1235",
                   "place_of_supply": "03-Punjab", "invoice_no": "HF/2627/INV/03311", "date": "2026-12-16", "irn": "64-char hash (IRP)", "ack_no": "1326xxxxxxxx",
                   "e_way_bill": "EWB 3812 xxxx xxxx, ~250 km → valid 2 days", "transporter": "LR 778812", "doc": "doc.tax_invoice"},
        "lines": lines, "totals": T,
        "notes": f"Paracetamol is scheduled: PTR = 30.91/1.05×0.84 = {pr1}, PTS = PTR×0.92 = {ps1}. Others: PTR = MRP/1.05×0.80, PTS = PTR×0.90. 10% bonus on cefixime and syrup at zero value. IGST 5% (inter-state). AATO > ₹5 cr → e-invoice/IRN + 6-digit HSN. If buyer's turnover > ₹10 cr and purchases from seller exceed ₹50 L in FY, buyer deducts 0.1% TDS (194Q / 393) on value excl. GST."})
    # 4. Expiry/breakage credit note Kolkata
    pa, ps_ = ptr(71.0, 5), ptr(98.0, 5)
    items = [
        dict(product="Azithromycin 500mg Tab", pack="3's", hsn="3004", batch="AZ24071", exp="10/26", mrp=71.0, rate=pa, qty=6, gst=5, reason="expired", against_invoice="BPD/25-26/2210 dt 12-11-2025"),
        dict(product="Cough syrup 100 ml", pack="100 ml", hsn="3004", batch="CS25033", exp="02/28", mrp=98.0, rate=ps_, qty=4, gst=5, reason="breakage", against_invoice="BPD/26-27/1450 dt 02-12-2026"),
    ]
    lines, T = trade_lines(items)
    ex.append({"title": "Stockist credit note to retailer for expiry + breakage returns, Kolkata (Bagree Market)", "scale": "scale.small", "state": "state.WB",
        "header": {"seller": "Bagree Pharma Distributors, Canning Street, Kolkata", "gstin": "19AAGFB1357R1Z4", "buyer": "Maa Tara Medical Hall, Howrah", "buyer_gstin": "19CQWPS2468N1Z6",
                   "credit_note_no": "CN/26-27/0219", "date": "2026-12-16", "doc": "doc.credit_note"},
        "lines": lines, "totals": T,
        "notes": "Credit at PTR. Expired azithromycin was supplied in FY 2025-26 → GST credit note allowed only up to 30 Nov 2026; this CN is dated 16 Dec 2026, so that line should be a financial credit note WITHOUT GST (or retailer issues a tax invoice treating the return as a supply — Circ. 72/46/2018-GST). Breakage line is current-FY → CN with GST valid. Shown here with GST on both to illustrate the error the validator must flag (rule.pharma_medical_distribution.cn_time_limit)."})
    # 5. Nano unregistered village store, Bihar
    items = [
        dict(product="ORS sachet (WHO formula)", qty=4, mrp=21.00, gst=0, note="handwritten 'ORS 4 x 21'"),
        dict(product="Paracetamol 500 Tab 10's", qty=2, mrp=12.50, gst=0),
        dict(product="Pantoprazole 40 (loose 5 goli of 15's)", mrp=155.00, per_pack=15, loose=5, gst=0, note="written as 52 (pro-rata 51.67)"),
        dict(product="Cough syrup 100 ml", qty=1, mrp=98.00, gst=0),
    ]
    lines, T = retail_lines(items, 0)
    ex.append({"title": "Village medical store handwritten cash memo, unregistered under GST, Samastipur (Bihar)", "scale": "scale.nano", "state": "state.BR",
        "header": {"seller": "Jai Maa Durga Medical Hall, Rosera", F("seller_drug_licence_no"): "BR/SMP/20-21/2019/0456 (format illustrative)", "gstin": None, "registration": "gstreg.unregistered",
                   "doc": "doc.cash_memo", "memo_no": "143 (pre-printed carbon book)", "date": "16/12/26", F("patient_name"): "Ramesh Yadav (khata no. 27)", "payment": "₹200 cash + ₹55 udhaar in khata"},
        "lines": lines, "totals": T, "written_total_before_kam": 259, "kam_discount": 4, "amount_settled": 255,
        "notes": "No GST charged or shown (turnover below ₹40 L). Shopkeeper wrote loose pantoprazole as ₹52 (above pro-rata ₹51.67), totalled ₹259, then gave '₹4 kam' to settle at ₹255 — the system should detect mental rounding and khata split. No batch/expiry printed (non-compliant with Drugs Rules but common); DL number is pre-printed on the memo book."})
    return ex
