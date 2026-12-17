import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helpers import *
from fmcg_a import V, C, F, TOP, SUBSEGMENTS, HSN, H, L
from fmcg_b import CH
from fmcg_ex import EX

R = lambda x: f"rule.{V}.{x}"
K = lambda x: f"comp.{V}.{x}"

UNIV = ["chg.base_price", "chg.mrp", "chg.trade_discount", "chg.cash_discount", "chg.quantity_discount", "chg.scheme_discount", "chg.special_discount",
        "chg.free_goods", "chg.rate_difference", "chg.turnover_discount", "chg.freight_outward", "chg.freight_inward", "chg.loading", "chg.unloading",
        "chg.hamali_labour", "chg.delivery_charge", "chg.late_payment_interest", "chg.bank_charges", "chg.round_off", "chg.previous_balance",
        "chg.credit_note_adjusted", "chg.advance_adjusted", "chg.deposit_refundable", "chg.empty_return_credit", "chg.sample_free", "chg.damage_deduction",
        "chg.shortage_deduction", "chg.platform_fee", "chg.cgst", "chg.sgst", "chg.utgst", "chg.igst", "chg.tds_income_tax", "chg.gst_tcs",
        "chg.tax_inclusive_adjustment", "chg.coupon_discount", "chg.festive_offer_discount", "chg.packing_material", "chg.insurance_transit"]

COMPUTE = [
  step(1, "Units", "total_units = qty_cases × upc + qty_units; dispatched_units = total_units + free_qty", "total_units"),
  step(2, "Rate selection by buyer role", "rate = PTSS (super stockist) | PTD (distributor) | PTS/PTW (wholesaler) | PTR (retailer) | MT cost price (PO) | CSD price", "billing_rate"),
  step(3, "Price ladder back-calc (validation)", "PTR = MRP × (1 − rm%) / (1 + gst%); PTD = PTR / (1 + dm%); PTSS = PTD / (1 + ssm%)", "expected_rates"),
  step(4, "Gross", "gross = total_units × billing_rate (free units at 0)", "gross_amount"),
  step(5, "On-invoice scheme", "scheme = gross × sch% | units × ₹/unit | slab(bill_value)", "scheme_disc_amt"),
  step(6, "Trade / special / key-account discount", "td = (gross − scheme) × td%", "trade_disc_amt"),
  step(7, "Bill-level value scheme apportioned", "value_disc_line = value_disc × line_net / Σ line_net (per GST rate)", "value_disc_line"),
  step(8, "On-invoice cash discount (cash bills only)", "cd = (gross − scheme − td − value_disc) × cd%", "cd_amt"),
  step(9, "Taxable value", "taxable = gross − scheme − td − value_disc − cd (+ freight if charged by supplier, composite)", "taxable_value"),
  step(10, "GST by rate", "intra: CGST = SGST = taxable × rate/2 ; inter: IGST = taxable × rate (rates 0/5/18/40)", "tax_amounts"),
  step(11, "Rate-wise summary", "Σ taxable and Σ tax per GST rate (DMS prints a tax summary table)", "rate_summary"),
  step(12, "Invoice total and round-off", "total = Σ taxable + Σ tax; round_off = round(total) − total (|round_off| ≤ 0.50)", "invoice_total"),
  step(13, "Below-invoice items (not part of value)", "+ crate deposit + previous outstanding − credit notes adjusted − advance = amount payable", "amount_payable"),
  step(14, "Withholding at payment", "TDS 194Q/393 0.1% by buyer > ₹10 cr turnover on purchases above ₹50 L; GST TCS 0.5% if sold via ECO", "net_receivable"),
  step(15, "Period-end claims", "CN_gst = QPS/target/price-protection where 15(3)(b) met; CN_financial otherwise; sec 34 CN for returns", "claim_credit_notes"),
  step(16, "Net rate & margin analytics", "net_rate = (taxable − later_CNs) / dispatched_units; margin% = (MRP_ex_tax − net_rate)/MRP_ex_tax", "net_rate"),
]

DOCS = [
  doc("doc.tax_invoice", "every primary/secondary B2B sale and B2C sale by regular dealers"),
  doc("doc.e_invoice_irn", "supplier AATO > ₹5 cr: B2B invoices, CNs, DNs (IRN + QR); report within 30 days if AATO ≥ ₹10 cr"),
  doc("doc.e_way_bill", "movement > ₹50,000 inter-state; intra-state per state limit; van stock on challan basis"),
  doc("doc.delivery_challan", "van load-out, stock sent on approval/consignment, C&F stock movement without sale", False),
  doc("doc.stock_transfer_challan", "plant → depot within same state (same GSTIN)", False),
  doc("doc.branch_transfer_invoice", "plant → depot/C&F in another state (distinct person, IGST)"),
  doc("doc.purchase_order", "modern trade, CSD, institutional and company-to-SS indents", False),
  doc("doc.goods_receipt_note", "MT/DC receipt; distributor GRN of primary stock — payment basis in MT"),
  doc("doc.dispatch_advice", "ASN to MT chains before delivery", False),
  doc("doc.credit_note", "returns (sec 34), schemes/QPS/price protection (15(3)(b)), financial CNs"),
  doc("doc.debit_note", "MT deductions (shortage, penalty), rate increase, retailer debit for damage", False),
  doc("doc.bill_of_supply", "composition wholesalers/retailers; exempt-only supplies"),
  doc("doc.estimate_kacha_bill", "nano/informal sub-wholesale and rural trade", False),
  doc("doc.cash_memo", "small cash sales by unregistered traders", False),
  doc("doc.statement_of_account", "monthly outstanding & claim ledger reconciliation with company and retailers", False),
  doc("doc.lorry_receipt", "primary movement by transporter", False),
  doc("doc.ledger_khata", "retailer udhaar with distributor/wholesaler", False),
  doc("doc.marketplace_settlement", "e-B2B and quick-commerce payouts", False),
  doc("doc.tds_certificate", "194Q/393 TDS deducted by large buyers/MT", False),
  doc("doc.receipt_voucher", "advance received from retailer/distributor (cheque with order)", False),
  doc("doc.pod", "proof of delivery signed by outlet / DC", False),
  doc("doc.loading_slip", "picking/loading sheet per beat", False),
]

TAXES = [
  tax("tax.gst.cgst", "intra-state sale"), tax("tax.gst.sgst", "intra-state sale"), tax("tax.gst.utgst", "intra-UT sale (CH, LD, AN, DH, LA)"),
  tax("tax.gst.igst", "inter-state primary sales, stock transfers to other-state depots, SEZ"),
  tax("tax.gst.compensation_cess", "legacy only: aerated drinks, tobacco, pan masala invoices before 1 Feb 2026 (and other goods before 22 Sep 2025)", "Abolished — flag if present on invoices dated on/after 1 Feb 2026"),
  tax("tax.excise.central_tobacco", "cigarettes/tobacco carried by FMCG distributors", "Outside GST; embedded in price"),
  tax("tax.cess.health_security_pan_masala", "pan masala", "Outside GST"),
  tax("tax.gst.tcs_sec52", "sales via e-commerce operators (e-B2B marketplace model, quick commerce)"),
  tax("tax.it.tds", "194Q / 2025 Act sec 393 by large buyers; 194H/194C on C&F/SS commission; 194R on business perquisites (free gifts to retailers > ₹20,000 — verify)"),
  tax("tax.gst.rcm", "GTA freight paid by distributor/company where GTA opts 5% RCM"),
]

COMPLIANCE = [
  comp(K("legal_metrology_mrp"), "Legal Metrology (Packaged Commodities) Rules — MRP, net qty, unit sale price, manufacturer/importer details",
       "every pre-packaged retail SKU", "No sale above MRP; MRP incl. all taxes; unit sale price declaration on pack; stickering of revised MRP only as permitted (GST 2.0 transition — verify dates).", "statutory"),
  comp(K("fssai_licence"), "FSSAI licence/registration and number on invoice", "food products at every tier (manufacturer, distributor, wholesaler, retailer)",
       "Distributors/wholesalers need FSSAI licence (state/central by turnover); FSSAI number to be printed on invoices/cash memos (FSSAI direction — verify date).", "verify"),
  comp(K("best_before_shelf_life"), "Best-before / expiry controls", "food, personal care", "Sale of expired food is an offence under FSS Act; remove from shelf; destroy with record.", "statutory"),
  comp(K("sec15_3_discounts"), "Sec 15(3) CGST Act — discounts", "all schemes and credit notes",
       "(a) before/at supply and recorded on invoice → excluded; (b) after supply → excluded only if agreement pre-exists, linked to invoices, and recipient reverses attributable ITC (sec 34(2) as amended — verify).", "statutory"),
  comp(K("sec34_cn_timeline"), "Credit note time limit", "GST-bearing CNs", "Issue by 30 Nov following the FY of supply, or annual return date if earlier.", "statutory"),
  comp(K("einvoice"), "E-invoicing", "AATO > ₹5 cr", "B2B invoices/CNs/DNs need IRN; e-way bill can be generated from IRN.", "statutory"),
  comp(K("eway_bill"), "E-way bill", "goods movement above threshold", "Inter-state > ₹50,000; intra-state per state notification (see 06_states); van-sales on delivery challan.", "statutory"),
  comp(K("hsn_digits"), "HSN on invoice", "all tax invoices", "4 digits if AATO ≤ ₹5 cr, 6 digits above; DMS master must carry correct HSN post GST 2.0 rate changes.", "statutory"),
  comp(K("tobacco_cotpa"), "COTPA — tobacco sale restrictions", "distributors/retailers handling cigarettes/gutkha",
       "No sale to minors, not within 100 yards of educational institutions; gutkha/pan masala with tobacco banned in many states under FSS regulations — see vert.tobacco_pan_masala.", "statutory"),
  comp(K("plastic_epr"), "Plastic packaging EPR", "brand owners/importers", "EPR registration on CPCB portal; obligations on multi-layered packaging; not on distributor bills but in brand cost.", "statutory"),
  comp(K("competition_mrp_resale"), "Resale price maintenance / trade practice", "company-distributor agreements", "Competition Act scrutiny of RPM and exclusive territories (verify current CCI stance).", "verify"),
  comp(K("msme_45_days"), "MSMED Act 45-day payment", "company/MT paying MSE distributors and suppliers", "Payment within 45 days (agreed) else interest at 3× bank rate; IT disallowance 43B(h).", "statutory"),
  comp(K("csd_supply"), "CSD supply terms", "suppliers to Canteen Stores Department", "Rate contract, CSD price list, GST refund concession for CSD (verify current notification).", "verify"),
  comp(K("194r_gifts"), "TDS on business perquisites (194R)", "gifts/incentives in kind to retailers/distributors (trips, gold coins, appliances) > ₹20,000 per year",
       "Company deducts 10% (1961: 194R; 2025 Act sec 393 table — verify sl. no.).", "verify"),
]

SCALES = {
  "scale.nano": "Village sub-wholesaler or one-man sub-stockist: buys from distributor/wholesaler in cash, sells to 20–50 village shops by dozen, ladi (strip of sachets), bandal and peti; hand-written kacha parchi on carbon pad or nothing at all, no GST registration (turnover < ₹40 L), no HSN, no batch. Schemes reach him only as 'free maal'. Credit tracked in bahi-khata; payment weekly at haat day. Prints/omits: omits GSTIN, tax, HSN, batch, MRP; shows net rate per dozen and running baki.",
  "scale.micro": "Small town distributor or wholesaler (₹40 L–₹5 cr): Vyapar, Marg ERP, Busy or Tally with a dot-matrix/thermal printer; may be composition (bill of supply, 1%) if only B2C/unregistered retail customers. Prints PTR, MRP, scheme %, free qty, GST rate-wise; HSN 4-digit; FSSAI number; e-way bill only for bigger lots. Company DMS mandated for primary-linked distributors even at this size.",
  "scale.small": "Urban redistribution stockist (₹5–50 cr): company DMS (e.g. Bizom, Botree, FieldAssist, Salesforce CG — verify names per company) linked to salesman handhelds; bills per beat with outlet codes; e-invoice once AATO > ₹5 cr; separate series per principal; claims filed monthly from DMS; Tally/Marg for accounts. Prints batch, MRP, PTR, scheme codes, CD terms, outstanding.",
  "scale.medium": "Multi-principal distributor / super stockist / MT vendor (₹50–500 cr): ERP (Tally Prime + DMS, Busy, Marg, GoFrugal for wholesale, or SAP B1), van fleet, e-invoice, e-way bill API, EDI/portal with MT chains (PO, ASN, GRN), automated claims, 194Q TDS deduction on company payments.",
  "scale.large": "Regional FMCG brand / large C&F / national distributor (₹500–2,000 cr): SAP/Oracle/Microsoft Dynamics, own DMS, multi-state GSTINs, depots, stock transfers, scheme engine, trade-spend accruals, IRN at volume, automated sec 15(3)(b) CN workflows.",
  "scale.enterprise_listed": "Listed FMCG company (HUL/ITC/Nestle/Dabur-type): SAP S/4HANA with country-wide depot GSTINs, C&F network, DMS for thousands of distributors, eB2B retailer app, MT key accounts on EDI, CSD rate contracts, e-invoice for every B2B document, Ind AS 115 trade-spend netting (schemes shown as reduction of revenue), audit of claims, EPR compliance. Invoices print 8-digit HSN, IRN QR, batch/MFG/BBD, scheme codes; secondary visibility via DMS.",
  "scale.government": "PDS/cooperative/CSD/CPC procurement: rate contracts, tender-based supplies, indent-wise invoices; GST TDS 2% sec 51 applies where buyer is a notified govt entity and contract > ₹2.5 L.",
}

ROLES = {
  "role.brand_owner": "Bills SS/distributors at PTSS/PTD ex-depot; stock transfers to depots at OMV/cost+10%; issues scheme/claim CNs; receives MT listing/display invoices.",
  "role.c_and_f_agent": "Never bills the goods in own name — operates company GSTIN invoices; bills company commission/handling/rent at 18%.",
  "role.super_stockist": "Buys at PTSS, sells same SKU at PTS/PTD to sub-stockists by full case; earns 2–5%; claims transport subsidy and SS commission.",
  "role.distributor": "Buys at PTD, sells same SKU at PTR to retailers (or PTW to wholesalers) by beat; passes schemes, claims them back; same soap bar: PTD ₹22.10 → PTR ₹23.70 (ex-tax) for MRP ₹28 at 5%.",
  "role.sub_distributor": "Sub-stockist in rural pockets: buys at PTS from SS/distributor, sells at PTR or slightly above to village shops; often composition/unregistered.",
  "role.wholesaler": "Buys at PTW/PTS or net rate after schemes; sells to small retailers at 'net rate + small markup' per dozen/case; cash-heavy, quick turnover; may sell below PTR (scheme arbitrage).",
  "role.retailer": "Buys at PTR; sells at or below MRP; B2C tax invoice/bill of supply/cash memo; earns display incentives and retailer schemes.",
  "role.retailer+role.distributor": "Retail-cum-distributor: retail counter at MRP and distribution at PTR from one GSTIN; keep separate series; company forbids claiming retailer schemes on own retail.",
  "role.institutional_supplier": "Supplies HoReCa/institutional/CSD at contract price; no trade schemes; PO-based.",
  "role.trader_stockist": "Non-authorised trader buying from wholesalers/e-B2B for arbitrage; net-rate billing, often no batch control.",
}

STATES = [
  sv("state.MH", "Mumbai wholesale hub Masjid Bunder/Dana Bunder; 'peti' for case, 'line' for beat; LBT and octroi abolished (legacy invoices pre-2017 show them). Intra-state e-way bill limit higher than ₹50k (₹1 L — verify).", ["peti", "line", "khoka"], "verify"),
  sv("state.GJ", "Ahmedabad Kalupur/Madhupura wholesale; 'vatav' for discount, 'kasar' for round-down, 'padtar' for landing cost; intra-state e-way bill exempt for most goods (verify current).", ["vatav", "kasar", "padtar", "peti"], "verify"),
  sv("state.DL", "Sadar Bazar / Khari Baoli wholesale; heavy inter-state supply to UP/HR; 'thok', 'khula maal'.", ["thok", "khula"]),
  sv("state.UP", "Super-stockist model dominant for upcountry; rural sub-stockists; intra-state e-way bill ₹50k (verify); bills often in Hindi; 'baaki', 'udhaar'.", ["baaki", "udhaar", "thok"], "verify"),
  sv("state.BR", "Sub-stockist heavy; cash trade; haat-day collections; many unregistered sub-wholesalers.", ["haat", "baaki", "ladi"]),
  sv("state.WB", "Burrabazar Kolkata redistributes to NE and Bihar; Bengali bills 'chhar' (discount), 'joma' (credit), 'baki'; Kolkata hub for NE logistics.", ["chhar", "joma", "baki", "maal"]),
  sv("state.AS", "Guwahati Fancy Bazar hub for NE; super stockists serve NE states; higher freight in PTR; special-category registration threshold ₹20 L for goods? Assam opted ₹40 L — verify.", ["fancy bazar"], "verify"),
  sv("state.AR", "Inner Line Permit needed for outside salesmen; special category; long transit; e-way bill validity issues on hill roads.", ["ILP"], "verify"),
  sv("state.NL", "ILP; super stockist model; special-category threshold; multiple checkposts (unofficial levies reported — not on bills).", ["ILP"], "verify"),
  sv("state.MZ", "ILP; supplies via Silchar; special category threshold.", ["ILP"], "verify"),
  sv("state.MN", "ILP (from 2019); supply disruptions; special category.", ["ILP"], "verify"),
  sv("state.TR", "Supplies via Assam; special category; services threshold ₹10 L.", [], "verify"),
  sv("state.ML", "Special category; Shillong distributor hub.", [], "verify"),
  sv("state.SK", "Special category; via Siliguri (WB); hill freight.", [], "verify"),
  sv("state.TN", "Tamil DMS print allowed; 'thallupadi' discount, 'kadan' credit, 'petti' case; Chennai Parrys/Kothawal Chavadi wholesale; strong distributor associations (TNCPDA-type) influence margins.", ["thallupadi", "kadan", "petti", "kazhivu"]),
  sv("state.KA", "Bengaluru Chickpet/KR Market; Kannada 'riyayiti' discount, 'saala' credit; intra-state e-way bill ₹50k (verify).", ["riyayiti", "saala", "petti"], "verify"),
  sv("state.KL", "High MT and Gulf-returnee trade; 'kizhivu' discount, 'kadam' credit; Kerala Flood Cess (1%) applied Aug 2019–Jul 2021 on B2C — legacy only.", ["kizhivu", "kadam"], "verify"),
  sv("state.AP", "Telugu 'tagginpu' discount, 'appu' credit; Vijayawada wholesale hub.", ["tagginpu", "appu", "petti"]),
  sv("state.TS", "Hyderabad Begum Bazar/Osmangunj wholesale; Telugu/Urdu terms.", ["appu", "udhaar"]),
  sv("state.PB", "Punjabi 'chhot' discount, 'udhaar'; Ludhiana/Amritsar wholesale; supplies to J&K/HP.", ["chhot", "udhaar"]),
  sv("state.HR", "Gurugram quick-commerce dark stores; e-B2B penetration; 'thok'.", ["thok"]),
  sv("state.RJ", "Marwari trading families as distributors; 'kasar', 'bhav'; long rural beats; intra-state e-way bill limit (verify).", ["kasar", "bhav", "udhaar"], "verify"),
  sv("state.MP", "Indore Siyaganj wholesale hub serves MP; super stockists for tribal districts.", ["thok", "baaki"]),
  sv("state.CG", "Raipur hub; super stockist model; Chhattisgarhi/Hindi bills.", []),
  sv("state.JH", "Ranchi/Jamshedpur hubs; sub-stockist heavy.", []),
  sv("state.OD", "Odia 'rihati' discount; Cuttack/Bhubaneswar wholesale; super stockists for interior districts.", ["rihati"]),
  sv("state.HP", "Special category for composition limit? HP not special for ₹20 L goods (verify); hill freight; SS from Chandigarh/Parwanoo.", [], "verify"),
  sv("state.UK", "Haridwar/Pantnagar FMCG plants (area-based exemption legacy) ship by stock transfer to depots nationwide.", [], "verify"),
  sv("state.JK", "Supplies via Jammu; winter road closures; special category threshold; separate GST code 01.", [], "verify"),
  sv("state.LA", "UTGST; very long supply chain via Jammu/Manali; seasonal stocking; state code 38.", [], "verify"),
  sv("state.GA", "Konkani/Marathi terms; tourism-driven HoReCa demand; small state, few distributors.", ["peti"]),
  sv("state.CH", "UTGST (no SGST); Chandigarh hub for HP/PB/HR distribution.", []),
  sv("state.AN", "UTGST; island freight in landed cost; MRP compliance issues due to freight.", [], "verify"),
  sv("state.LD", "UTGST; supplies by ship from Kochi; very small trade.", []),
  sv("state.DH", "UTGST; Silvassa/Daman FMCG plants (legacy excise-free zone).", []),
  sv("state.PY", "Puducherry SGST (has legislature); Karaikal/Mahe/Yanam enclaves billed from TN/KL/AP distributors — inter-state IGST issues.", [], "verify"),
]

TERMS = [
  rt("peti", "hi_latn", F("qty_cases")), rt("khoka", "hi_latn", F("qty_cases")), rt("petti", "ta_latn", F("qty_cases")),
  rt("ladi", "hi_latn", F("qty_units")), rt("nag", "hi_latn", F("qty_units")), rt("bandal", "hi_latn", F("qty_cases")),
  rt("dajan", "hi_latn", F("qty_units")),
  rt("free maal", "hi_latn", C("bxgy_free_goods")), rt("muft", "hi_latn", C("bxgy_free_goods")), rt("ilavasam", "ta_latn", C("bxgy_free_goods")),
  rt("schem", "hi_latn", C("on_invoice_scheme")), rt("chhoot", "hi_latn", "chg.trade_discount"), rt("vatav", "gu_latn", "chg.trade_discount"),
  rt("sut", "mr_latn", "chg.trade_discount"), rt("chhar", "bn_latn", "chg.trade_discount"), rt("thallupadi", "ta_latn", "chg.trade_discount"),
  rt("riyayiti", "kn_latn", "chg.trade_discount"), rt("tagginpu", "te_latn", "chg.trade_discount"), rt("kizhivu", "ml_latn", "chg.trade_discount"),
  rt("rihati", "or_latn", "chg.trade_discount"), rt("chhot", "pa_latn", "chg.trade_discount"),
  rt("kasar", "gu_latn", "chg.round_off"), rt("nakad kasar", "hi_latn", C("cd_on_invoice")), rt("rokad vatav", "gu_latn", C("cd_on_invoice")),
  rt("bhav antar", "hi_latn", C("price_drop_protection")), rt("bhav fer", "gu_latn", C("price_drop_protection")),
  rt("kharab maal", "hi_latn", C("non_salable_return")), rt("date over", "hi_latn", C("non_salable_return")), rt("tuta-phuta", "hi_latn", C("non_salable_return")),
  rt("parat maal", "mr_latn", C("salable_return")), rt("wapsi", "hi_latn", C("salable_return")),
  rt("padta", "hi_latn", C("landing_cost")), rt("padtar", "gu_latn", C("landing_cost")), rt("thok bhav", "hi_latn", C("pts")),
  rt("dukandar rate", "hi_latn", C("ptr")), rt("company rate", "hi_latn", C("ptd")),
  rt("bhada", "hi_latn", C("secondary_freight")), rt("vandi vadagai", "ta_latn", C("secondary_freight")),
  rt("baaki", "hi_latn", F("previous_outstanding")), rt("udhaar", "hi_latn", F("credit_days")), rt("kadan", "ta_latn", F("credit_days")),
  rt("appu", "te_latn", F("credit_days")), rt("joma", "bn_latn", F("previous_outstanding")),
  rt("line", "mr_latn", F("beat")), rt("beat", "en", F("beat")), rt("DSR", "en", F("salesman")),
  rt("display ka paisa", "hi_latn", C("display_visibility_incentive")), rt("target bonus", "hi_latn", C("target_incentive")),
  rt("crate deposit", "en", C("crate_shell_deposit")), rt("canteen rate", "hi_latn", C("csd_rate_differential")),
]

DETECT = {
  "strong": ["PTR", "PTD", "PTSS", "PTS", "DLP", "scheme code", "free qty", "12+1", "QPS", "beat", "DSR", "outlet code", "RS code", "SS code", "back margin", "listing fee", "ASN", "GRN qty", "claim CN", "price protection"],
  "medium": ["MRP column next to rate", "case/units (CS/PC) quantities", "UPC", "batch + best before", "CD if paid within", "mixed GST 5/18/40", "rate-wise tax summary", "FSSAI no.", "EAN 890…"],
  "weak": ["dozen", "pcs", "carton", "scheme", "free"],
  "hsn_prefixes": ["0401", "0402", "0403", "0405", "0406", "0901", "0902", "0910", "1006", "1101", "1507", "1508", "1512", "1514", "1515", "1701", "1704", "1806", "1901", "1902", "1904", "1905", "2009", "2101", "2103", "2105", "2106", "2201", "2202", "2402", "2403", "2501", "3304", "3305", "3306", "3307", "3401", "3402", "3406", "3605", "3808", "4818", "9603", "9619"],
  "units": ["unit.case", "unit.carton", "unit.box", "unit.piece", "unit.dozen", "unit.pack", "unit.strip", "unit.bundle", "unit.kilogram", "unit.litre", "unit.gram", "unit.millilitre", "unit.bottle"],
  "negative": ["drug licence no. 20B/21B (→ pharma)", "Schedule H", "HUID", "net wt / gross wt for jewellery", "IMEI (→ electronics)", "freight per km (→ transport)", "room night", "consultation fee", "per sq ft"],
}

RULES = [
  rule(R("ladder_order"), "PTSS < PTD ≤ PTS ≤ PTR < MRP_ex_tax for the same SKU/batch/date", "error"),
  rule(R("ptr_le_mrp"), "PTR × (1 + gst%) ≤ MRP (retailer must have non-negative margin); flag if margin < 3% or > 40%", "error"),
  rule(R("mrp_back_calc"), "Expected PTR = MRP × (1 − rm%)/(1 + gst%); |PTR − expected| ≤ 2% for known margin policy", "warn"),
  rule(R("units_conversion"), "total_units = qty_cases × upc + qty_units (exact)", "error"),
  rule(R("free_qty_zero_value"), "Lines/units marked free have rate 0 or 100% discount; taxable value of free units = 0", "error"),
  rule(R("free_ratio"), "free_qty ≤ floor(billed_qty / X) × Y per scheme definition", "warn"),
  rule(R("line_math"), "taxable = gross − scheme − td − cd (±₹0.05 per line)", "error"),
  rule(R("gst_math"), "tax = taxable × rate (±₹0.02 per line, ±₹1 per invoice); CGST = SGST", "error"),
  rule(R("gst_rate_valid"), "GST rate ∈ {0, 5, 18, 40} for invoices dated ≥ 22 Sep 2025; 12/28 only on earlier invoices", "error"),
  rule(R("cess_after_feb26"), "No compensation cess on invoices dated ≥ 1 Feb 2026 (any FMCG item)", "error"),
  rule(R("aerated_40"), "HSN 2202 10 (aerated/sugared/caffeinated) taxed at 40% on/after 22 Sep 2025", "warn"),
  rule(R("round_off"), "|round_off| ≤ 0.50 and total = Σ taxable + Σ tax + round_off", "error"),
  rule(R("expiry_after_bill"), "expiry/best-before date > invoice date; warn if remaining shelf life < 30% (MT: < chain threshold)", "error"),
  rule(R("mfg_before_bill"), "mfg/packed date ≤ invoice date", "error"),
  rule(R("igst_intra"), "IGST used only when place of supply state ≠ supplier state; CGST+SGST/UTGST otherwise", "error"),
  rule(R("hsn_digits"), "HSN length ≥ 4 (AATO ≤ ₹5 cr) or ≥ 6 (AATO > ₹5 cr); e-invoice present when AATO > ₹5 cr and buyer is B2B", "warn"),
  rule(R("mt_po_match"), "MT invoice: PO no. present, invoice date ≤ PO expiry, qty ≤ PO qty, rate = PO cost price (±0.01)", "error"),
  rule(R("mt_grn_payment"), "MT payment = GRN-qty value − deductions; each deduction has matching CN/DN/tax invoice", "warn"),
  rule(R("cn_gst_condition"), "GST shown on scheme/QPS/target CN requires scheme reference dated before original invoices and invoice linkage; else expect financial CN without tax", "warn"),
  rule(R("cn_time_limit"), "GST-bearing CN date ≤ 30 Nov of FY following original invoice FY", "error"),
  rule(R("return_cap"), "Non-salable claims ≤ company cap % of secondary/purchases for period (typ. 0.5–1.5%)", "warn"),
  rule(R("composition_no_tax"), "Composition seller bill shows no GST and carries the 'composition taxable person' legend; no inter-state outward supply", "error"),
  rule(R("eway_threshold"), "E-way bill no. present when consignment value > ₹50,000 inter-state or > state intra-state limit", "warn"),
  rule(R("mrp_selling"), "Retail selling price ≤ MRP (Legal Metrology)", "error"),
  rule(R("fssai_on_food_invoice"), "Food-item invoice carries 14-digit FSSAI number of seller", "warn"),
]

EDGES = [
  "Two MRPs for one SKU after GST 2.0: stock packed before 22 Sep 2025 with old MRP + revised sticker; PTR differs by batch — match by batch, not SKU.",
  "Free goods of a different rate (buy 18% detergent get 5% soap): free item value zero; engine must not compute tax on it nor treat it as supply.",
  "Scheme discount shown on invoice but computed after GST (tax-inclusive scheme): some DMS apply scheme on MRP-incl price; back out to ex-tax before validating taxable value.",
  "Commercial CN vs GST CN in the same settlement — split by presence of tax lines; financial CN must not reduce GSTR-1 value.",
  "Distributor also runs retail counter (retail+distributor) — self-billing to own shop flagged by company DMS; one GSTIN, two series.",
  "C&F invoices carry company's name and GSTIN — the printer/operator is C&F; do not attribute sale to C&F.",
  "Van sales: stock moves on delivery challan; bills generated on the spot in retailer's state; e-way bill for van load if above limit.",
  "Modern trade pays less than invoice: shortage, damage, back margin, listing fee, penalty netted in a remittance advice; each needs separate document matching.",
  "QPS paid as free cases in next month's invoice: zero-value lines that relate to previous month's purchases.",
  "Composition wholesaler buying from regular distributor: pays GST, no ITC; his bill to retailer is a bill of supply without tax; landing cost includes GST.",
  "Tobacco/pan masala in FMCG distributor mix: 40% GST on RSP basis from 1 Feb 2026 — taxable value not the transaction value; plus excise/cess outside GST embedded.",
  "CSD supplies: price lower than trade; no trade schemes; GST concession refund to CSD — supplier invoice still at full rate.",
  "e-B2B app bills: invoice issued by the platform's trading entity, not the distributor; distributor sees a purchase order from platform.",
  "Price-drop protection for rate cuts: stock in trade compensated by CN; if GST rate fell, old ITC stays; CN must not carry GST at old rate unless 15(3)(b) met.",
  "Crate/bottle deposits appear below the total; not taxable unless forfeited.",
  "Kacha parchi + pakka bill mismatch: pakka bill shows partial quantity — a known evasion pattern; engine should flag parchi totals far above GST bill totals for the same party/date.",
]

SOURCES = [
  "CGST Act 2017 sec 15(3), sec 34 (as amended by Finance Act 2024/2025 — verify)",
  "CBIC Circular 92/11/2019-GST (sales promotion schemes, free goods, discounts)",
  "CBIC Circular 72/46/2018-GST (return of expired goods)",
  "CBIC Circular 212/6/2024-GST (evidence of ITC reversal for 15(3)(b) CNs — verify number)",
  "CBIC Circular 178/10/2022-GST (liquidated damages, penalties)",
  "GST rate notifications effective 22 Sep 2025 (GST 2.0) — check HSN-wise rate for each SKU",
  "Legal Metrology (Packaged Commodities) Rules 2011 and GST 2.0 MRP stickering advisory (dates — verify)",
  "FSSAI licensing & registration regulations; FSSAI direction on licence number on invoices (verify)",
  "CGST Rules 28, 30 (valuation between distinct persons), Rule 55 (delivery challan)",
  "Income-tax Act 2025 sec 393/394 tables (194Q, 194H, 194C, 194R, 194O equivalents)",
  "E-way bill state notifications for intra-state limits (06_states)",
  "CSD supplier guidelines and GST concession notification for CSD (verify)",
]

data = dict(TOP)
data.update({
  "subsegments": SUBSEGMENTS, "hsn_sac": HSN, "header_fields": H, "line_item_fields": L, "charge_elements": CH,
  "uses_universal_charges": UNIV, "computation_order": COMPUTE, "documents": DOCS, "taxes": TAXES, "compliance": COMPLIANCE,
  "scale_variations": SCALES, "role_variations": ROLES, "state_variations": STATES, "regional_terms": TERMS, "detection_signals": DETECT,
  "validation_rules": RULES, "example_invoices": EX, "edge_cases": EDGES,
  "related_verticals": ["vert.kirana_general_retail", "vert.tobacco_pan_masala", "vert.cosmetics_personal_care", "vert.dairy_poultry_fisheries_meat",
                        "vert.food_beverage_restaurants", "vert.ecommerce_marketplace_seller", "vert.pharma_medical_distribution", "vert.road_transport_gta",
                        "vert.warehousing_cold_storage_3pl", "vert.agro_processing", "vert.liquor_alcobev", "vert.government_supply_b2g"],
  "sources_to_verify": SOURCES,
})
sys.exit(write(V, data))
