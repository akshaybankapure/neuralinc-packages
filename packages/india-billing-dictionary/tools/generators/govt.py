import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2] / "tools/generators"))
from lib import V, r2, r0, gst_split, back_calc

v = V("government_supply_b2g")

# header
v.hf("buyer_org", "Buying organisation / department", "string", ["ministry", "department", "PSU", "office", "indenter"], req=True, ex=["CPWD Division 4", "Western Railway", "Zilla Parishad Pune", "Gram Panchayat Kherdi"])
v.hf("buyer_gstin_tds", "Buyer GSTIN (TDS deductor registration)", "code", ["GSTIN", "TDS GSTIN", "deductor GSTIN"], val="15-char; govt deductors register under gstreg.tds_deductor; PSU with regular GSTIN")
v.hf("tender_no", "Tender / bid / RFP number", "code", ["tender no", "NIT no", "bid no", "RFP no", "tender ID"], ex=["GEM/2026/B/6123456", "2026_PWD_123456_1", "IREPS tender 04261234"])
v.hf("contract_no", "Contract / supply order / work order no.", "code", ["contract no", "supply order", "SO no", "work order", "PO no", "GeM contract no"], req=True, ex=["GEMC-511687712345678", "WO/EE/PWD/2026/88"])
v.hf("contract_date", "Contract / order date", "date", ["SO date", "WO date", "order date"])
v.hf("contract_value_excl_gst", "Contract value excluding GST", "money", ["contract value", "order value", "PAC"], req=True, val="GST TDS applies if > ₹2,50,000 (excluding GST)")
v.hf("delivery_period", "Delivery / completion period", "string", ["DP", "delivery period", "completion period", "stipulated date"])
v.hf("extended_dp", "Extended DP (with/without LD)", "string", ["extension", "EOT", "DP extension"])
v.hf("consignee", "Consignee / receiving officer", "string", ["consignee", "receiving officer", "stores", "ship to"])
v.hf("ddo_pao_code", "DDO / PAO / paying authority code", "code", ["DDO code", "PAO", "paying authority", "CDA", "treasury code"])
v.hf("pfms_beneficiary_id", "PFMS / IFMS vendor / beneficiary code", "code", ["PFMS code", "vendor code", "beneficiary ID", "IFMS vendor ID"])
v.hf("udyam_no", "Udyam registration number (MSE)", "code", ["Udyam", "UAM", "MSME no"], val="UDYAM-XX-00-0000000", ex=["UDYAM-MH-26-0012345"])
v.hf("mse_category", "MSE / startup category", "enum", ["MSE", "category"], enum=["micro", "small", "medium", "mse_sc_st", "mse_women", "dpiit_startup", "none"])
v.hf("inspection_authority", "Inspection authority", "enum", ["inspection by", "IA"], enum=["consignee", "rites", "rdso", "dgqa", "cqa", "third_party", "self_certification", "pdi_buyer"])
v.hf("budget_head", "Budget head / sanction no.", "code", ["head of account", "sanction no", "budget head"])

# line fields
v.fld("item_spec", "Item description with specification", "string", ["description", "specification", "item", "nomenclature", "PL no"], req=True, ex=["Office chair high-back as per GeM catalogue", "LED luminaire 36W IS 10322", "Brake block RDSO spec"])
v.fld("pl_catalogue_no", "PL no. / GeM catalogue / item code", "code", ["PL no", "catalogue no", "item code", "NSN"])
v.fld("hsn_sac", "HSN / SAC", "code", ["HSN", "SAC"], req=True)
v.fld("qty_ordered", "Quantity ordered", "quantity", ["qty ordered", "order qty"], unit="unit.unit_generic", req=True)
v.fld("qty_supplied", "Quantity supplied", "quantity", ["qty supplied", "dispatched"], unit="unit.unit_generic")
v.fld("qty_accepted", "Quantity accepted", "quantity", ["accepted", "qty accepted"], unit="unit.unit_generic", val="accepted ≤ supplied; payment only on accepted")
v.fld("qty_rejected", "Quantity rejected", "quantity", ["rejected", "qty rejected"], unit="unit.unit_generic", val="supplied = accepted + rejected")
v.fld("unit_price", "Unit price (FOR destination)", "money", ["unit rate", "rate", "price FOR destination", "contract rate"], req=True)
v.fld("gst_rate", "GST rate %", "percent", ["GST %"], enum=["0", "5", "18", "40"])
v.fld("delivery_date_actual", "Actual delivery date", "date", ["delivered on", "receipt date"])
v.fld("delay_weeks", "Delay (weeks or part)", "quantity", ["delay", "weeks late"], unit="unit.week", val="LD computed per week or part thereof")
v.fld("ld_rate_pct", "LD rate % per week", "percent", ["LD rate", "liquidated damages %"], ex=[0.5], val="typically 0.5%/week, max 10% (verify contract)")
v.fld("inspection_cert_no", "Inspection certificate / IC no.", "code", ["IC no", "inspection certificate", "RITES IC", "release note"])
v.fld("prc_date", "Provisional receipt certificate date (GeM)", "date", ["PRC", "provisional receipt"])
v.fld("crac_no_date", "CRAC number & date (GeM)", "code", ["CRAC", "consignee receipt and acceptance certificate"], val="payment clock starts at CRAC")
v.fld("receipt_note_no", "Receipt note / CRV / GRN / MRC", "code", ["R-note", "receipt note", "CRV", "GRN", "MRC", "stock entry"], al={"en": ["R note", "Material receipt certificate"]})
v.fld("ra_bill_no", "RA bill no. (works)", "code", ["RA bill", "running account bill", "running bill no", "final bill"])
v.fld("mb_no", "Measurement book no. / page", "code", ["MB no", "measurement book"])
v.fld("work_done_value", "Value of work done (cumulative / this bill)", "money", ["upto date value", "since previous", "this bill"])
v.fld("pvc_index_base", "Price variation base index & date", "string", ["base index", "PVC base", "IEEMA base", "WPI base"])
v.fld("pvc_index_current", "Price variation current index", "string", ["current index", "IEEMA current"])
v.fld("bg_no_amount", "Bank guarantee no. / amount / validity", "string", ["BG", "PBG", "ePBG", "BG no"])
v.fld("emd_amount", "EMD / bid security amount", "money", ["EMD", "bid security", "earnest money"])
v.fld("line_amount", "Line amount", "money", ["amount", "value"], req=True)

# charges
v.chg("supply_value", "Supply value (contract rate × accepted qty)", "base_value", "Payable value for accepted quantity at contract (FOR destination) rate incl. freight/insurance unless separately priced.", ["supply value", "contract value", "bill value", "order value"], ["supply order", "contract rate", "for destination"], ["per_unit"], "qty_accepted * unit_price", "own_rate", 18, itc="available", notes="GST at the goods'/services' own rate; B2G is B2B if buyer has GSTIN (e-invoice if supplier AATO > ₹5 cr).", conf="statutory", basis="f:qty_accepted", co=["f:contract_no"])
v.chg("tender_fee", "Tender / bid document fee & e-procurement processing fee", "charge", "Non-refundable tender document cost and portal processing fee paid by bidder (MSEs often exempt).", ["tender fee", "tender cost", "document fee", "processing fee", "e-tender fee"], ["tender fee", "tender cost", "processing fee"], ["flat"], "flat per NIT", "own_rate", 18, sac="998599", itc="available", notes="Govt tender document fee: supply by govt to business → RCM by bidder? (services by govt to business entity under RCM) — portal service provider fee 18% forward. Verify.", conf="verify")
v.chg("emd", "Earnest money deposit (EMD) / bid security", "deposit", "2-5% of estimated value (GFR 2017 r.170), refunded to unsuccessful bidders; forfeited on withdrawal; exempt for Udyam MSEs & DPIIT startups; bid-security declaration allowed in many cases.", ["EMD", "earnest money", "bid security", "bid security declaration"], ["emd", "earnest money", "bid security"], ["percent_of_base", "flat"], "estimated_value * emd_pct (2-5%)", "not_applicable", inv=False, notes="Forfeited EMD: not consideration for supply (Circular 178/10/2022 — verify).", conf="statutory", basis="f:emd_amount", co=["chg.deposit_refundable"])
v.chg("performance_security", "Performance security / PBG / ePBG", "deposit", "3-10% of contract value (GFR r.171) as BG/FDR/ePBG valid 60 days beyond warranty.", ["PBG", "performance bank guarantee", "performance security", "ePBG", "security deposit BG"], ["pbg", "performance security", "epbg", "bank guarantee"], ["percent_of_base"], "contract_value * pbg_pct", "not_applicable", inv=False, notes="BG commission charged by bank to supplier at 18% (supplier's cost).", conf="statutory", basis="f:bg_no_amount")
v.chg("security_deposit_deduction", "Security deposit deducted from bills (works)", "deduction", "Percentage deducted from each RA bill until a cap (e.g., 2.5% performance guarantee + SD per CPWD/State PWD; state rules differ).", ["security deposit", "SD", "retention", "SD deduction"], ["security deposit", "s.d.", "retention"], ["percent_of_base"], "gross_bill * sd_pct until cumulative cap", "not_applicable", inv=False, notes="Not a reduction in taxable value; GST on full bill.", conf="regional_practice", co=["chg.security_deposit_deduction", "chg.retention_money"])
v.chg("retention_release", "Retention / SD release after defect liability", "payment", "Release of retained amounts after DLP/warranty against no-dues/NOC.", ["retention release", "SD refund", "release of security"], ["release", "sd refund"], ["manual"], "retained_total - recoveries", "not_applicable", inv=False, conf="common_practice")
v.chg("gem_transaction_charge", "GeM transaction charges (seller)", "charge", "Charged to seller on GeM orders: revised policy (2024) — nil up to ₹10 L; 0.30% of order value above ₹10 L capped at ₹3 L (verify current), plus 18% GST.", ["GeM transaction charge", "GeM fee", "transaction charges", "GeM caution money"], ["gem transaction", "transaction charge", "gem fee"], ["percent_of_base", "slab"], "if order_value > 10,00,000: min(order_value * 0.30%, 3,00,000) else 0; + 18% GST", "own_rate", 18, sac="998599", itc="available", notes="Rates/thresholds — verify GeM incidence of transaction charges circular; caution money (seller registration) separate.", conf="verify", basis="f:line_amount")
v.chg("gem_caution_money", "GeM caution money / vendor assessment fee", "deposit", "Seller caution money (by turnover band) and OEM vendor assessment fee (QCI) — verify current amounts.", ["caution money", "vendor assessment", "VA fee", "QCI fee"], ["caution money", "vendor assessment"], ["flat"], "per GeM schedule", "not_applicable", inv=False, notes="VA fee to QCI-type agency taxable 18% (verify).", conf="verify")
v.chg("freight_insurance_for", "Freight & transit insurance to consignee (FOR destination)", "charge", "Usually included in FOR destination price; separately priced in some contracts.", ["freight", "transit insurance", "FOR charges", "delivery charges"], ["freight", "transit insurance", "for destination"], ["flat", "percent_of_base"], "as quoted", "follows_principal", 18, itc="available", notes="Composite with goods (principal supply rate).", conf="common_practice", co=["chg.freight_outward", "chg.insurance_transit"])
v.chg("installation_commissioning", "Installation, commissioning, training (IC&T)", "charge", "Separate price line for IC&T and operator training.", ["installation", "commissioning", "IC&T", "training", "demonstration"], ["installation", "commissioning", "training"], ["flat"], "as quoted", "follows_principal", 18, itc="available", notes="Composite with goods or separate service at 18%.", conf="common_practice", co=["chg.installation", "chg.commissioning"])
v.chg("inspection_charges", "Pre-dispatch / third-party inspection charges (RITES, TPI)", "charge", "Inspection fee payable by supplier or buyer (RITES call letters; % of value or per call).", ["inspection charges", "RITES fee", "TPI charges", "inspection call"], ["inspection", "rites", "tpi", "call letter"], ["percent_of_base", "flat"], "value * insp_pct | per call", "own_rate", 18, sac="998346", itc="available", notes="When borne by supplier: supplier's cost (ITC on RITES invoice). When recovered from bill by buyer: deduction.", conf="verify", co=["chg.testing_inspection"])
v.chg("testing_charges", "Lab testing / sample testing charges", "charge", "NABL lab tests, sample destructive tests (cost borne per contract).", ["testing charges", "sample testing", "lab test"], ["testing", "sample"], ["actuals"], "actual lab invoice", "own_rate", 18, sac="998346", itc="available", conf="common_practice", co=["chg.testing_inspection"])
v.chg("price_variation", "Price variation / escalation (PVC, 10CC, IEEMA)", "adjustment", "Formula-based variation: P1 = P0 × (a + b·M1/M0 + c·L1/L0) − P0 (IEEMA for electrical; WPI/CPI for works; CPWD 10CC).", ["price variation", "PV", "PVC", "escalation", "10CC", "IEEMA"], ["price variation", "pvc", "escalation", "10cc", "ieema"], ["formula"], "P0*(a + b*M1/M0 + c*L1/L0) - P0, capped (e.g., ±10-20%)", "follows_principal", 18, itc="available", notes="Upward PV via supplementary invoice/debit note; downward via credit note — both affect GST.", conf="common_practice", basis="f:pvc_index_current", co=["f:pvc_index_base"])
v.chg("statutory_variation", "Statutory variation (tax / duty change)", "adjustment", "Contract clause passing on changes in GST/duties after bid date (e.g., GST 2.0 rate cut must be passed on).", ["statutory variation", "tax variation", "change in law"], ["statutory variation", "change in gst", "tax variation"], ["formula"], "qty_after_change * (new_rate - old_rate) * taxable_unit_price", "follows_principal", itc="available", notes="GST 2.0 (22 Sep 2025) rate reductions passed on to govt buyers by revised invoices; anti-profiteering scrutiny (verify current framework).", conf="common_practice")
v.chg("gst_tds_sec51", "GST TDS (sec 51) 2%", "tax_withholding", "Govt depts, local authorities, govt agencies, notified PSUs/bodies deduct 2% (1% CGST + 1% SGST, or 2% IGST) of taxable value when total contract value > ₹2.5 L (excl. GST).", ["GST TDS", "TDS u/s 51", "TDS-CGST", "TDS-SGST", "TDS-IGST"], ["gst tds", "tds cgst", "tds sgst", "tds igst", "section 51"], ["percent_of_base"], "taxable_value_this_payment * 2%", "not_applicable", inv=False, notes="Not deducted where location of supplier and place of supply are in a state other than recipient's registration state; not on exempt supplies; not on GST component. Credit visible in supplier's electronic cash ledger after accepting in GSTR-2X (verify form) — deductor files GSTR-7 by 10th.", conf="statutory", co=["chg.gst_tds", "tax.gst.tds_sec51"])
v.chg("it_tds_194c", "Income-tax TDS on contracts (194C → s.393)", "tax_withholding", "1% individual/HUF, 2% others on works/service contracts (not on pure sale of goods).", ["TDS", "194C", "income tax TDS", "IT deduction"], ["194c", "tds", "income tax"], ["percent_of_base"], "value_excl_GST * 1%/2% (thresholds ₹30k single/₹1 L aggregate)", "not_applicable", inv=False, notes="it_1961: 194C; it_2025: 393(1) Table — contractor (verify sl. no.).", conf="verify", co=["chg.tds_income_tax"])
v.chg("it_tds_194j", "Income-tax TDS on professional/technical services (194J → s.393)", "tax_withholding", "10% professional; 2% technical services.", ["194J", "TDS professional", "technical services TDS"], ["194j", "professional", "technical"], ["percent_of_base"], "value_excl_GST * 10% | 2%", "not_applicable", inv=False, notes="it_2025: 393(1) Table (verify).", conf="verify", co=["chg.tds_income_tax"])
v.chg("it_tds_194q_psu", "TDS on purchase of goods by PSU (194Q → s.393)", "tax_withholding", "PSU/company buyers with turnover > ₹10 cr deduct 0.1% on purchases from a seller exceeding ₹50 L in FY; central/state govt departments are excluded as 'buyer'.", ["194Q", "TDS on purchase"], ["194q"], ["percent_of_base"], "(cumulative purchase - 50,00,000) * 0.1%", "not_applicable", inv=False, notes="it_2025: 393 (verify).", conf="verify", co=["chg.tds_income_tax"])
v.chg("labour_welfare_cess", "Building & other construction workers' welfare cess (1%)", "deduction", "1% of cost of construction deducted from works bills (BOCW Cess Act 1996).", ["labour cess", "BOCW cess", "welfare cess", "construction cess"], ["labour cess", "bocw", "welfare cess"], ["percent_of_base"], "gross_work_value * 1%", "non_gst", inv=False, conf="statutory", co=["tax.cess.bocw"])
v.chg("royalty_recovery", "Royalty / seigniorage on minerals used in works", "deduction", "Recovered from contractor bills for minor minerals (sand, aggregate) unless royalty paid receipts produced; plus DMF contribution.", ["royalty", "seigniorage", "mineral royalty", "DMF"], ["royalty", "seigniorage", "dmf"], ["per_volume", "percent_of_base"], "quantity_cum * state_royalty_rate (+ DMF %)", "non_gst", inv=False, notes="GST on royalty (RCM) — post SC 2024 Mineral Area Development judgment, GST on royalty under RCM is contested (verify).", conf="verify", co=["tax.mining.royalty", "tax.mining.dmf"])
v.chg("liquidated_damages", "Liquidated damages (LD) for delay", "deduction", "Typically 0.5% of delayed portion per week or part, max 10% of contract value (verify contract).", ["LD", "liquidated damages", "penalty for delay", "late delivery charges"], ["ld", "liquidated damages", "delay penalty"], ["formula"], "min(delayed_value * ld_rate * weeks, cap * contract_value)", "not_applicable", inv=False, notes="Circular 178/10/2022-GST: LD as compensation for breach (not tolerating an act) not consideration → no GST; govt earlier charged 18% — verify specific contracts.", conf="verify", basis="f:delay_weeks", co=["chg.liquidated_damages", "f:ld_rate_pct"])
v.chg("risk_purchase_recovery", "Risk purchase / extra cost recovery", "deduction", "Extra cost of procuring from another vendor at defaulter's risk, recovered from dues/BG.", ["risk purchase", "RP recovery", "extra expenditure", "general damages"], ["risk purchase", "extra cost"], ["formula"], "(RP price - contract price) * qty + incidental", "not_applicable", inv=False, notes="Compensation — generally not consideration (verify).", conf="verify")
v.chg("rejection_shortage_deduction", "Rejection / shortage / quality deduction", "deduction", "Rejected or short-received qty not paid; reduced price for accepted-with-deviation lots.", ["rejection", "short receipt", "price reduction", "quality deduction"], ["rejected", "short", "price reduction"], ["per_unit", "percent_of_base"], "rejected_qty * unit_price | lot_value * reduction_pct", "not_applicable", inv=False, notes="Invoice should be revised (credit note) so GST reflects accepted value.", conf="common_practice", co=["chg.shortage_deduction", "chg.quality_deduction"])
v.chg("mobilisation_advance", "Mobilisation / secured advance & recovery", "advance", "Mobilisation advance (e.g., up to 10% at interest, against BG) and secured advance on materials at site (e.g., 75%), recovered from RA bills.", ["mobilisation advance", "MA", "secured advance", "advance recovery", "interest on MA"], ["mobilisation", "mobilization", "secured advance", "advance recovery"], ["percent_of_base"], "recovery = pct of each RA bill until advance + interest recovered", "own_rate", 18, itc="available", notes="GST on advance for works contract at receipt (services); interest on MA recovered — exempt interest? (verify).", conf="verify", co=["chg.advance_adjusted"])
v.chg("works_contract_value", "Works contract (govt) value", "base_value", "Construction/repair works for govt, local bodies (roads, buildings, canals).", ["works contract", "civil work", "RA bill value", "work done"], ["work done", "ra bill", "works contract", "measurement"], ["per_unit", "formula"], "Σ BOQ qty_measured * BOQ rate (± tender premium %)", "own_rate", 18, sac="995411", itc="available", notes="Concessional rates for specified govt works (12% pre-GST 2.0; earthwork-predominant 5%) — post 22 Sep 2025 rates verify.", conf="verify", basis="f:work_done_value", co=["f:mb_no", "f:ra_bill_no"])
v.chg("tender_premium_rebate", "Tender premium / rebate (% above/below estimate)", "adjustment", "Contractor's quoted % above/below SOR estimate applied to work done.", ["tender premium", "above estimate", "below estimate", "rebate %", "at par"], ["above", "below", "tender premium", "at par"], ["percent_of_base"], "work_done_at_SOR * (1 ± premium%)", "follows_principal", itc="available", conf="common_practice")
v.chg("pure_service_exempt", "Pure services to govt/local body for 243G/243W functions (exempt)", "base_value", "Pure services (no goods) to Central/State Govt, UT or local authority in relation to Panchayat (243G) or Municipality (243W) functions — e.g., sanitation, solid-waste, water supply O&M, PDS-related.", ["exempt service", "Notification 12/2017 entry 3", "243W", "243G"], ["243w", "243g", "entry 3", "exempt"], ["flat", "per_time"], "contract amount", "exempt", inv=False, notes="Notification 12/2017-CT(R) entry 3; entry 3A for composite supply with goods ≤ 25% of value. PSUs/govt companies are not 'government' for this exemption.", conf="statutory")
v.chg("pds_commission", "Fair price shop / PDS handling commission", "base_value", "Commission/margin per quintal paid by state to FPS dealers / handling & transport contractors.", ["FPS commission", "dealer margin", "ration commission", "handling charges"], ["fps", "ration", "dealer margin", "per quintal"], ["per_weight"], "quintals_distributed * margin_per_qtl (centre+state shares)", "exempt", inv=False, notes="PDS is an Eleventh Schedule (243G) item → pure services to govt likely exempt under entry 3 (verify). Transport of food grains by GTA exempt.", conf="verify", al={"hi_latn": ["rashan dukaan commission", "kotedar"]}, scales=["scale.nano", "scale.micro"])
v.chg("csd_supply", "CSD / URC supply (defence canteen)", "base_value", "Supplies to Canteen Stores Department at CSD price list; URC sales to personnel.", ["CSD", "canteen", "URC", "CSD price"], ["csd", "canteen stores", "urc"], ["per_unit"], "qty * CSD price", "own_rate", 18, itc="available", notes="Refund of 50% of GST paid by CSD on certain supplies (notification — verify); Exchange of goods to URCs.", conf="verify")
v.chg("msme_delayed_interest", "Interest on delayed payment to MSE (MSMED s.16)", "charge", "Compound interest at 3× RBI bank rate with monthly rests for payments beyond agreed term (max 45 days).", ["MSME interest", "delayed payment interest", "section 16 interest"], ["msme interest", "delayed payment", "section 16"], ["formula"], "principal * ((1 + 3*bank_rate/12)^(months) - 1)", "follows_principal", inv=True, notes="Interest for delayed payment is part of value (sec 15(2)(d)) → GST at supply rate when charged (verify). MSME Samadhaan for disputes.", conf="verify", co=["chg.late_payment_interest"])
v.chg("revenue_stamp", "Revenue stamp on receipt", "reimbursement", "₹1 revenue stamp on receipts above ₹5,000 (Indian Stamp Act Art. 53 / state Acts — threshold varies).", ["revenue stamp", "stamp on receipt"], ["revenue stamp"], ["flat"], "₹1 per receipt (state rule)", "non_gst", inv=False, conf="verify", co=["chg.stamp_duty"], scales=["scale.nano", "scale.micro", "scale.small"])
v.chg("tpqm_deduction", "Third-party quality monitoring / QC fee deduction (state works)", "deduction", "Some states deduct a % for quality control/third-party monitoring or welfare funds from contractor bills.", ["QC charges", "quality control deduction", "TPQM", "NAC"], ["quality control", "tpqm", "qc deduction"], ["percent_of_base"], "gross_bill * pct", "not_applicable", inv=False, notes="State-specific; verify.", conf="verify")
v.chg("bg_commission", "Bank guarantee commission (supplier cost)", "informational", "Bank's BG commission + 18% GST, borne by supplier (cost of bidding).", ["BG commission", "guarantee commission"], ["bg commission"], ["percent_of_base"], "BG_amount * rate p.a.", "own_rate", 18, sac="997113", itc="available", conf="common_practice")
v.chg("treds_discount", "TReDS discounting charges", "deduction", "Discount charged when supplier sells invoice on TReDS (mandatory onboarding for companies with turnover ≥ ₹250 cr and CPSEs).", ["TReDS", "invoice discounting", "RXIL", "M1xchange", "Invoicemart"], ["treds", "discounting"], ["formula"], "invoice * discount_rate * days/365", "exempt", inv=False, notes="Discount is interest-like (exempt); platform fee 18%.", conf="verify")
v.chg("pfms_payment", "Payment via PFMS / IFMS / IREPS / CDA", "payment", "Net payment credited through PFMS (Central), state IFMS/treasury, Railways (IPAS/IREPS e-bill), Defence CDA.", ["PFMS", "e-payment", "treasury payment", "CDA payment", "IPAS"], ["pfms", "e-payment", "treasury", "cda"], ["formula"], "gross_invoice - GST TDS - IT TDS - LD - SD - cess - other recoveries", "not_applicable", inv=False, conf="common_practice")
v.chg("mse_purchase_preference", "MSE purchase preference / L1 matching", "informational", "MSEs within L1+15% may match L1 for up to 25% of quantity; 25% annual procurement target (4% SC/ST, 3% women MSEs).", ["purchase preference", "L1 matching", "MSE preference", "PPP-MSE"], ["purchase preference", "l1 match", "mse"], ["formula"], "allotted_qty = up to 25% (or as per bid) at L1 price", "not_applicable", inv=False, notes="Public Procurement Policy for MSEs Order 2012 (amended 2018). Make-in-India (PPP-MII) class-I/II local content preferences also apply.", conf="statutory", basis="f:udyam_no")

v.chg("ma_interest_recovery", "Interest on mobilisation advance (recovery)", "deduction", "Simple interest on outstanding mobilisation advance (e.g., SBI MCLR/bank rate + margin per contract) recovered with instalments.", ["interest on MA", "MA interest", "interest on advance"], ["interest on ma", "interest on mobilisation"], ["formula"], "outstanding_MA * rate * days/365", "exempt", inv=False, notes="Interest on advance — exempt (entry 27) from the department's side; not a GST adjustment for contractor (verify).", conf="verify")
v.chg("secured_advance", "Secured advance on materials at site", "advance", "Advance (e.g., up to 75%) against non-perishable materials brought to site, recovered when used in work.", ["secured advance", "material advance", "advance on materials"], ["secured advance", "material at site"], ["percent_of_base"], "material_value_at_site * 75%; recovered as consumed", "not_applicable", inv=False, notes="Treatment per CPWD manual; GST implications on advance for works — verify.", conf="verify")
v.chg("early_completion_bonus", "Early completion bonus / incentive", "charge", "Bonus for completion before stipulated date (some state/NHAI contracts).", ["bonus", "early completion bonus", "incentive"], ["bonus", "early completion"], ["percent_of_base", "per_time"], "contract_value * bonus_pct per month early (capped)", "follows_principal", 18, itc="available", notes="Additional consideration for the works supply → GST.", conf="verify")
v.chg("labour_compliance_withheld", "Amount withheld for labour / statutory compliance", "deduction", "Withheld pending PF/ESI challans, wage registers, insurance; released on compliance.", ["withheld", "hold amount", "PF ESI withheld", "compliance hold"], ["withheld", "hold", "pf esi"], ["flat", "percent_of_base"], "as decided by EIC", "not_applicable", inv=False, conf="common_practice")
v.chg("agreement_stamp_duty", "Stamp duty on contract agreement / BG", "reimbursement", "State stamp duty on works agreement and bank guarantees, borne by contractor.", ["stamp duty", "agreement stamp", "e-stamp"], ["stamp duty", "e-stamp"], ["actuals", "percent_of_base"], "state rate on contract value (often capped)", "non_gst", inv=False, notes="State-specific rates — verify.", conf="verify", co=["tax.state.stamp_duty"])

data = {
    "id": "vert.government_supply_b2g",
    "name": "Government & PSU supply overlay (B2G: tenders, GeM, works, Railways, Defence, local bodies)",
    "sector": "mixed",
    "summary": "Overlay applied on top of any goods/services vertical when the buyer is a government department, PSU, local body or govt agency. Adds tender economics (EMD 2-5%, PBG 3-10%, security deposit/retention, tender fee, MSE EMD exemption and purchase preference), GeM specifics (contract number, PRC/CRAC, transaction charges above ₹10 L — verify), inspection (consignee/RITES/RDSO/DGQA) and receipt documents (R-note, CRV, GRN), price-variation formulae, and deductions at payment: GST TDS 2% (sec 51, contract > ₹2.5 L, on taxable value excl. GST), income-tax TDS 194C/194J (→ s.393 Income-tax Act 2025), BOCW cess 1%, royalty, LD (0.5%/week, cap 10% — verify), risk-purchase recovery, mobilisation-advance recovery, then payment via PFMS/IFMS/IREPS/CDA. Pure services to govt/local bodies for 243G/243W functions are exempt (Notification 12/2017-CT(R) entry 3). From a village stationery shop supplying a gram panchayat to listed EPC companies on CPWD/NHAI contracts.",
    "subsegments": [
        {"id": "vert.government_supply_b2g.gem_goods", "name": "GeM goods supply", "notes": "Direct purchase (≤ ₹50k — verify), L1 purchase, bid/RA.", "billing_specifics": ["Invoice generated/uploaded on GeM against GeM contract no.", "PRC on receipt, CRAC within 10 days (verify)", "Payment within 10 days of CRAC (GeM GTC — verify)", "Transaction charges above ₹10 L", "ePBG if specified"]},
        {"id": "vert.government_supply_b2g.gem_services", "name": "GeM services (manpower, cab hiring, AMC, cleaning)", "notes": "", "billing_specifics": ["Monthly invoices per SLA", "Minimum wage compliance, PF/ESI challans as annexure", "GST TDS + 194C", "Exempt if pure service for 243G/243W function to govt"]},
        {"id": "vert.government_supply_b2g.tender_supply_order", "name": "Tender supply orders (CPPP / state e-procurement)", "notes": "", "billing_specifics": ["Supply order with DP and LD clause", "Pre-dispatch inspection & IC", "Bill in triplicate with consignee receipt", "95% on receipt + 5% after acceptance (varies)"]},
        {"id": "vert.government_supply_b2g.works_contracts", "name": "Works contracts (CPWD, State PWD, NHAI, municipalities, irrigation)", "notes": "", "billing_specifics": ["RA bills from measurement book", "Tender premium %", "Deductions: SD, IT TDS, GST TDS, BOCW cess, royalty, MA recovery", "Price variation (10CC)", "Final bill & DLP release"]},
        {"id": "vert.government_supply_b2g.railways_ireps", "name": "Railways supplies & works (IREPS)", "notes": "", "billing_specifics": ["IREPS e-tender & reverse auction", "RDSO/RITES inspection; IC mandatory for payment", "R-note (receipt note) from consignee", "e-bill submission; IPAS payment"]},
        {"id": "vert.government_supply_b2g.defence_csd", "name": "Defence procurement & CSD supplies", "notes": "", "billing_specifics": ["DGQA/CQA inspection", "CRV (certified receipt voucher)", "Bills to CDA/PCDA", "CSD price list & URC supplies", "E-way bill exemption for defence formation movement (verify)"]},
        {"id": "vert.government_supply_b2g.psu_procurement", "name": "PSU / CPSE procurement", "notes": "Own portals (SRM), GeM, TReDS.", "billing_specifics": ["e-invoice mandatory B2B", "194Q TDS by PSU buyers", "TReDS for MSE invoices", "GST TDS only if PSU notified (govt-owned ≥ 51%) — verify"]},
        {"id": "vert.government_supply_b2g.local_bodies", "name": "Local bodies (municipalities, panchayats, zilla parishads)", "notes": "", "billing_specifics": ["Small purchases via quotations", "Revenue stamp on receipt", "Pure services exempt (243G/243W)", "Payments via state treasury/PFMS (15th FC grants)"]},
        {"id": "vert.government_supply_b2g.pds_ration", "name": "PDS / ration supply chain", "notes": "FPS dealers, transport/handling contractors, millers.", "billing_specifics": ["Commission per quintal", "Custom milling charges", "Exempt pure services to govt (verify)"]}
    ],
    "typical_roles": ["role.govt_supplier", "role.institutional_supplier", "role.contractor", "role.sub_contractor", "role.manufacturer", "role.dealer", "role.service_provider"],
    "typical_channels": ["chan.b2g_tender", "chan.gem_portal", "chan.csd_canteen", "chan.institutional", "chan.b2b_credit"],
    "hsn_sac": [
        {"code": "995411", "description": "Construction services of buildings / works contract (govt)", "gst_rate_pct": 18, "notes": "Concessional govt works rates pre-GST 2.0 (12%/5%) — verify current", "confidence": "verify"},
        {"code": "995421", "description": "Roads, highways, bridges (general construction)", "gst_rate_pct": 18, "notes": "verify concessional entries", "confidence": "verify"},
        {"code": "9994", "description": "Sewage & waste collection, sanitation (to municipality)", "gst_rate_pct": 0, "notes": "Exempt as pure service for 243W function", "confidence": "statutory"},
        {"code": "998346", "description": "Technical testing & inspection (RITES/TPI)", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
        {"code": "998599", "description": "Other support services (GeM transaction charges, e-procurement fees)", "gst_rate_pct": 18, "notes": "verify", "confidence": "verify"},
        {"code": "any", "description": "Underlying goods/services HSN of the supplying vertical", "gst_rate_pct": 18, "notes": "Rate follows the item", "confidence": "common_practice"}
    ],
    "billing_models": ["bm.contract_rate", "bm.milestone", "bm.running_account", "bm.per_piece", "bm.subscription", "bm.cost_plus"],
    "uses_universal_charges": ["chg.gst_tds", "chg.tds_income_tax", "chg.liquidated_damages", "chg.retention_money", "chg.security_deposit_deduction", "chg.testing_inspection", "chg.certification_fee", "chg.freight_outward", "chg.insurance_transit", "chg.installation", "chg.commissioning", "chg.advance_adjusted", "chg.shortage_deduction", "chg.quality_deduction", "chg.deposit_refundable", "chg.stamp_duty", "chg.late_payment_interest", "chg.cgst", "chg.sgst", "chg.igst", "chg.utgst", "chg.round_off"],
    "computation_order": [
        {"step": 1, "name": "Accepted value", "formula": "Σ qty_accepted * unit_price (works: Σ measured qty * BOQ rate × (1 ± tender premium))", "output": "taxable_value"},
        {"step": 2, "name": "Price variation / statutory variation", "formula": "PV = P0*(a + b*M1/M0 + c*L1/L0) - P0 (capped); SV for tax changes", "output": "pv"},
        {"step": 3, "name": "GST on invoice", "formula": "GST = (taxable_value + pv) * rate; CGST+SGST if POS = supplier state else IGST", "output": "gst"},
        {"step": 4, "name": "Invoice total", "formula": "taxable_value + pv + gst", "output": "invoice_total"},
        {"step": 5, "name": "GST TDS", "formula": "if contract_value_excl_gst > 2,50,000 and not (supplier_state ≠ recipient_state and POS ≠ recipient_state): GST_TDS = 2% × (taxable_value + pv)  [1% CGST + 1% SGST intra; 2% IGST inter]", "output": "gst_tds"},
        {"step": 6, "name": "Income-tax TDS", "formula": "194C: 1%/2% × value excl. GST (works/services); 194J: 10%/2%; 194Q: 0.1% (PSU buyers on goods beyond ₹50 L); none on pure goods by govt dept", "output": "it_tds"},
        {"step": 7, "name": "Cess & royalty", "formula": "BOCW cess 1% × gross work value; royalty = qty × rate (unless receipts produced)", "output": "cess_royalty"},
        {"step": 8, "name": "LD / penalties", "formula": "LD = min(Σ delayed_portion_value × ld_rate × weeks_or_part, cap% × contract_value)", "output": "ld"},
        {"step": 9, "name": "Security deposit / retention / advances", "formula": "SD = sd% × gross bill (until cap); MA recovery = pct × bill (+ interest)", "output": "retentions"},
        {"step": 10, "name": "Net payment", "formula": "invoice_total - gst_tds - it_tds - cess_royalty - ld - retentions - other recoveries", "output": "net_payment"}
    ],
    "documents": [
        {"doc": "doc.gem_contract", "when": "every GeM order", "mandatory": True},
        {"doc": "doc.purchase_order", "when": "supply order outside GeM", "mandatory": True},
        {"doc": "doc.work_order", "when": "works / service contracts", "mandatory": True},
        {"doc": "doc.tax_invoice", "when": "every supply (e-invoice IRN if AATO > ₹5 cr and buyer has GSTIN)", "mandatory": True},
        {"doc": "doc.e_invoice_irn", "when": "B2G with registered buyer, AATO > ₹5 cr", "mandatory": False},
        {"doc": "doc.e_way_bill", "when": "goods movement > ₹50,000 (inter-state) or state limit", "mandatory": False},
        {"doc": "doc.delivery_challan", "when": "goods sent with challan for inspection/approval", "mandatory": False},
        {"doc": "doc.test_certificate", "when": "material test certificates, IC from RITES/RDSO/DGQA", "mandatory": False},
        {"doc": "doc.goods_receipt_note", "when": "R-note/CRV/GRN/MRC/CRAC from consignee", "mandatory": True},
        {"doc": "doc.running_account_bill", "when": "works RA bills", "mandatory": False},
        {"doc": "doc.measurement_book", "when": "works measurements", "mandatory": False},
        {"doc": "doc.tds_certificate", "when": "GST TDS certificate (GSTR-7A) and IT TDS certificate", "mandatory": False},
        {"doc": "doc.cash_receipt", "when": "pre-receipt with revenue stamp (small local-body purchases)", "mandatory": False},
        {"doc": "doc.debit_note", "when": "price variation upward", "mandatory": False},
        {"doc": "doc.credit_note", "when": "rejection, downward PV, rate reduction (GST 2.0)", "mandatory": False},
        {"doc": "doc.warranty_card", "when": "warranty obligations under contract", "mandatory": False}
    ],
    "taxes": [
        {"tax": "tax.gst.tds_sec51", "when": "govt/local authority/govt agency/notified PSU; contract > ₹2.5 L", "notes": "2%; GSTR-7 by 10th; certificate to supplier"},
        {"tax": "tax.gst.cgst", "when": "intra-state", "notes": ""},
        {"tax": "tax.gst.sgst", "when": "intra-state", "notes": ""},
        {"tax": "tax.gst.igst", "when": "inter-state", "notes": ""},
        {"tax": "tax.gst.utgst", "when": "UTs without legislature", "notes": ""},
        {"tax": "tax.gst.rcm", "when": "services by govt to business (e.g., certain fees/royalty — verify), security services by non-body-corporate to registered govt entity", "notes": ""},
        {"tax": "tax.it.tds", "when": "194C/194J/194Q/194I as applicable", "notes": "→ s.393 Income-tax Act 2025 (verify sl. no.)"},
        {"tax": "tax.cess.bocw", "when": "construction works", "notes": "1%"},
        {"tax": "tax.mining.royalty", "when": "minor minerals used in works", "notes": "state rates"},
        {"tax": "tax.mining.dmf", "when": "with royalty", "notes": ""},
        {"tax": "tax.state.stamp_duty", "when": "agreements/BGs; revenue stamp on receipts", "notes": "state-specific"}
    ],
    "compliance": [
        {"id": "comp.government_supply_b2g.gfr_2017", "name": "General Financial Rules 2017 & Manuals for Procurement (Goods/Works/Services)", "applies_when": "Central govt procurement", "detail": "EMD 2-5% (r.170), performance security 3-10% (r.171), GeM mandatory for available items (r.149), bid security declaration option; procurement manuals (2022/2024 updates — verify).", "confidence": "statutory"},
        {"id": "comp.government_supply_b2g.mse_policy", "name": "Public Procurement Policy for MSEs Order 2012", "applies_when": "Central ministries/CPSEs", "detail": "25% procurement from MSEs (4% SC/ST, 3% women), EMD/tender fee exemption, L1+15% purchase preference; Udyam number on bids/invoices.", "confidence": "statutory"},
        {"id": "comp.government_supply_b2g.make_in_india", "name": "Public Procurement (Preference to Make in India) Order 2017 (revised)", "applies_when": "Central procurement", "detail": "Class-I (≥50% local content) / Class-II (≥20%) preference; self-certification of local content.", "confidence": "statutory"},
        {"id": "comp.government_supply_b2g.msmed_45_days", "name": "MSMED Act s.15-16 & IT s.43B(h)", "applies_when": "buyers of MSE goods/services", "detail": "Pay within agreed period max 45 days; compound interest at 3× bank rate; MSME Samadhaan; MSME-1 half-yearly return by companies.", "confidence": "statutory"},
        {"id": "comp.government_supply_b2g.gst_tds_registration", "name": "GST TDS deductor registration & returns", "applies_when": "govt deductors", "detail": "Register as TDS deductor; GSTR-7 by 10th; supplier accepts credit; deductor issues certificate.", "confidence": "statutory"},
        {"id": "comp.government_supply_b2g.gem_gtc", "name": "GeM General Terms & Conditions", "applies_when": "GeM sellers/buyers", "detail": "Seller rating, incident management, PRC/CRAC timelines, payment timelines, transaction charges, caution money — verify current version.", "confidence": "verify"},
        {"id": "comp.government_supply_b2g.treds", "name": "TReDS onboarding", "applies_when": "companies with turnover ≥ ₹250 cr and CPSEs buying from MSEs", "detail": "Mandatory registration on TReDS (MCA notification Nov 2024 — verify).", "confidence": "verify"},
        {"id": "comp.government_supply_b2g.state_procurement_acts", "name": "State procurement transparency Acts", "applies_when": "state procurement", "detail": "Karnataka KTPP Act 1999 (SC/ST contractor reservation), TN Transparency in Tenders Act 1998, Rajasthan RTPP Act 2012, Assam/Punjab/others — verify.", "confidence": "verify"},
        {"id": "comp.government_supply_b2g.minimum_wages_contract_labour", "name": "Contract labour & minimum wages in govt service contracts", "applies_when": "manpower/cleaning/security on GeM or tenders", "detail": "Pay ≥ notified minimum wage + VDA, PF/ESI; principal employer verifies challans before releasing bills; labour codes (verify commencement).", "confidence": "verify"}
    ],
    "scale_variations": {
        "scale.nano": "Village/kasba shop supplying a gram panchayat, school or PHC: quotation + hand-written bill/cash memo, revenue stamp receipt, payment by treasury/PFMS after weeks; usually unregistered; no GST TDS (< ₹2.5 L); no 194C on pure goods.",
        "scale.micro": "Udyam micro firm on GeM: EMD exempt, small L1 orders, PRC/CRAC tracking; GST registered; cash-flow pain from delayed payments (MSME Samadhaan).",
        "scale.small": "Regular tender participant: BGs, inspection calls, LD disputes, state e-procurement portals, contract labour compliance for services.",
        "scale.medium": "Approved vendor for Railways/PSUs (RDSO-approved), e-invoicing, PVC claims, TReDS discounting.",
        "scale.large": "EPC/works contractors: RA bills, MA/secured advances, 10CC escalation, BOCW cess, royalty, arbitration on LD.",
        "scale.enterprise_listed": "Listed EPC/defence/IT companies: large CPSE/MoD contracts, milestone billing, ePBG portfolios, revenue recognition under Ind AS 115 on long-term contracts.",
        "scale.government": "Buyer side: DDO/PAO process bills, deduct GST TDS/IT TDS/cess, file GSTR-7 and TDS returns, pay via PFMS/IFMS/IPAS/CDA."
    },
    "role_variations": {
        "role.govt_supplier": "Goods supplier on GeM/tenders.",
        "role.institutional_supplier": "Supplies to hospitals/schools/hostels under rate contracts.",
        "role.contractor": "Works contractor: RA bills and statutory deductions.",
        "role.sub_contractor": "Back-to-back with main contractor; no GST TDS from govt (TDS only on main contractor) but 194C from main contractor.",
        "role.manufacturer": "OEM with RDSO/DGQA approvals; inspection-based dispatch.",
        "role.dealer": "Authorised dealer bidding with OEM authorisation (MAF).",
        "role.service_provider": "Manpower/cleaning/AMC/cab hire to govt; exempt if 243G/243W pure service."
    },
    "state_variations": [
        {"state": "state.MH", "detail": "Mahatenders (mahatenders.gov.in); PWD SSR rates; Maharashtra revenue stamp on receipts > ₹5,000 (verify); MSE preference via state policy.", "terms": ["SSR", "RA bill", "deyak"], "confidence": "verify"},
        {"state": "state.KA", "detail": "KPPP portal (kppp.karnataka.gov.in); KTPP Act 1999 with SC/ST reservation in works up to notified value (extended to goods/services 2024-25 — verify).", "terms": ["KPPP"], "confidence": "verify"},
        {"state": "state.TN", "detail": "tntenders.gov.in; TN Transparency in Tenders Act 1998 & Rules 2000.", "terms": [], "confidence": "verify"},
        {"state": "state.TS", "detail": "tender.telangana.gov.in (e-Procurement); state contractor registration classes.", "terms": [], "confidence": "verify"},
        {"state": "state.AP", "detail": "apeprocurement.gov.in; reverse tendering policy (2019) for works.", "terms": ["reverse tendering"], "confidence": "verify"},
        {"state": "state.GJ", "detail": "nProcure (nprocure.com) and GeM; Gujarat MSE procurement preference.", "terms": [], "confidence": "verify"},
        {"state": "state.RJ", "detail": "eproc.rajasthan.gov.in; RTPP Act 2012 & Rules 2013; IFMS-Rajasthan payments.", "terms": ["RTPP"], "confidence": "verify"},
        {"state": "state.UP", "detail": "etender.up.nic.in; UP e-procurement; UP Koshvani/treasury payments.", "terms": [], "confidence": "verify"},
        {"state": "state.WB", "detail": "wbtenders.gov.in; WB Finance Dept e-billing (IFMS).", "terms": [], "confidence": "verify"},
        {"state": "state.KL", "detail": "etenders.kerala.gov.in; KPWD manual; Kerala revenue stamp rules.", "terms": [], "confidence": "verify"},
        {"state": "state.DL", "detail": "govtprocurement.delhi.gov.in; Delhi PWD/MCD/DJB works.", "terms": [], "confidence": "verify"},
        {"state": "state.PB", "detail": "eproc.punjab.gov.in.", "terms": [], "confidence": "verify"},
        {"state": "state.HR", "detail": "etenders.hry.nic.in.", "terms": [], "confidence": "verify"},
        {"state": "state.MP", "detail": "mptenders.gov.in; MP Store Purchase Rules (MSE preference).", "terms": [], "confidence": "verify"},
        {"state": "state.OD", "detail": "tendersodisha.gov.in.", "terms": [], "confidence": "verify"},
        {"state": "state.BR", "detail": "eproc2.bihar.gov.in.", "terms": [], "confidence": "verify"},
        {"state": "state.AS", "detail": "assamtenders.gov.in; Assam Public Procurement Act 2017.", "terms": [], "confidence": "verify"},
        {"state": "state.JK", "detail": "jktenders.gov.in (UT).", "terms": [], "confidence": "verify"}
    ],
    "regional_terms": [
        {"term": "R-note", "lang": "en", "means": "f:receipt_note_no"},
        {"term": "CRV", "lang": "en", "means": "f:receipt_note_no"},
        {"term": "CRAC", "lang": "en", "means": "f:crac_no_date"},
        {"term": "RA bill / chalu deyak", "lang": "hi_latn", "means": "f:ra_bill_no"},
        {"term": "zamanat rashi", "lang": "hi_latn", "means": "c:emd"},
        {"term": "dhara 51 TDS", "lang": "hi_latn", "means": "c:gst_tds_sec51"},
        {"term": "vilamb dand", "lang": "hi_latn", "means": "c:liquidated_damages"},
        {"term": "kotedar", "lang": "hi_latn", "means": "c:pds_commission"},
        {"term": "SSR / DSR", "lang": "en", "means": "c:works_contract_value"}
    ],
    "detection_signals": {
        "strong": ["GeM contract no (GEMC-)", "bid no GEM/20xx/B/", "CRAC", "supply order", "consignee", "DDO", "GST TDS u/s 51", "IREPS", "R-note", "CRV", "RITES IC", "EMD", "PBG", "RA bill + measurement book", "PFMS"],
        "medium": ["LD", "price variation", "security deposit", "labour cess", "royalty", "Udyam", "tender no"],
        "weak": ["government", "office of", "executive engineer"],
        "hsn_prefixes": ["9954", "995411", "995421", "9994", "998346"],
        "units": ["unit.unit_generic", "unit.cubic_metre", "unit.sq_metre", "unit.running_metre", "unit.month"],
        "negative": ["B2C walk-in retail", "marketplace settlement"]
    },
    "validation_rules": [
        {"id": "rule.government_supply_b2g.gst_tds_base", "check": "GST TDS = 2% of taxable value (excluding GST) when contract value > ₹2.5 L; ±₹1", "severity": "error"},
        {"id": "rule.government_supply_b2g.gst_tds_interstate_exclusion", "check": "no GST TDS if supplier location and POS are both outside the recipient's registration state", "severity": "error"},
        {"id": "rule.government_supply_b2g.it_tds_base", "check": "IT TDS computed on value excluding GST where GST shown separately", "severity": "warn"},
        {"id": "rule.government_supply_b2g.no_194c_on_goods", "check": "pure sale of goods to govt dept: no 194C deduction", "severity": "warn"},
        {"id": "rule.government_supply_b2g.ld_cap", "check": "LD ≤ cap% × contract value; LD on delayed portion only", "severity": "warn"},
        {"id": "rule.government_supply_b2g.qty_balance", "check": "qty_supplied = qty_accepted + qty_rejected; billed qty = accepted", "severity": "error"},
        {"id": "rule.government_supply_b2g.net_payment", "check": "net payment = invoice total - Σ deductions (±₹1)", "severity": "error"},
        {"id": "rule.government_supply_b2g.exempt_entity", "check": "entry-3 exemption only for govt/local authority recipients (not PSUs/companies) and pure services (or goods ≤ 25%)", "severity": "error"},
        {"id": "rule.government_supply_b2g.msme_45_days", "check": "payment date - acceptance date ≤ 45 days for MSE suppliers else interest liability", "severity": "warn"},
        {"id": "rule.government_supply_b2g.gem_charge", "check": "GeM transaction charge = 0 for order ≤ ₹10 L; else 0.30% capped ₹3 L (verify)", "severity": "info"}
    ],
    "edge_cases": [
        "Contract value > ₹2.5 L split across several invoices each below ₹2.5 L: TDS still applies (contract value test).",
        "Supplier in Gujarat, consignee in Maharashtra, buyer registered in Delhi: POS (MH) and supplier (GJ) both differ from DL → no GST TDS.",
        "LD recovered by department: supplier shouldn't reduce GST unless credit note issued; post Circular 178 LD is not consideration (verify).",
        "GST 2.0 rate cut mid-contract (22 Sep 2025): statutory variation clause requires passing benefit; revise invoices for supplies after the date.",
        "PSU that is a company (e.g., listed CPSE) is not 'government' for entry-3 exemption; GST TDS applies only if notified (govt share ≥ 51% — verify).",
        "Unregistered small supplier to panchayat with value > ₹2.5 L: GST TDS not applicable (deductee must be registered) — but supplier may have crossed registration threshold.",
        "Rejected lot replaced after DP: LD on replacement delay, inspection charges for re-inspection borne by supplier.",
        "Works RA bill: GST on gross bill; deductions (SD, cess, royalty) don't reduce GST value.",
        "Mobilisation advance received: GST at receipt (services), recovered from RA bills — adjust advance GST properly to avoid double payment.",
        "CSD supply price includes GST; 50% refund mechanism for CSD (verify) affects net price.",
        "Defence e-way bill exemption applies only to movement by defence formations, not to private supplier's dispatch to a depot — verify.",
        "Payment withheld for want of labour compliance documents (PF/ESI) — not an LD, just retention.",
        "TDS mismatch: department deducts GST TDS on GST-inclusive amount — excess TDS refund claim needed."
    ],
    "related_verticals": ["vert.construction_contracting_real_estate", "vert.manpower_security_facility", "vert.repair_maintenance_amc", "vert.it_software_saas", "vert.stationery_books_toys_gifts", "vert.pharma_medical_distribution", "vert.industrial_machinery_spares", "vert.rail_freight_multimodal"],
    "sources_to_verify": ["CGST Act s.51 & Notification 50/2018-CT (GST TDS applicability) — verify", "Notification 12/2017-CT(R) entries 3 and 3A", "GST 2.0 rate notifications for works contracts to govt", "CBIC Circular 178/10/2022-GST (LD, EMD forfeiture)", "GFR 2017 r.149, 170, 171; Manuals for Procurement of Goods/Works/Services", "Public Procurement Policy for MSEs Order 2012 (amended 2018)", "GeM incidence of transaction charges policy (2024) and GeM GTC", "BOCW Welfare Cess Act 1996", "Income-tax Act 2025 s.393 table (194C/194J/194Q equivalents)", "MSMED Act s.15-16; IT s.43B(h)", "State e-procurement portals & procurement Acts", "Supreme Court Mineral Area Development Authority (2024) & GST on royalty"]
}

ex = []
# 1 GeM goods Delhi central dept
qty = 50; up = 8500
tv = qty * up
g = gst_split(tv, 18)
inv = r2(tv + g["cgst"] + g["sgst"])
tds = gst_split(tv, 2)
ex.append({"title": "GeM order — 50 high-back office chairs to a central ministry office, New Delhi (micro MSE seller, Delhi)", "scale": "scale.micro", "state": "state.DL",
           "header": {"document": "doc.tax_invoice", "gem_contract": "GEMC-511687xxxxxxxxx", "contract_value_excl_gst": tv, "buyer_gstin_tds": "07xxxxxxxxxxD (TDS)", "udyam_no": "UDYAM-DL-xx-xxxxxxx", "prc_date": "2026-10-12", "crac": "2026-10-19", "emd": "exempt (MSE)"},
           "lines": [{"item": "Office chair high-back (GeM catalogue)", "hsn": "9401", "qty": qty, "unit_price": up, "amount": tv, "gst_rate": 18}],
           "totals": {"taxable": tv, "cgst_9": g["cgst"], "sgst_9": g["sgst"], "invoice_total": inv, "gst_tds_cgst_1": tds["cgst"], "gst_tds_sgst_1": tds["sgst"],
                      "it_tds": 0, "gem_transaction_charge": 0, "net_paid_pfms": r2(inv - tds["cgst"] - tds["sgst"])},
           "notes": "Contract > ₹2.5 L → GST TDS 2% on ₹4,25,000. No 194C on goods; govt dept not a 194Q buyer. GeM charge nil ≤ ₹10 L (verify). Payment due within 10 days of CRAC (verify)."})
# 2 Works RA bill Maharashtra
work = 4800000
g = gst_split(work, 18)
inv = r2(work + g["cgst"] + g["sgst"])
gtds = r2(work * 0.02); ittds = r2(work * 0.02); sd = r2(work * 0.05); cess = r2(work * 0.01); royalty = 38500; ma = r2(work * 0.10)
net = r2(inv - gtds - ittds - sd - cess - royalty - ma)
ex.append({"title": "State PWD building works — RA bill 3, Nashik (medium contractor)", "scale": "scale.medium", "state": "state.MH",
           "header": {"document": "doc.running_account_bill", "work_order": "WO/EE/PWD-NSK/2026/88", "ra_bill_no": "RA-3", "mb_no": "MB 214 pp 12-40", "tender_premium": "4.5% below SSR (already applied)", "gst_rate_note": "18% assumed post GST 2.0 — verify concessional entry"},
           "lines": [{"desc": "Value of work done this bill (RCC, masonry, plaster)", "sac": "995411", "amount": work, "gst_rate": 18}],
           "totals": {"taxable": work, "cgst_9": g["cgst"], "sgst_9": g["sgst"], "gross_bill": inv,
                      "less_gst_tds_2pct": gtds, "less_it_tds_194c_2pct": ittds, "less_security_deposit_5pct": sd, "less_bocw_cess_1pct": cess, "less_royalty_sand_aggregate": royalty, "less_mobilisation_advance_recovery_10pct": ma,
                      "net_payable": net},
           "notes": "SD % and MA recovery % illustrative; state rules vary. Deductions don't change GST value."})
# 3 Railways IREPS LED fittings, Gujarat supplier → WR Mumbai, LD
qty = 4000; up = 300
tv = qty * up
igst = r2(tv * 0.18)
inv = r2(tv + igst)
delayed_val = r2(tv * 0.40); weeks = 2
ld = r2(delayed_val * 0.005 * weeks)
gtds = r2(tv * 0.02)
net = r2(inv - gtds - ld)
ex.append({"title": "Railways supply via IREPS — LED fittings from Vadodara to Western Railway stores, Mumbai (IGST, GST TDS, LD)", "scale": "scale.small", "state": "state.GJ",
           "header": {"document": "doc.tax_invoice", "contract_no": "WR/IREPS/PO/2026/04xxxx", "inspection_authority": "rites", "inspection_cert_no": "RITES/IC/26/xxxx", "receipt_note_no": "R-note 1123 dt 2026-09-30", "buyer_gstin_tds": "27xxxxxxxxxxD", "place_of_supply": "27-Maharashtra"},
           "lines": [{"item": "LED luminaire 36W (RDSO spec)", "hsn": "9405", "qty": qty, "unit_price": up, "amount": tv, "gst_rate": 18}],
           "totals": {"taxable": tv, "igst_18": igst, "invoice_total": inv, "less_gst_tds_igst_2pct": gtds, "less_ld_0_5pct_x_2wks_on_40pct": ld, "net_paid_ipas": net},
           "notes": "POS (MH) = recipient's state → GST TDS applies even though supplier is in GJ. LD on delayed 40% only. No GST on LD (Circular 178 — verify)."})
# 4 nano panchayat stationery
lines = [("A4 paper ream", 10, 260), ("Register 200 pages", 15, 120), ("Ball pens (box of 10)", 5, 80)]
tot = sum(q * r for _, q, r in lines)
ex.append({"title": "Kasba stationery shop → Gram Panchayat office, Sangli (nano, unregistered)", "scale": "scale.nano", "state": "state.MH",
           "header": {"document": "doc.cash_memo", "registered_gst": False, "quotation_ref": "3 quotations obtained by GP", "payment": "PFMS cheque/e-payment from 15th FC grant after 3-4 weeks"},
           "lines": [{"item": s, "qty": q, "rate": r, "amount": q * r} for s, q, r in lines],
           "totals": {"total": tot, "gst": 0, "gst_tds": 0, "it_tds": 0, "revenue_stamp": "₹1 on receipt only if > ₹5,000 (state rule — verify); not needed here", "net_paid": tot},
           "notes": "Below ₹2.5 L and supplier unregistered → no GST TDS; goods → no 194C."})
# 5 Exempt pure service to municipality
monthly = 1850000
ittds = r2(monthly * 0.02)
ex.append({"title": "Door-to-door solid-waste collection for Pune Municipal Corporation — exempt pure service (243W)", "scale": "scale.medium", "state": "state.MH",
           "header": {"document": "doc.bill_of_supply", "work_order": "PMC/SWM/2025/xx", "period": "Nov-2026"},
           "lines": [{"desc": "Door-to-door collection & transport of MSW — monthly lump sum", "sac": "999423", "amount": monthly, "gst": 0, "exemption": "Notification 12/2017-CT(R) entry 3 (243W function)"}],
           "totals": {"value": monthly, "gst": 0, "gst_tds": 0, "less_it_tds_194c_2pct": ittds, "less_sla_penalty": 25000, "net_paid": r2(monthly - ittds - 25000)},
           "notes": "Exempt → no GST TDS. If vehicles/bins (goods) exceed 25% of value, entry 3A test applies. SAC code 999423 illustrative — verify."})
# 6 GeM large laptops to CPSE (194Q, transaction charge)
qty = 80; up = 60000
tv = qty * up
igst = r2(tv * 0.18)
inv = r2(tv + igst)
gem_chg = min(r2(tv * 0.003), 300000); gem_gst = r2(gem_chg * 0.18)
q194 = r2(max(0, tv - 5000000) * 0.001)
ex.append({"title": "GeM bid — 80 laptops to a CPSE (company), inter-state; GeM transaction charge & 194Q", "scale": "scale.large", "state": "state.KA",
           "header": {"document": "doc.tax_invoice", "gem_contract": "GEMC-511687xxxxxxxxx", "buyer": "CPSE (Companies Act company) — GST TDS only if notified (verify)", "e_invoice_irn": "present"},
           "lines": [{"item": "Laptop i5/16GB/512GB", "hsn": "8471", "qty": qty, "unit_price": up, "amount": tv, "gst_rate": 18}],
           "totals": {"taxable": tv, "igst_18": igst, "invoice_total": inv, "gem_transaction_charge_0_30pct": gem_chg, "gst_on_gem_charge_18": gem_gst,
                      "tds_194q_0_1pct_over_50L_cumulative_assumed_first_order": q194, "net_receipt_before_gem_charge": r2(inv - q194)},
           "notes": "194Q base assumes this is the only purchase from the seller in FY (excess over ₹50 L = 0 here). GeM charge rate/cap verify."})
data["example_invoices"] = ex
v.write(data)
