import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from c05_common import ELEMENTS
import c05_part1, c05_part2, c05_part3, c05_part4  # noqa

ROOT = Path(str(__import__("pathlib").Path(__file__).resolve().parents[3]))
reg = json.loads((ROOT / "modules/_registry.json").read_text())
registry_chg = list(reg["universal_charges"].keys())

ADDED = ["chg.payment_received", "chg.sales_return_adjusted", "chg.voucher_redemption", "chg.cancellation_fee",
         "chg.price_escalation", "chg.savings_display", "chg.octroi_lbt_legacy", "chg.pre_gst_tax_legacy",
         "chg.kerala_flood_cess_legacy"]

CONV = {
  "stages": {
    "line_pre_tax": "Applied on each line before tax (line discounts, free qty, carry bag as its own line).",
    "invoice_pre_tax": "Applied at invoice level before tax; taxable — must be apportioned to lines/rate groups (freight, P&F, invoice discount).",
    "tax": "GST heads and legacy taxes computed on taxable value.",
    "post_tax_charge": "Separate supply by a different supplier or own-rate service shown after the goods tax block (platform/convenience fee with its own GST).",
    "below_the_line": "After grand total; never part of taxable value (TCS, previous balance, advance, deposits, credit notes, retention).",
    "settlement": "Payment-side lines (round off, paid, tips, voucher, change).",
    "memo": "Printed for information (MRP, savings, TDS memo, samples).",
    "post_supply": "Raised later on a credit/debit note or supplementary invoice (rate difference, interest, LD, escalation)."
  },
  "pipeline": [
    {"step": 1, "name": "Line gross", "formula": "gross_i = qty_i * rate_i (normalise per-10g/per-qtl/per-100 rate units first)", "elements": ["chg.base_price"]},
    {"step": 2, "name": "Line discounts", "formula": "net_i = gross_i * Π(1 - d_k/100) for compound discounts; minus flat line discounts; free qty adds quantity at zero value", "elements": ["chg.trade_discount", "chg.quantity_discount", "chg.scheme_discount", "chg.festive_offer_discount", "chg.free_goods"]},
    {"step": 3, "name": "Invoice-level discounts (pre-tax)", "formula": "apportion D to lines: D_i = D * net_i / Σnet; net_i -= D_i", "elements": ["chg.special_discount", "chg.cash_discount", "chg.coupon_discount", "chg.loyalty_redemption"]},
    {"step": 4, "name": "Taxable incidental charges", "formula": "apportion C (freight, P&F, insurance, loading, handling...) to lines by value: C_i = C * net_i / Σnet; taxable_i = net_i + C_i (or show charge as its own line at the principal/highest rate)", "elements": ["chg.freight_outward", "chg.packing_forwarding", "chg.insurance_transit", "chg.loading", "chg.unloading", "chg.hamali_labour", "chg.handling", "chg.delivery_charge", "chg.installation", "chg.service_charge", "chg.surcharge"]},
    {"step": 5, "name": "Taxable value per line / rate group", "formula": "TV_r = Σ taxable_i where rate_i = r", "elements": []},
    {"step": 6, "name": "GST", "formula": "intra: CGST_r = SGST_r (or UTGST_r) = TV_r * r/2/100; inter/SEZ/export with tax: IGST_r = TV_r * r/100; round to paise per line or per rate group", "elements": ["chg.cgst", "chg.sgst", "chg.utgst", "chg.igst"]},
    {"step": 7, "name": "Cess / non-GST levies", "formula": "historic compensation cess on TV (not on GST); non-GST taxes charged by supplier are themselves part of TV (sec 15(2)(a))", "elements": ["chg.compensation_cess_legacy", "chg.kerala_flood_cess_legacy"]},
    {"step": 8, "name": "Own-rate charges of other suppliers / separate services", "formula": "fee + GST at fee's own rate, shown as separate block", "elements": ["chg.platform_fee", "chg.convenience_fee", "chg.emi_processing_fee"]},
    {"step": 9, "name": "Invoice value", "formula": "INV = Σ TV + Σ GST + cess (+ own-rate fees with their tax)", "elements": []},
    {"step": 10, "name": "Income-tax TCS", "formula": "TCS = INV * tcs_rate (practice: on value incl. GST — verify); added below the line", "elements": ["chg.tcs_income_tax"]},
    {"step": 11, "name": "Round off", "formula": "GT = round_half_up(INV + TCS); R/O = GT - (INV + TCS), |R/O| ≤ 0.50", "elements": ["chg.round_off"]},
    {"step": 12, "name": "Grand total", "formula": "GT (amount in words must match)", "elements": []},
    {"step": 13, "name": "Memo deductions and settlement", "formula": "net_payable = GT - advance - credit notes - TDS(memo) - GST TDS(memo) - retention - SD - LD + previous balance - paid", "elements": ["chg.advance_adjusted", "chg.credit_note_adjusted", "chg.tds_income_tax", "chg.gst_tds", "chg.retention_money", "chg.security_deposit_deduction", "chg.liquidated_damages", "chg.previous_balance", "chg.payment_received", "chg.voucher_redemption", "chg.exchange_buyback"]}
  ],
  "discount_timing_rules": [
    {"case": "Discount on invoice at/before supply", "effect": "reduces taxable value", "basis": "sec 15(3)(a)", "confidence": "statutory"},
    {"case": "Discount after supply, agreed beforehand, linked to invoices, buyer reverses ITC", "effect": "GST credit note under sec 34 reduces output tax", "basis": "sec 15(3)(b), 34", "confidence": "statutory"},
    {"case": "Discount after supply not meeting 15(3)(b)", "effect": "financial/commercial credit note; taxable value unchanged", "basis": "sec 15(3)(b)", "confidence": "statutory"},
    {"case": "Conditional cash discount printed as a term ('2% if paid in 7 days')", "effect": "not deducted on invoice; when earned, credit note — with GST if 15(3)(b) satisfied (printed term treated as pre-agreement in practice)", "basis": "sec 15(3)(b)", "confidence": "verify"},
    {"case": "Discount printed after GST total", "effect": "post-tax reduction of amount payable; does not reduce taxable value unless tax recomputed", "basis": "Rule 46 presentation", "confidence": "common_practice"},
    {"case": "Exchange/buyback shown as discount", "effect": "invalid — barter; taxable value is full price", "basis": "Rule 27", "confidence": "statutory"},
    {"case": "Pending legislative change", "effect": "56th GST Council (Sep 2025) recommended removing the pre-agreement requirement for post-sale discounts and linking them to sec 34 credit notes — check whether enacted before relying", "basis": "GST Council recommendation", "confidence": "verify"}
  ],
  "tax_inclusive_back_calculation": {
    "single_rate": "taxable = P_incl / (1 + r/100); tax = P_incl - taxable; CGST = SGST = round(tax/2, 2); adjust taxable so taxable + CGST + SGST = P_incl",
    "tax_fraction": "tax = P_incl * r / (100 + r)  (18% -> 15.2542%; 5% -> 4.7619%; 40% -> 28.5714%; 3% -> 2.9126%)",
    "discount_on_inclusive_price": "P_incl_net = MRP * (1 - d/100); then back-calculate",
    "mixed_basket": "back-calculate per line at its own rate, never on basket total",
    "pharma_margin_chain": "PTR ≈ MRP_ex_GST * (1 - 0.20); PTS ≈ PTR * (1 - 0.10) (common trade convention, verify per company)",
    "retail_margin_on_mrp": "dealer_price_ex_tax = MRP/(1+r) * (1 - margin)",
    "worked_example": {"MRP": 118.0, "rate_pct": 18, "sold_at_incl": 110.0, "taxable": 93.22, "CGST": 8.39, "SGST": 8.39, "check": "93.22 + 8.39 + 8.39 = 110.00"},
    "confidence": "statutory"
  },
  "rounding_rules": {
    "line_amount": "paise (2 decimals); qty may have 3 decimals (kg/g), rate up to 4 decimals in pharma/steel",
    "tax": "computed per line or per rate group to paise; Rule 46 requires rate and amount of tax per item and allows a consolidated tax summary — sum of per-line tax may differ from tax on summed value by a few paise",
    "invoice_total": "rounded to nearest rupee with a round-off line (|R/O| ≤ ₹0.50); some POS round to ₹1 always up or to nearest ₹5/₹10 for cash",
    "tolerances": "Validation tolerance: ±₹1 between computed and printed totals (GST portal / e-invoice validations allow about ±₹1 at item/total level — verify current IRP limits); ±₹0.01 per line tax",
    "statutory_rounding": "CGST Act sec 170 rounds tax, interest, penalty etc. payable to the nearest rupee (applies to returns/payments; verify scope)",
    "income_tax_tds_tcs": "TDS/TCS amounts conventionally rounded to the nearest rupee",
    "half_rule": "round half up (0.50 -> 1.00) is the dominant convention; Tally default 'normal rounding' to 1",
    "confidence": "verify"
  },
  "mixed_rate_invoices": {
    "composite_supply": "Two or more supplies naturally bundled, supplied together in the ordinary course, one being principal (sec 2(30)); taxed at principal supply's rate (sec 8(a)). Illustration: goods packed and transported with insurance — goods principal.",
    "mixed_supply": "Two or more individual supplies for a single price that are not naturally bundled (sec 2(74)); taxed at the highest rate among them (sec 8(b)). Illustration in the Act: a gift pack of sweets, chocolates, cakes, dry fruits, aerated drinks and fruit juices for a single price.",
    "freight_apportionment": "When one freight/P&F/insurance amount covers lines at different rates: apportion proportionately to taxable value of lines (most common; Tally 'appropriate by value'), or by quantity/weight when contract says so; conservative alternative charges it at the highest rate on the invoice. Keep the method consistent.",
    "flat_discount_apportionment": "Invoice-level flat discount apportioned by line value before tax.",
    "exempt_plus_taxable": "Invoice-cum-bill of supply allowed for taxable + exempt supplies to unregistered persons; freight on exempt goods follows exempt status when composite.",
    "worked_example": {
      "lines": [
        {"desc": "Item A", "qty": 10, "rate": 1000, "gross": 10000, "trade_disc_pct": 10, "net": 9000, "gst_pct": 18},
        {"desc": "Item B", "qty": 20, "rate": 520, "gross": 10400, "trade_disc_pct": 5, "net": 9880, "gst_pct": 5}
      ],
      "freight": 1888, "freight_split": {"Item A": 900, "Item B": 988},
      "taxable": {"18%": 9900, "5%": 10868, "total": 20768},
      "tax": {"CGST 9%": 891.0, "SGST 9%": 891.0, "CGST 2.5%": 271.70, "SGST 2.5%": 271.70, "total": 2325.40},
      "invoice_value_before_round_off": 23093.40, "round_off": -0.40, "grand_total": 23093.00
    },
    "confidence": "statutory"
  },
  "multi_currency": {
    "goods": "Rule 34(1) CGST Rules: exchange rate for taxable goods = rate notified by CBIC under sec 14 of the Customs Act for the date of time of supply (fortnightly customs notification; export rate for exports).",
    "services": "Rule 34(2): rate determined as per generally accepted accounting principles on the date of time of supply (RBI reference rate / bank TT rate commonly used).",
    "export_invoice": "Shows FOB/CIF in foreign currency and INR equivalent; shipping bill uses customs export rate; e-BRC realisation may differ — difference is forex gain/loss, not GST value change.",
    "imports": "Bill of entry assessable value at customs import rate; IGST on imports computed on assessable value + BCD + SWS (+ other duties).",
    "confidence": "verify"
  },
  "credit_period_and_interest": {
    "terms": ["dhara (credit period in days, Surat/Mumbai/Ahmedabad textile and grain trade)", "mitti / muddat (credit days in some trades — verify regional usage)", "net 30 / 45 / 60", "due date = bill date + credit days"],
    "interest_conventions": ["simple interest per month (1%, 1.5%, 2% p.m.) from due date — byaj", "per annum footer clauses (18%, 21%, 24% p.a.)", "traditional khata 'byaj' computed on daily balance product ('jamakharch byaj' / 'vyaj ganatri') — verify", "MSMED Act sec 16: compound interest with monthly rests at three times the RBI bank rate after 45 days for micro/small suppliers"],
    "formula_simple": "I = P * r_pa * days / 365  |  I = P * r_pm * months",
    "formula_product_method": "I = Σ(balance_d * days_d) * r_pa / 36500",
    "gst": "Interest on delayed payment of consideration is taxable at the principal supply's rate (sec 15(2)(d)); usually billed by debit note.",
    "confidence": "common_practice"
  },
  "kacha_and_estimate_bills": {
    "description": "Kacha bill / chithi / parchi / estimate: informal memo used by nano/micro traders, mandis, jewellers and contractors, sometimes alongside a pakka (tax) bill.",
    "traits": ["no GSTIN or 'estimate' / 'kacha' / 'rough' printed", "no tax columns; rate often tax-inclusive or tax ignored", "round-figure totals; kasar used to round down", "previous balance (baaki), jama and running balance printed", "local-language headings and numerals, religious header ('Shree', 'Shubh Labh', 'उ')", "bhada/hamali/dharmada at the bottom after the goods total", "units like bori, katta, peti, nag, man, maund", "dates in Vikram Samvat or with tithi in some trades"],
    "detection": ["absence of GSTIN + HSN + tax lines", "'estimate', 'kacha', 'kachcha', 'rough', 'चिट्ठी', 'पर्ची', 'અંદાજ'"],
    "risk_flags": ["Kacha bill accompanying a pakka bill with lower value -> possible under-invoicing", "Estimate is not a tax invoice; buyer cannot take ITC"],
    "parsing": "Treat goods total as the kacha sale value; do not compute GST; treat charges after the total as add-ons; separate previous balance and payments.",
    "confidence": "common_practice"
  },
  "below_the_line_items": ["chg.tcs_income_tax", "chg.previous_balance", "chg.advance_adjusted", "chg.credit_note_adjusted", "chg.deposit_refundable", "chg.retention_money", "chg.security_deposit_deduction", "chg.dharmada_charity", "chg.reimbursement_pure_agent", "chg.stamp_duty", "chg.registration_fee", "chg.empty_return_credit", "chg.sales_return_adjusted", "chg.exchange_buyback"],
  "never_in_taxable_value": ["chg.mrp", "chg.savings_display", "chg.tds_income_tax", "chg.gst_tds", "chg.gst_tcs", "chg.tcs_income_tax", "chg.round_off", "chg.tips_gratuity", "chg.payment_received", "chg.voucher_redemption"],
  "composition_and_bill_of_supply": "Composition taxpayers issue a bill of supply with the legend 'composition taxable person, not eligible to collect tax on supplies' and show no tax; charges still add to the bill value. Exempt-only suppliers also issue bills of supply.",
  "other_worked_examples": [
    {"title": "Scrap sale with TCS", "taxable": 100000, "IGST_18": 18000, "invoice_value": 118000, "TCS_1pct_on_incl_GST": 1180, "grand_total": 119180, "note": "TCS base incl. GST is common practice — verify; GST TDS on metal scrap (B2B) may also apply on the buyer side."},
    {"title": "Late payment interest debit note", "overdue_principal": 50000, "rate_pa": 18, "days": 45, "interest": 1109.59, "gst_18_at_principal_rate": 199.73, "debit_note_total": 1309.32, "note": "Some suppliers treat interest as GST-inclusive; contract decides."},
    {"title": "Government works RA bill deductions", "taxable": 1000000, "IGST_18": 180000, "invoice_value": 1180000, "gst_tds_2pct": 20000, "it_tds_194C_2pct": 20000, "net_receivable_before_retention": 1140000},
    {"title": "Mandi kacha bill (pakka arhat buyer bill)", "lines": "10 bori x ₹2,450 = 24,500", "charges": {"bhada": 300, "hamali": 100, "dharmada": 25}, "kul": 24925, "pichhla_baaki": 12000, "kul_baaki": 36925, "jama": 20000, "baaki": 16925}
  ]
}

for e in ELEMENTS:
    for rx in e["detect"]["regex"]:
        re.compile(rx)

ids = [e["id"] for e in ELEMENTS]
assert len(ids) == len(set(ids)), [i for i in ids if ids.count(i) > 1]
missing = [i for i in registry_chg if i not in ids]
assert not missing, missing
extra = [i for i in ids if i not in registry_chg]
assert sorted(extra) == sorted(ADDED), (extra, ADDED)

# order: registry order then additions
order = {i: n for n, i in enumerate(registry_chg + ADDED)}
ELEMENTS.sort(key=lambda e: order[e["id"]])

out = {"module": "universal_charges", "version": "1.0.0", "as_of": "2026-12-16",
       "note": "Cross-industry charges, discounts, deductions, adjustments and tax heads. calc.stage values are defined in computation_conventions.stages. Facts marked 'verify' must be checked before relying.",
       "added_ids": ADDED,
       "charge_elements": ELEMENTS,
       "computation_conventions": CONV}
(ROOT / "modules/05_universal_charges.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("elements", len(ELEMENTS), "verify", sum(1 for e in ELEMENTS if e["tax_treatment"]["confidence"] == "verify"))
