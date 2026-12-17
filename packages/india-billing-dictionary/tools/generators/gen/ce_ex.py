from decimal import Decimal as D, ROUND_HALF_UP
def r2(x): return float(D(str(x)).quantize(D("0.01"), ROUND_HALF_UP))
def r0(x): return float(D(str(x)).quantize(D("1"), ROUND_HALF_UP))

def incl_line(desc, qty, unit_incl, rate=18, disc_incl=0.0, intra=True, **extra):
    gross = qty * unit_incl
    net = gross - disc_incl
    taxable = r2(net / (1 + rate / 100))
    gst = r2(net - taxable)
    d = {"description": desc, "qty": qty, "unit_price_incl_gst": unit_incl, "gross_incl": r2(gross)}
    if disc_incl: d["discount_incl"] = disc_incl
    d.update(extra)
    d.update({"taxable_value": taxable, "gst_rate_pct": rate})
    if intra:
        c = r2(gst / 2); d["cgst"] = c; d["sgst"] = r2(gst - c)
    else:
        d["igst"] = gst
    d["line_total"] = r2(taxable + gst)
    return d

def excl_line(desc, qty, unit_excl, rate=18, disc=0.0, intra=True, **extra):
    taxable = r2(qty * unit_excl - disc)
    d = {"description": desc, "qty": qty, "rate_excl_gst": unit_excl}
    if disc: d["discount"] = disc
    d.update(extra)
    d.update({"taxable_value": taxable, "gst_rate_pct": rate})
    if intra:
        c = r2(taxable * rate / 200); d["cgst"] = c; d["sgst"] = c
    else:
        d["igst"] = r2(taxable * rate / 100)
    d["line_total"] = r2(taxable + d.get("cgst", 0) + d.get("sgst", 0) + d.get("igst", 0))
    return d

def totals(lines, intra=True):
    t = {"taxable_value": r2(sum(l["taxable_value"] for l in lines))}
    if intra:
        t["cgst"] = r2(sum(l.get("cgst", 0) for l in lines)); t["sgst"] = r2(sum(l.get("sgst", 0) for l in lines))
    else:
        t["igst"] = r2(sum(l.get("igst", 0) for l in lines))
    raw = r2(t["taxable_value"] + t.get("cgst", 0) + t.get("sgst", 0) + t.get("igst", 0))
    t["total_before_round_off"] = raw
    t["round_off"] = r2(r0(raw) - raw)
    t["invoice_total"] = r0(raw)
    return t

EX = []

# 1 nano informal
EX.append({
 "title": "Kacha parchi — used phone + accessories, unregistered stall, Gaffar Market, Delhi",
 "scale": "scale.nano", "state": "state.DL",
 "header": {"bill_type": "kacha estimate (handwritten parchi, no GSTIN)", "seller": "Mobile & accessories stall (unregistered, turnover < ₹40 L)",
            "date": "2026-12-12", "customer": "walk-in (name + mobile scribbled)", "payment": "cash ₹3,000 + UPI ₹5,800"},
 "lines": [
   {"description": "Redmi Note 12 6/128 used, IMEI 86xxxxxxxxxxx47 written by hand, 1 month shop warranty", "qty": 1, "rate": 8500, "amount": 8500},
   {"description": "Tempered glass (TG) 9D", "qty": 1, "rate": 150, "amount": 150},
   {"description": "Back cover silicone", "qty": 1, "rate": 200, "amount": 200},
   {"description": "TG fitting", "qty": 1, "rate": 0, "amount": 0}],
 "totals": {"gross": 8850, "less_bargain": 50, "net_payable": 8800, "gst": 0},
 "notes": "No tax shown, no HSN, no invoice number series — a kacha parchi. Dealer bought the phone from a walk-in seller for ~₹7,000 with Aadhaar photocopy. If this dealer were registered it would pay 18% on the ₹1,500 margin under Rule 32(5) for the phone (≈₹228.81) and 18% on accessories. Parser should flag: IMEI present + no GSTIN + round figures = informal used-phone sale."})

# 2 small mobile store Pune
L2 = [incl_line("Samsung Galaxy A35 5G 8/128 Awesome Navy — IMEI1 35xxxxxxxxxx128, IMEI2 35xxxxxxxxxx136", 1, 24999, hsn="85171300", mrp=33999),
      incl_line("Tempered glass (full glue) with fitting", 1, 299, hsn="70071900"),
      incl_line("Back cover (TPU)", 1, 399, hsn="39269099")]
T2 = totals(L2)
T2.update({"tender_exchange_old_phone": 5000, "tender_upi": T2["invoice_total"] - 5000, "balance": 0, "you_saved_vs_mrp": 33999 - 24999})
EX.append({"title": "Phone + accessories with exchange, multi-brand mobile store, Pune", "scale": "scale.small", "state": "state.MH",
 "header": {"bill_type": "B2C retail invoice", "invoice_no": "MG/26-27/04512", "date": "2026-12-14", "place_of_supply": "27-Maharashtra",
            "seller_gstin": "27ABCFM1234D1Z5", "software": "Marg / Vyapar style", "salesperson_code": "ISD-SAM-2231",
            "exchange_ref": "Old Vivo Y21 IMEI 86xxxxxxxxxxx21, value ₹5,000 (purchase voucher PV-1180)"},
 "lines": L2, "totals": T2,
 "notes": "Prices tax-inclusive (MOP). Taxable = 24,999/1.18. Exchange value deducted AFTER tax as tender — GST charged on full ₹25,697. Old phone goes to used stock at cost ₹5,000 for later margin-scheme sale."})

# 3 large LFR Chennai AC
ac = incl_line("1.5 Ton 5 Star Inverter Split AC (IDU sr AC5S1xxxx01 / ODU sr AC5S2xxxx01), 2026 model", 1, 46990, disc_incl=1850, hsn="84151010", mrp=72990, no_cost_emi_discount=1850)
pipe = incl_line("Copper pipe extra 2 m @ ₹900/m (incl. insulation & wiring)", 2, 900, hsn="84159000")
stand = incl_line("Outdoor unit wall stand (GI)", 1, 1200, hsn="73089090")
stab = incl_line("Voltage stabiliser 4 kVA for 1.5 T AC", 1, 2490, hsn="85044090")
ew = incl_line("Extended warranty 1 yr comprehensive (yr 2)", 1, 2499, hsn="998719")
L3 = [ac, pipe, stand, stab, ew]
T3 = totals(L3)
T3.update({"tender_bank_instant_discount": 4000, "tender_card_emi_6m": T3["invoice_total"] - 4000, "balance": 0})
EX.append({"title": "Split AC with installation add-ons, no-cost EMI and bank offer, LFR chain store, Chennai", "scale": "scale.large", "state": "state.TN",
 "header": {"bill_type": "B2C retail invoice (POS)", "invoice_no": "TNCHN014/2627/118734", "date": "2026-12-15", "place_of_supply": "33-Tamil Nadu",
            "store_code": "CHN-ANN-014", "software": "SAP Retail POS", "emi_scheme": "6 months no-cost EMI on credit card",
            "bank_offer_ref": "10% instant discount up to ₹4,000 on card EMI (bank-funded)", "delivery_install_date": "2026-12-17, ticket INS-77812"},
 "lines": L3, "totals": T3,
 "notes": "No-cost EMI: interest of ₹1,850 the bank will charge over 6 EMIs is given upfront as discount on the AC line (reduces taxable value). Bank instant discount treated as tender (bank pays it to the merchant), so GST stays on full value — chain policy, verify. Standard installation free. AC at 18% after GST 2.0 (was 28% until 21 Sep 2025: on the same price the old-slab tax would have been ₹" + f"{r2(45140 - 45140/1.28):,.2f}" + " instead of ₹" + f"{ac['cgst']+ac['sgst']:,.2f}" + " on the AC line)."})

# 4 distributor sell-in Ahmedabad -> Rajkot
d1 = excl_line("Smartphone Model X 6/128 (IMEI annexure 20 nos)", 20, 11850, disc=20*250, hsn="85171300", scheme="on-invoice sell-in ₹250/unit")
d2 = excl_line("Smartphone Model Y 8/256 (IMEI annexure 10 nos)", 10, 18900, hsn="85171300")
d3 = excl_line("Brand 33W charger (BIS R-41xxxxxx)", 30, 610, hsn="85044030")
L4 = [d1, d2, d3]
T4 = totals(L4)
EX.append({"title": "Sell-in B2B invoice, regional mobile distributor to retailer, Ahmedabad → Rajkot", "scale": "scale.medium", "state": "state.GJ",
 "header": {"bill_type": "sell-in (distributor to dealer) tax invoice", "invoice_no": "RDS/AHD/2627/08812", "date": "2026-12-10",
            "seller_gstin": "24AAKFR5678K1Z2", "customer_gstin": "24BCDPS4321L1Z9", "place_of_supply": "24-Gujarat",
            "irn": "64-char IRN + signed QR (AATO > ₹5 cr)", "eway_bill_no": "EWB generated (value > ₹50,000; Part B two-wheeler/LCV)", "credit_terms": "15 days",
            "software": "Tally + brand DMS"},
 "lines": L4, "totals": T4,
 "notes": "Tax-exclusive DP pricing; HSN 8 digits; IMEI annexure must list exactly 30 phone IMEI pairs. Sell-in scheme on-invoice reduces taxable value. Quarterly slab payout and price-drop protection will come later as credit notes. If the retailer's turnover > ₹10 cr and purchases from this distributor exceed ₹50 L in the FY, retailer deducts TDS 0.1% u/s 194Q (2025 Act sec 393) on payment."})

# 5 price protection credit note
cn_l = [excl_line("Price protection — Model X 6/128 DP drop ₹11,850 → ₹10,850, stock on 30-Nov-2026 23:59 (linked inv. RDS-list)", 37, 1000, hsn="85171300")]
T5 = totals(cn_l)
EX.append({"title": "Price-drop (price protection) GST credit note, brand to distributor, Maharashtra", "scale": "scale.enterprise_listed", "state": "state.MH",
 "header": {"bill_type": "credit note (sec 34)", "cn_no": "PPCN/MH/26/00417", "date": "2026-12-03", "against_invoices": "listed invoice numbers & dates in annexure",
            "price_list_ref": "Price circular PD-2611 effective 01-Dec-2026", "place_of_supply": "27-Maharashtra"},
 "lines": cn_l, "totals": T5,
 "notes": "GST credit note allowed because the distributor agreement (signed before supplies) provides price protection and the CN is linked to specific invoices; distributor must reverse ITC of the GST portion. Distributor passes ₹1,000/unit to retailers holding stock via its own CNs. Without the agreement/linkage this would be a financial CN with no GST."})

# 6 margin scheme Bengaluru
sp, pp = 22500, 18000
margin = sp - pp
tx = r2(margin / 1.18); g = r2(margin - tx)
EX.append({"title": "Refurbished iPhone sold under margin scheme (Rule 32(5)), used-phone dealer, Bengaluru", "scale": "scale.micro", "state": "state.KA",
 "header": {"bill_type": "margin scheme invoice", "invoice_no": "RF/26-27/219", "date": "2026-12-11", "seller_gstin": "29AXXPR7788Q1ZK",
            "legend": "Second-hand goods — GST paid on margin under Rule 32(5) of CGST Rules; ITC not available to buyer"},
 "lines": [{"description": "iPhone 13 128 GB Midnight, Grade A, battery health 88%, IMEI 35xxxxxxxxxx441, 6 months dealer warranty", "qty": 1,
            "selling_price": sp, "purchase_price_internal": pp, "margin": margin, "taxable_value_on_margin": tx, "gst_rate_pct": 18,
            "cgst": r2(g / 2), "sgst": r2(g - r2(g / 2))}],
 "totals": {"invoice_total": sp, "gst_included_in_margin": g, "round_off": 0},
 "notes": "Purchase price is internal; customer bill shows ₹22,500 with no separate GST. Margin treated as tax-inclusive (common practice — verify). Had the dealer claimed ITC on the purchase (e.g. bought from a registered refurbisher with GST), margin scheme is not available and GST is 18% on the full ₹22,500."})

# 7 TV on NBFC finance, Lucknow
tv = incl_line("43 inch 4K Smart LED TV (sr TV43xxxxxx88), wall-mount kit free", 1, 26490, hsn="85287200", mrp=39990)
L7 = [tv]
T7 = totals(L7)
fin = 22000; dbd = r2(fin * 0.03)
T7.update({"tender_down_payment": T7["invoice_total"] - fin, "tender_finance_amount": fin, "balance": 0,
           "dealer_side_dbd_3pct_deducted_by_nbfc": dbd, "net_disbursement_to_dealer": r2(fin - dbd),
           "customer_side_processing_fee_paid_to_nbfc": 499, "emi": "8 x ₹2,750 (zero interest to customer)"})
EX.append({"title": "LED TV on consumer-durable loan (zero-interest EMI), appliance dealer, Lucknow", "scale": "scale.small", "state": "state.UP",
 "header": {"bill_type": "B2C retail invoice", "invoice_no": "SE/2627/1893", "date": "2026-12-08", "place_of_supply": "09-Uttar Pradesh",
            "financier": "NBFC (consumer durable loan)", "finance_do_number": "DO 7XXXXXXX", "emi_scheme": "8/0 zero-interest", "software": "Busy"},
 "lines": L7, "totals": T7,
 "notes": "Customer sees full price; EMIs sum to the financed amount. The NBFC deducts dealer subvention (DBD 3% = ₹660) from disbursement — this is a dealer cost, not a discount on the customer invoice (GST position on subvention varies — verify). ₹499 file charge is billed by the NBFC with 18% GST to the customer, not by the dealer."})
