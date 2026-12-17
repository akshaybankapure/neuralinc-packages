import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/generators/bed"))
from lib import *

v = V("import_export_trade")
c, f = v.c, v.f
EX = ["role.exporter", "role.merchant_exporter", "role.manufacturer"]
IM = ["role.importer", "role.trader_stockist", "role.manufacturer"]
CB = ["role.customs_broker", "role.freight_forwarder"]

# ---------------- header fields
v.hf("invoice_category", "Trade invoice category", "enum", req=True,
     enum=["export_goods_lut", "export_goods_igst_paid", "export_services_lut", "export_services_igst_paid", "sez_supply_lut", "sez_supply_igst_paid", "deemed_export", "merchant_export_0_1pct", "import_purchase", "high_seas_sale", "merchant_trading", "nepal_bhutan_inr_export"],
     en=["export invoice", "supply meant for export", "SEZ supply", "deemed export", "under LUT", "on payment of IGST", "high seas sale"],
     val="Drives tax legend, rate (0 / IGST / 0.1%) and refund route.")
v.hf("iec", "Importer-Exporter Code (IEC)", "code", req=True, en=["IEC", "IE code", "importer exporter code"], val="10 characters (PAN-based) issued by DGFT", ex=["AABCX1234F"])
v.hf("lut_arn", "LUT ARN / bond reference", "code", en=["LUT ARN", "LUT No", "letter of undertaking", "RFD-11 ARN", "bond no"],
     val="Annual LUT in Form GST RFD-11 per FY; ARN typically AD + 2-digit state code + MMYY + digits + check char (verify format)", ex=["AD2703260123456"])
v.hf("export_legend", "Rule 46 export / SEZ legend", "string", en=["supply meant for export under LUT without payment of IGST", "supply meant for export on payment of IGST", "supply meant for SEZ unit"],
     val="Mandatory legend: 'SUPPLY MEANT FOR EXPORT/SUPPLY TO SEZ UNIT OR SEZ DEVELOPER FOR AUTHORISED OPERATIONS UNDER BOND OR LETTER OF UNDERTAKING WITHOUT PAYMENT OF INTEGRATED TAX' or '... ON PAYMENT OF INTEGRATED TAX'.")
v.hf("incoterm", "Incoterms 2020 rule + named place", "enum", req=True, enum=["EXW", "FCA", "FAS", "FOB", "CFR", "CIF", "CPT", "CIP", "DAP", "DPU", "DDP"],
     en=["incoterm", "terms of delivery", "price basis", "FOB", "CIF", "C&F", "CNF", "ex-works"], al={"hi_latn": ["delivery shart"]},
     val="Legacy 'C&F/CNF' = CFR; 'DAT' (2010) ≈ DPU. Named place/port required (e.g. FOB Nhava Sheva).", ex=["FOB Nhava Sheva", "CIF Rotterdam", "EXW Rajkot"])
v.hf("invoice_currency", "Invoice currency", "code", req=True, en=["currency", "USD", "EUR", "GBP", "AED", "INR"], val="ISO 4217; INR allowed for Nepal/Bhutan and RBI-permitted INR settlement (Vostro) trades.")
v.hf("customs_exchange_rate", "Customs notified exchange rate", "number", req=True, en=["exchange rate", "customs rate", "ex rate", "ROE", "conversion rate"],
     val="CBIC notifies import and export rates fortnightly (plus ad-hoc); import rate on BE filing date, export rate on SB filing date (sec 14 Customs Act).")
v.hf("gst_exchange_rate", "Exchange rate for GST value", "number", en=["RBI reference rate", "GST exchange rate"], val="Rule 34 CGST Rules: goods → CBIC customs rate on date of time of supply; services → rate per GAAP on date of time of supply.")
v.hf("shipping_bill_no", "Shipping bill number", "code", en=["SB No", "S/B No", "shipping bill no", "SB"], val="7-digit ICEGATE number with date and port code", ex=["4512378"])
v.hf("shipping_bill_date", "Shipping bill date", "date", en=["SB date"])
v.hf("leo_date", "Let Export Order date", "date", en=["LEO date", "let export order"], val="Date of export for GST refund/time limits; ≥ SB date.")
v.hf("port_code", "Port / ICD / airport / LCS code", "code", req=True, en=["port code", "port of loading", "POL", "port of discharge", "POD", "ICD"],
     val="6-char UN/LOCODE-based customs code: IN + 3 letters + digit (1 sea, 4 air, 6 ICD, 2 LCS – verify)", ex=["INNSA1", "INMUN1", "INMAA1", "INBOM4", "INDEL4", "INTKD6", "INRXL2"])
v.hf("bill_of_entry_no", "Bill of entry number / date / type", "code", en=["BE No", "B/E No", "bill of entry", "into bond BE", "ex-bond BE"], val="7-digit; type home consumption / warehousing / ex-bond", ex=["6234517"])
v.hf("igm_egm", "IGM / EGM number + line", "code", en=["IGM No", "EGM No", "line no", "sub line no"])
v.hf("transport_doc_ref", "B/L / AWB / RR / LR reference", "code", en=["BL No", "MBL", "HBL", "AWB No", "MAWB", "HAWB"])
v.hf("country_destination", "Country of final destination / origin", "code", req=True, en=["country of destination", "country of origin", "final destination"], val="ISO 3166 alpha-2")
v.hf("overseas_party", "Overseas buyer / supplier", "string", req=True, en=["buyer", "consignee", "notify party", "supplier", "shipper", "applicant"])
v.hf("payment_terms", "Payment terms", "enum", enum=["advance", "LC_sight", "LC_usance", "DP", "DA", "CAD", "open_account", "INR_vostro"], en=["payment terms", "LC", "DP", "DA", "CAD", "TT advance"])
v.hf("ad_code", "AD bank code", "code", en=["AD code", "authorised dealer code"], val="Registered at each port in ICEGATE; required for SB and IGST refund credit")
v.hf("scheme_codes", "Export promotion scheme codes", "string", en=["RoDTEP", "drawback", "advance authorisation", "EPCG", "DFIA", "scheme code", "AA No", "EPCG No"],
     val="SB declares whether RoDTEP/drawback claimed; AA/EPCG licence nos and file nos")
v.hf("ebrc_firc", "eBRC / FIRC / FIRA reference", "code", en=["eBRC", "BRC", "FIRC", "FIRA", "bank realisation certificate"], val="Links realisation to SB / invoice")
v.hf("rcmc", "RCMC / EPC membership", "code", en=["RCMC", "EPC", "registration cum membership certificate"])
v.hf("purpose_code", "RBI purpose code", "code", en=["purpose code", "P0102", "P0103", "S0802"], val="E.g. P0103 advance receipts for exports, P0102 export realisation (verify codes)")

# ---------------- line item fields
v.lf("sr_no", "Item serial on invoice/SB", "number", en=["S.No", "item no", "invoice sr"])
v.lf("description", "Goods / service description", "string", req=True, en=["description of goods", "goods", "particulars"])
v.lf("itc_hs", "ITC(HS) / CTH 8-digit code", "code", req=True, en=["HS code", "ITC HS", "CTH", "tariff item", "HSN"], val="8 digits on SB/BE and export invoice (HSN at 8 digits for exports/imports)")
v.lf("qty", "Quantity", "quantity", req=True, en=["qty", "quantity", "pcs"])
v.lf("uqc", "Unit (UQC)", "code", en=["unit", "UQC"], ex=["PCS", "KGS", "MTR", "SET"])
v.lf("unit_price_fc", "Unit price in invoice currency", "money", req=True, en=["unit price", "rate", "price per unit"])
v.lf("amount_fc", "Amount in invoice currency", "money", req=True, en=["amount", "value", "total FC"])
v.lf("fob_value", "FOB value (FC and INR)", "money", req=True, en=["FOB value", "FOB", "free on board value"], val="SB FOB = invoice value − freight − insurance − post-shipment costs per incoterm")
v.lf("freight_fc", "Freight (FC)", "money", en=["freight", "ocean freight", "air freight"])
v.lf("insurance_fc", "Insurance (FC)", "money", en=["insurance", "marine insurance"])
v.lf("commission_discount", "Agency commission / discount on SB", "money", en=["commission", "agency commission", "discount"], val="Declared on SB; reduces FOB for incentives")
v.lf("taxable_value_inr", "GST taxable value (INR)", "money", en=["taxable value", "assessable value GST"])
v.lf("igst_rate", "IGST rate (export/SEZ/import)", "percent", en=["IGST %", "IGST rate"])
v.lf("igst_amount", "IGST amount", "money", en=["IGST", "IGST amt"])
v.lf("drawback_sr", "Drawback schedule serial no. and rate", "code", en=["DBK Sr No", "drawback serial", "DBK rate"])
v.lf("rodtep_rate", "RoDTEP / RoSCTL rate and cap", "percent", en=["RoDTEP %", "RoSCTL %", "RoDTEP rate"], val="% of FOB with per-unit cap (Appendix 4R / RoSCTL schedule)")
v.lf("assessable_value", "Customs assessable value (INR)", "money", en=["assessable value", "AV", "CIF value in INR"], val="= transaction value adjusted to CIF × customs exchange rate")
v.lf("bcd_rate_amt", "BCD rate & amount", "money", en=["BCD", "basic customs duty", "BCD %"])
v.lf("sws_amt", "Social Welfare Surcharge", "money", en=["SWS", "social welfare surcharge"], val="10% of BCD (exempt/varies for some goods – verify)")
v.lf("aidc_amt", "AIDC amount", "money", en=["AIDC", "agriculture infrastructure and development cess"])
v.lf("igst_import_amt", "IGST on import", "money", en=["IGST", "integrated tax on import"])
v.lf("add_sgd_amt", "Anti-dumping / safeguard / CVD", "money", en=["ADD", "anti dumping duty", "safeguard duty", "SGD", "CVD"])
v.lf("exemption_notification", "Customs exemption notification + sl. no.", "string", en=["notfn", "notification no", "exemption notification", "sl no"], val="Captured as printed; FTA preferential notification needs CAROTAR origin certificate")
v.lf("country_of_origin", "Country of origin", "code", en=["COO", "origin"])
v.lf("net_gross_weight", "Net / gross weight", "quantity", unit="unit.kilogram", en=["net wt", "gross wt", "N.W.", "G.W."])
v.lf("packages_marks", "Packages & marks/numbers", "string", en=["no of packages", "marks & nos", "cartons"])
v.lf("end_use", "End use / scheme item reference", "string", en=["end use", "AA item no", "EPCG item"])

# ---------------- charges: export invoice components
v.ch("goods_value_exw", "Goods value ex-works", "base_value", "Price of goods at seller's premises (EXW component of any incoterm price).",
     ["ex-works value", "EXW price", "goods value", "price ex factory"], ["EXW", "ex works", "ex-factory"], ["calc.per_unit"], "qty * unit_price",
     rx=["(?i)\\bex[- ]?(works|factory)\\b", "(?i)\\bEXW\\b"], gst="own_rate", tnotes="Export: zero-rated (LUT nil or IGST paid with refund). Import: part of customs transaction value.", conf="statutory", roles=EX + IM)
v.ch("fob_value", "FOB value", "base_value", "Value of goods loaded on board at port of export; the base for SB, incentives and export realisation.",
     ["FOB", "FOB value", "free on board", "FOB price"], ["FOB", "free on board"], ["calc.formula"], "invoice_value − freight − insurance − post-loading costs (per incoterm) − commission/discount if deducted",
     rx=["(?i)\\bf\\.?o\\.?b\\.?\\b"], co=[f("fob_value")], gst="own_rate", tnotes="Zero-rated supply (sec 16 IGST). Refund under LUT for goods: lower of FOB (SB) and invoice value (rule 89(4) – verify).", conf="verify", roles=EX)
v.ch("pre_carriage_inland", "Pre-carriage / inland haulage to port (export)", "charge", "Factory-to-port/ICD transport included in FCA/FOB/CFR/CIF price.",
     ["inland freight", "pre-carriage", "transport to port", "factory to port", "ICD to port"], ["inland freight", "pre-carriage", "to port"], ["calc.actuals", "calc.per_container"], "actual GTA/rail cost",
     tnotes="Inside FOB; the GTA bill to the exporter is a domestic GTA supply (5% RCM/forward or 18%) – not zero-rated.", conf="statutory", roles=EX)
v.ch("origin_handling_export", "Origin THC / CFS / documentation (export)", "charge", "Port/CFS handling, THC, BL fee, seal, VGM before loading – inside FOB price.",
     ["THC origin", "origin charges", "CFS charges", "port charges", "export handling"], ["THC", "origin charges", "CFS"], ["calc.per_container", "calc.actuals"], "Σ local charges at origin",
     tnotes="Billed to exporter by line/CFS/forwarder with 18% GST (domestic supporting services).", conf="statutory", roles=EX)
v.ch("export_clearance", "Export customs clearance (CHA)", "charge", "Customs broker fee for SB filing, examination, LEO.", ["CHA charges", "clearing charges", "customs clearance", "agency charges"],
     ["CHA", "clearing", "clearance", "agency"], ["calc.flat", "calc.per_container"], "agency fee per SB/container + pure-agent reimbursements", sac="996712", rate=18,
     tnotes="18% on agency fee; govt fees/duties paid as pure agent (rule 33) outside value.", conf="statutory", roles=CB)
v.ch("main_carriage_freight", "Main carriage freight in CFR/CIF/CPT/CIP/DAP/DDP price", "charge", "Ocean/air freight borne by exporter under C- and D-terms and included in invoice price.",
     ["freight", "ocean freight", "air freight", "sea freight", "C&F freight"], ["freight", "ocean freight", "air freight"], ["calc.actuals"], "freight_fc (deduct from invoice to get FOB)",
     rx=["(?i)(ocean|sea|air)\\s*freight"], co=[f("freight_fc")], gst="follows_principal",
     tnotes="On the export invoice it is part of the zero-rated goods value; the exporter's purchase of freight from an Indian forwarder is taxable (sea 5%, air 18%; POS = destination, IGST – verify).", conf="verify", roles=EX)
v.ch("marine_insurance", "Marine cargo insurance (CIF/CIP)", "charge", "Insurance arranged by seller; CIF/CIP minimum 110% of contract value (CIP 2020 requires ICC(A) cover).",
     ["insurance", "marine insurance", "cargo insurance", "ins."], ["insurance", "marine insurance"], ["calc.percent_of_base"], "invoice_value × 110% × premium_rate",
     co=[f("insurance_fc")], rng={"premium_pct": [0.03, 0.3]}, tnotes="Inside zero-rated export value; insurer's premium to exporter 18% (export cargo insurance exemptions – verify).", conf="verify", roles=EX)
v.ch("destination_charges_dap", "Destination handling / delivery (DAP/DPU/DDP)", "charge", "Unloading, destination THC, on-carriage to buyer's place under D-terms.",
     ["destination charges", "DTHC", "delivery charges", "on-carriage"], ["DTHC", "destination", "on-carriage"], ["calc.actuals"], "Σ destination costs", tnotes="Inside export value; services consumed abroad.", conf="common_practice", roles=EX)
v.ch("destination_duties_ddp", "Import duties & taxes at destination (DDP)", "charge", "Foreign import duty/VAT paid by seller under DDP.", ["DDP duties", "import VAT", "destination duty"],
     ["DDP", "duty paid", "import VAT"], ["calc.actuals"], "foreign duty + VAT", gst="outside_scope", tnotes="Foreign tax; excluded from FOB (SB) value.", conf="common_practice", roles=EX)
v.ch("igst_on_export", "IGST paid on export (refund route)", "tax", "Exporter charges IGST on export invoice and gets automatic refund via shipping bill (rule 96).",
     ["IGST", "IGST on export", "integrated tax", "export on payment of IGST"], ["IGST", "payment of integrated tax"], ["calc.percent_of_subtotal"], "taxable_value_inr × igst_rate",
     gst="own_rate", rate=18, inval=False, tnotes="Rate = goods' normal rate (5/18/40 etc.). Refund flows from SB + GSTR-1 table 6A + GSTR-3B match; restrictions for certain notified exporters (rule 96(10)/(4) changes – verify current).", conf="verify", roles=EX)
v.ch("lut_zero_rated", "Zero-rated under LUT (no IGST)", "informational", "Legend line showing supply without payment of IGST under LUT/bond.",
     ["under LUT", "without payment of IGST", "zero rated", "LUT"], ["LUT", "without payment", "zero rated"], ["calc.manual"], "tax = 0; LUT ARN mandatory", rx=["(?i)\\bLUT\\b", "(?i)without\\s+payment\\s+of\\s+(integrated\\s+tax|IGST)"],
     gst="nil", inval=False, tnotes="ITC on inputs refundable (rule 89). Goods must be exported within 3 months of invoice date (extendable – rule 96A) else pay IGST with interest; services: realise forex within the RBI period (verify current limits).", conf="verify", roles=EX)
v.ch("export_duty", "Export duty / cess on export", "tax", "Customs duty on export of notified goods (e.g. certain ores, rice/onion at times – policy changes often).",
     ["export duty", "export cess", "duty on export"], ["export duty", "export cess"], ["calc.percent_of_base"], "FOB_INR × export_duty_rate", gst="non_gst", inval=False,
     tnotes="Second Schedule to Customs Tariff; rates change by notification frequently – verify per item.", conf="verify", roles=EX)
v.ch("rodtep_credit", "RoDTEP benefit (e-scrip)", "informational", "Remission of embedded duties – % of FOB with per-unit caps, issued as transferable e-scrip in ICEGATE.",
     ["RoDTEP", "RoDTEP scrip", "remission"], ["RoDTEP"], ["calc.percent_of_base"], "min(FOB_INR × rate, qty × cap)", rx=["(?i)\\bro\\s*d\\s*tep\\b"], co=[f("rodtep_rate")], gst="not_applicable", inval=False,
     tnotes="Income for exporter; sale of scrip is goods with nil GST (duty credit scrips exempt – verify). Coverage for AA/EOU/SEZ exports extended periodically – verify current window.", conf="verify", roles=EX, ledger="Export Incentive Income", side="cr")
v.ch("rosctl_credit", "RoSCTL (apparel & made-ups)", "informational", "Rebate of state & central taxes and levies for apparel (ch 61, 62) and made-ups (ch 63).",
     ["RoSCTL", "rebate of state and central taxes"], ["RoSCTL"], ["calc.percent_of_base"], "min(FOB_INR × rate, cap)", rx=["(?i)\\bro\\s*sctl\\b"], gst="not_applicable", inval=False,
     tnotes="Scheme validity extended periodically (verify end date). Not with RoDTEP on same item.", conf="verify", roles=EX, ledger="Export Incentive Income", side="cr")
v.ch("duty_drawback", "Duty drawback (AIR / brand rate)", "informational", "Refund of customs duty on imported inputs (All Industry Rate % of FOB with cap, or brand rate).",
     ["drawback", "DBK", "duty drawback", "AIR drawback", "brand rate"], ["drawback", "DBK"], ["calc.percent_of_base"], "min(FOB_INR × AIR%, qty × cap)", rx=["(?i)\\bd\\.?b\\.?k\\b", "(?i)draw\\s*back"],
     co=[f("drawback_sr")], gst="not_applicable", inval=False, tnotes="Claimed on SB; credited to bank via PFMS after EGM. Customs-only AIR vs composite; conditions when IGST refund claimed – verify.", conf="verify", roles=EX)
v.ch("overseas_agent_commission", "Commission to overseas agent", "deduction", "Commission payable to foreign buying/selling agent – declared on SB; reduces net realisation.",
     ["agency commission", "commission to agent", "foreign commission", "overseas commission"], ["commission", "agent"], ["calc.percent_of_base"], "FOB × commission_pct",
     co=[f("commission_discount")], rng={"pct_of_FOB": [1, 10]}, gst="outside_scope", inval=False,
     tnotes="Commission to foreign agent for services of procuring orders abroad: POS for intermediary = location of intermediary (abroad) → not import of service in India (verify). RBI limits for commission remittance – verify.", conf="verify", roles=EX)
v.ch("export_discount", "Export invoice discount / claim", "discount", "Trade discount or quality claim allowed to buyer; must be declared on SB or regularised via EDPMS write-off/reduction.",
     ["discount", "claim", "quality claim", "short shipment claim"], ["discount", "claim"], ["calc.percent_of_base", "calc.flat"], "invoice × pct or flat", roles=EX)
v.ch("bank_charges_realisation", "Foreign bank / correspondent charges on realisation", "deduction", "Charges deducted by remitting/intermediary banks – BRC shows net realised.",
     ["bank charges", "foreign bank charges", "OUR/BEN/SHA charges", "intermediary charges"], ["bank charges", "SHA", "BEN"], ["calc.actuals"], "invoice_fc − amount_credited_fc",
     gst="outside_scope", inval=False, tnotes="Foreign bank charges outside India: no GST; Indian bank's charges/forex conversion attract 18% GST on notional value (rule 32(2)(a) value of money changing – verify).", conf="verify", roles=EX)
v.ch("forex_gain_loss", "Exchange fluctuation gain / loss", "adjustment", "Difference between INR booked at invoice date and INR realised.", ["exchange difference", "forex gain", "forex loss", "exchange fluctuation"],
     ["exchange difference", "forex gain", "forex loss"], ["calc.formula"], "fc_realised × bank_rate − fc_invoiced × booking_rate", gst="not_applicable", inval=False,
     tnotes="No GST adjustment for exports; for imports duty is fixed on BE-date customs rate.", conf="common_practice", roles=EX + IM, ledger="Forex Gain/Loss", side="cr")
v.ch("lc_charges", "LC opening / advising / negotiation / discounting charges", "charge", "Bank fees in documentary credit trade.", ["LC charges", "negotiation charges", "advising charges", "discounting", "usance interest"],
     ["LC", "negotiation", "advising", "discount"], ["calc.percent_of_base", "calc.flat"], "LC_value × pct with min", sac="997113", rate=18, gst="own_rate", tnotes="Indian bank fees 18%; usance interest/discount exempt as interest.", conf="common_practice", roles=EX + IM)
v.ch("ecgc_premium", "ECGC / export credit insurance premium", "charge", "Export credit risk insurance on buyer/country.", ["ECGC premium", "export credit insurance"], ["ECGC"], ["calc.percent_of_base"], "invoice × premium_rate",
     gst="own_rate", rate=18, tnotes="Taxable insurance service (export credit insurance exemptions – verify).", conf="verify", roles=EX)
v.ch("coo_legalisation", "Certificate of origin / legalisation / attestation fees", "charge", "Chamber/EIC/EPC certificate of origin (preferential via DGFT e-CoO), embassy legalisation.",
     ["certificate of origin", "COO", "legalisation", "attestation", "chamber fee"], ["certificate of origin", "COO", "legalisation"], ["calc.flat"], "per certificate",
     tnotes="Govt/embassy fees often pure-agent reimbursement; agency fee 18%.", conf="common_practice", roles=EX + CB)
v.ch("inspection_psi", "Pre-shipment inspection / EIC / third-party inspection", "charge", "Quality inspection by EIC/EIA (food, seafood, egg), SGS/BV, buyer-nominated.",
     ["inspection charges", "PSI", "EIC", "survey charges"], ["inspection", "PSI", "survey"], ["calc.flat", "calc.percent_of_base"], "per lot or % of FOB", sac="998346", rate=18, gst="own_rate", conf="verify", roles=EX)
v.ch("fumigation_phyto", "Fumigation / phytosanitary certificate", "charge", "Methyl bromide/ALP fumigation (ISPM-15 pallets), plant quarantine certificate.",
     ["fumigation", "phytosanitary", "ISPM 15", "MBR fumigation", "phyto"], ["fumigation", "phyto"], ["calc.per_container", "calc.flat"], "per container + certificate fee",
     rate=18, gst="own_rate", tnotes="Fumigation of agricultural produce may be exempt – verify.", conf="verify", roles=EX + CB)
v.ch("export_packing", "Export packing / seaworthy packing / palletisation", "charge", "Packing for export shown separately on invoice.", ["export packing", "seaworthy packing", "palletisation", "crating"],
     ["export packing", "crating", "pallets"], ["calc.flat", "calc.per_piece"], "per package", tnotes="Part of zero-rated export value (follows goods).", roles=EX)
v.ch("deemed_export_supply", "Deemed export supply (AA/EPCG/EOU)", "base_value", "Supply of goods manufactured in India to Advance Authorisation holders, EPCG holders, EOUs etc. (sec 147) – GST charged, refund available.",
     ["deemed export", "supply against advance authorisation", "supply to EOU", "supply against EPCG"], ["deemed export", "EOU", "advance authorisation", "EPCG"], ["calc.per_unit"], "qty × price; GST at normal rate; refund by recipient or supplier",
     gst="own_rate", tnotes="Notified deemed exports (Notification 48/2017-CT). Payment in INR acceptable. FTP deemed-export benefits separate (verify).", conf="statutory", roles=["role.manufacturer"])
v.ch("merchant_export_0_1", "Supply to merchant exporter at 0.1%", "tax", "Concessional GST 0.1% on supply of goods by a registered supplier to a registered merchant exporter for export within 90 days.",
     ["0.1% GST", "merchant exporter supply", "concessional rate 0.1%"], ["0.1%", "merchant exporter", "0.05%"], ["calc.percent_of_subtotal"], "taxable_value × 0.1% (CGST 0.05 + SGST 0.05 or IGST 0.1)",
     gst="own_rate", rate=0.1, inval=False, tnotes="Notification 40/2017-CT(R) & 41/2017-IT(R): export within 90 days, ME registered with EPC, goods moved directly to port/ICD/registered warehouse, SB to show supplier's GSTIN & invoice.", conf="statutory", roles=["role.merchant_exporter", "role.manufacturer"])
v.ch("sez_supply", "Supply to SEZ unit/developer (zero-rated)", "base_value", "Zero-rated supply for authorised operations – under LUT (no IGST) or with IGST and refund to supplier.",
     ["SEZ supply", "supply to SEZ", "SEZ unit", "authorised operations"], ["SEZ", "authorised operations"], ["calc.per_unit"], "qty × price; IGST 0 under LUT or full IGST with refund",
     gst="own_rate", tnotes="Sec 16 IGST; always inter-state (IGST) even if same state; endorsement by SEZ specified officer; DTA clearance from SEZ is an import (BE).", conf="statutory", roles=EX + ["role.service_provider"])
v.ch("export_service_fee", "Export of services fee", "base_value", "Service consideration from a foreign client meeting sec 2(6) IGST conditions.",
     ["professional fees", "service fee", "consulting fee", "software services export"], ["export of services", "service fee"], ["calc.flat", "calc.per_time"], "agreed fee in FC",
     gst="own_rate", tnotes="Zero-rated: supplier in India, recipient outside, POS outside India, payment in convertible FX (or INR as RBI permits), not between distinct persons. LUT → nil.", conf="statutory", roles=["role.service_provider"])
v.ch("firc_bank_charges", "Inward remittance / FIRA charges", "charge", "Indian bank charges for crediting export proceeds and issuing FIRA/FIRC.", ["inward remittance charges", "FIRC charges", "FIRA charges"],
     ["FIRC", "FIRA", "inward remittance"], ["calc.flat"], "flat per remittance", gst="own_rate", rate=18, conf="common_practice", roles=EX + ["role.service_provider"])

# ---------------- import side
v.ch("assessable_value", "Customs assessable value (CIF)", "base_value", "Transaction value adjusted to CIF at place of importation × customs exchange rate (sec 14, CVR 2007).",
     ["assessable value", "AV", "CIF value", "ass. value"], ["assessable value", "AV", "CIF"], ["calc.formula"], "(FOB + freight + insurance + rule-10 additions) × customs_rate",
     rx=["(?i)ass(essable)?\\.?\\s*val(ue)?", "(?i)\\bc\\.?i\\.?f\\b"], co=[f("assessable_value")], gst="not_applicable", inval=False,
     tnotes="Base for BCD. Freight not ascertainable → 20% of FOB; insurance not ascertainable → 1.125% of FOB; air freight capped at 20% of FOB (verify); landing charges 1% removed (2017 – verify).", conf="verify", roles=IM)
v.ch("freight_valuation_proxy", "Freight for valuation (actual / 20% FOB proxy)", "adjustment", "Freight added to FOB contracts for AV.", ["freight", "freight 20%"], ["freight", "20% of FOB"], ["calc.actuals", "calc.percent_of_base"],
     "actual_freight or 0.20 × FOB", gst="not_applicable", inval=False, conf="verify", roles=IM)
v.ch("insurance_valuation_proxy", "Insurance for valuation (actual / 1.125% FOB)", "adjustment", "Insurance added for AV.", ["insurance", "1.125%"], ["insurance", "1.125"], ["calc.actuals", "calc.percent_of_base"],
     "actual_insurance or 0.01125 × FOB", gst="not_applicable", inval=False, conf="verify", roles=IM)
v.ch("landing_charges_legacy", "Landing charges 1% (legacy)", "informational", "Historical 1% loading/unloading/handling addition to CIF – omitted from 2017; old calculators still add it.",
     ["landing charges", "1% landing"], ["landing charges"], ["calc.manual"], "do not add for current BEs; flag", gst="not_applicable", inval=False, conf="verify", roles=IM)
v.ch("bcd", "Basic Customs Duty", "tax", "Duty on AV per First Schedule rate or exemption/FTA notification.", ["BCD", "basic customs duty", "basic duty"], ["BCD", "basic customs duty"], ["calc.percent_of_base"],
     "AV × bcd_rate", rx=["(?i)\\bB\\.?C\\.?D\\b"], co=[f("bcd_rate_amt")], gst="non_gst", inval=False, tnotes="Not creditable as GST ITC; cost of goods.", conf="statutory", roles=IM)
v.ch("sws", "Social Welfare Surcharge", "tax", "10% of aggregate customs duties (BCD); exemptions for some goods.", ["SWS", "social welfare surcharge"], ["SWS", "social welfare"], ["calc.percent_of_base"],
     "BCD × 10% (AIDC usually excluded from SWS base – verify)", rx=["(?i)\\bS\\.?W\\.?S\\b"], co=[f("sws_amt")], gst="non_gst", inval=False, conf="verify", roles=IM)
v.ch("aidc", "Agriculture Infrastructure & Development Cess", "tax", "Cess on specified imports (gold, silver, certain agri, fertilisers, etc.) with BCD lowered to compensate.", ["AIDC", "agri infra cess"], ["AIDC"], ["calc.percent_of_base"],
     "AV × aidc_rate", rx=["(?i)\\bA\\.?I\\.?D\\.?C\\b"], co=[f("aidc_amt")], gst="non_gst", inval=False, tnotes="Item list/rates revised in Budgets (verify).", conf="verify", roles=IM)
v.ch("igst_import", "IGST on import of goods", "tax", "IGST at goods' GST rate on AV + BCD + SWS + AIDC (+ other customs duties as per sec 3(7)/(8) CTA).", ["IGST", "integrated tax", "IGST on import", "additional duty"],
     ["IGST"], ["calc.percent_of_base"], "(AV + BCD + SWS + AIDC [+ ADD/SGD?]) × igst_rate", co=[f("igst_import_amt")], gst="own_rate", inval=False,
     tnotes="ITC available to importer (BE in ICEGATE flows to GSTR-2B). Whether ADD/safeguard enter the IGST base – verify (sec 3(8) CTA).", conf="verify", roles=IM)
v.ch("anti_dumping", "Anti-dumping duty", "tax", "Origin/exporter-specific duty under sec 9A CTA (often USD/MT or % of AV).", ["ADD", "anti dumping duty", "anti-dumping"], ["anti dumping", "ADD"], ["calc.percent_of_base", "calc.per_weight"],
     "AV × rate | qty_mt × USD_per_mt × customs_rate | reference-price shortfall", co=[f("add_sgd_amt")], gst="non_gst", inval=False, conf="statutory", roles=IM)
v.ch("safeguard_duty", "Safeguard duty / safeguard QR", "tax", "Duty under sec 8B CTA on import surges.", ["safeguard duty", "SGD"], ["safeguard"], ["calc.percent_of_base"], "AV × rate", gst="non_gst", inval=False, conf="statutory", roles=IM)
v.ch("countervailing_duty", "Countervailing duty on subsidised imports (sec 9)", "tax", "Anti-subsidy duty (distinct from legacy CVD = additional duty, replaced by IGST).", ["CVD", "countervailing duty", "anti-subsidy duty"], ["countervailing", "anti-subsidy"],
     ["calc.percent_of_base"], "AV × rate", gst="non_gst", inval=False, tnotes="Legacy 'CVD' on pre-2017 BEs meant additional duty of customs (now IGST).", conf="statutory", roles=IM)
v.ch("compensation_cess_import_legacy", "Compensation cess on import (legacy)", "tax", "GST compensation cess on imports – abolished for all goods from 1 Feb 2026.", ["compensation cess", "GST cess"], ["comp cess", "compensation cess"], ["calc.percent_of_base"],
     "historical only after 1 Feb 2026", gst="not_applicable", inval=False, conf="statutory", roles=IM)
v.ch("health_cess_import", "Health cess on medical devices / other customs cesses", "tax", "Other customs cesses on specified goods (e.g. health cess on medical devices – verify current status).", ["health cess", "customs cess"], ["health cess"],
     ["calc.percent_of_base"], "AV × rate", gst="non_gst", inval=False, conf="verify", roles=IM)
v.ch("be_late_filing_charge", "Late filing charge for bill of entry", "charge", "Charges for filing BE after the prescribed time (advance/arrival-based deadline, sec 46(3)).", ["late filing charges", "BE late fee"], ["late filing"],
     ["calc.per_time"], "days_late × rate_per_day (verify slabs)", gst="non_gst", inval=False, conf="verify", roles=IM)
v.ch("customs_interest_penalty", "Customs interest / penalty / redemption fine", "tax", "Interest on late duty payment, penalties, fines in lieu of confiscation.", ["interest", "penalty", "redemption fine", "RF", "PP"],
     ["interest", "penalty", "redemption fine"], ["calc.formula"], "duty × rate × days/365 | adjudicated", gst="non_gst", inval=False, conf="statutory", roles=IM)
v.ch("high_seas_sale_margin", "High-seas sale price / margin", "base_value", "Sale of goods in transit before BE filing by transfer of documents; buyer becomes importer.", ["high seas sale", "HSS", "high sea sale commission"],
     ["high seas", "HSS"], ["calc.formula"], "HSS price = CIF cost + margin; customs AV = HSS price (or CIF + actual commission, legacy 2% loading – verify)", rx=["(?i)high\\s*seas?\\s*sale"],
     gst="outside_scope", tnotes="Schedule III para 8(b): neither supply of goods nor services; IGST paid once at customs by the final buyer.", conf="statutory", roles=["role.importer", "role.trader_stockist"])
v.ch("merchant_trading_margin", "Merchant trading (third-country) sale", "base_value", "Goods bought from one foreign country and sold to another without entering India.", ["merchant trade", "MTT", "third country trade"],
     ["merchant trade", "third country"], ["calc.formula"], "sale_fc − purchase_fc", gst="outside_scope", tnotes="Schedule III para 7: outside GST; RBI merchanting trade rules (time limits, outlay) – verify.", conf="statutory", roles=["role.merchant_exporter", "role.trader_stockist"])
v.ch("cha_agency_import", "CHA / customs broker agency charges (import)", "charge", "Agency fee for BE filing, examination, out-of-charge.", ["CHA charges", "agency charges", "clearing charges", "brokerage"],
     ["CHA", "agency", "clearing"], ["calc.flat", "calc.per_container"], "fee per BE/container", sac="996712", rate=18, gst="own_rate", conf="statutory", roles=CB)
v.ch("duty_reimbursement_pure_agent", "Duty & govt fees paid on behalf (pure agent)", "reimbursement", "CHA pays duty/stamp/fees on importer's behalf and recovers at actuals.", ["duty paid on your behalf", "reimbursement", "duty reimbursement"],
     ["reimbursement", "on your behalf", "duty paid"], ["calc.actuals"], "exact amount paid with challan", gst="not_applicable", inval=False,
     tnotes="Rule 33 CGST: excluded only if recipient is liable, authorised, separately shown, actual amount, and agent's own supply is separate.", conf="statutory", roles=CB)
v.ch("port_cfs_import_charges", "Port / CFS / line local charges (import)", "charge", "THC, DO, CFS handling, ground rent, scanning, line detention (bill from each provider).",
     ["CFS charges", "ground rent", "DO charges", "THC", "detention", "scanning"], ["CFS", "ground rent", "DO", "THC"], ["calc.actuals", "calc.per_container"], "per provider invoice",
     gst="own_rate", rate=18, tnotes="18% supporting services; invoice should be in importer's name to claim ITC.", conf="statutory", roles=IM + CB)
v.ch("import_compliance_fees", "BIS / FSSAI / plant & animal quarantine / drug controller fees", "reimbursement", "Regulatory testing and NOC fees on imports.", ["FSSAI fee", "PQ fee", "quarantine fee", "BIS fee", "ADC NOC"],
     ["FSSAI", "quarantine", "BIS", "NOC"], ["calc.actuals"], "as levied", gst="non_gst", inval=False, tnotes="Govt fees; laboratory testing by private labs 18%.", conf="common_practice", roles=IM)
v.ch("remittance_import_charges", "Outward remittance / forex conversion charges", "charge", "Bank charges and margin for import payment.", ["TT charges", "remittance charges", "SWIFT charges", "forex margin"],
     ["TT", "SWIFT", "remittance"], ["calc.flat", "calc.slab"], "flat + GST on value of money changing", gst="own_rate", rate=18, conf="common_practice", roles=IM)
v.ch("import_services_rcm", "IGST on import of services (RCM)", "tax", "Importer of services pays IGST under RCM (e.g. foreign consultancy, software, freight forwarding by foreign agent).", ["IGST RCM", "import of services", "reverse charge"],
     ["RCM", "import of service"], ["calc.percent_of_subtotal"], "service_value_inr × 18%", gst="rcm", rate=18, inval=False, tnotes="Sec 5(3) IGST; TDS u/s 195 (it_1961) / s.393(2) (it_2025 – verify).", conf="verify", roles=IM)
v.ch("nepal_bhutan_inr_export", "Export to Nepal/Bhutan against INR", "base_value", "Goods exported via land customs stations (Raxaul, Sonauli, Jogbani, Jaigaon) with payment in INR.",
     ["export to Nepal", "export to Bhutan", "INR export", "LCS export"], ["Nepal", "Bhutan", "Raxaul", "Jaigaon", "Birgunj", "Phuentsholing"], ["calc.per_unit"], "qty × INR price",
     gst="own_rate", tnotes="Goods export zero-rated irrespective of currency; export benefits for INR exports subject to FTP conditions; services to Nepal/Bhutan for INR: exemption entry (verify).", conf="verify", roles=EX)

# ---------------- compliance
v.comp("iec", "IEC registration & annual update", "Any import/export (except notified exemptions)", "DGFT IEC (PAN-based); update details annually between April–June or IEC is de-activated (verify window).", "verify")
v.comp("lut", "LUT for zero-rated supplies", "Export/SEZ supply without IGST", "Form GST RFD-11 for each FY before first such supply; quote ARN on invoices.", "statutory")
v.comp("export_time_limit", "Time limit to export / realise", "Goods invoiced under LUT", "Goods to be exported within 3 months of invoice (extendable) and services' payment realised within RBI period, else IGST with interest (rule 96A).", "statutory")
v.comp("igst_refund_sb", "IGST refund through shipping bill", "Export on payment of IGST", "SB is the refund application once EGM filed and GSTR-1/3B match; errors (SB005, SB006 etc.) block refunds.", "statutory")
v.comp("realisation_fema", "Export realisation & EDPMS/IDPMS", "Every export/import with foreign payment", "Realise export proceeds within the RBI-prescribed period (9 months generally; verify current regulation); bank reports in EDPMS; import payments tracked in IDPMS; eBRC from DGFT.", "verify")
v.comp("icegate_ad_code", "ICEGATE registration & AD code", "Exporters/importers", "Register AD code at each port; bank account validation (PFMS) for drawback/IGST refunds.", "statutory")
v.comp("advance_be", "Bill of entry filing timeline", "All imports", "BE to be filed before end of day preceding arrival (advance) or within prescribed time; late filing charges (verify current rule).", "verify")
v.comp("carotar", "CAROTAR 2020 – preferential origin", "Claiming FTA concessional duty", "Importer must possess origin information and certificate; customs may verify.", "statutory")
v.comp("aa_epcg", "Advance Authorisation / EPCG obligations", "Duty-free imports under FTP schemes", "AA: export obligation (typically 18 months – verify); EPCG: EO 6× duty saved over 6 years (verify FTP 2023 paras); bond/BG with customs.", "verify")
v.comp("product_regs", "Import product regulations", "Notified goods", "BIS CRS/QCOs, FSSAI import clearance, plant quarantine, legal metrology labelling, EPR registration for plastics/e-waste/batteries.", "statutory")
v.comp("rcmc", "RCMC from EPC", "Claiming FTP benefits", "Registration-cum-membership certificate from the relevant export promotion council.", "statutory")
v.comp("hsn_8digit", "8-digit HSN on export/import documents", "Exports/imports", "SB/BE and export invoices use 8-digit ITC(HS).", "common_practice")

# ---------------- rules
v.rule("cif_identity", "CIF = FOB + freight + insurance (in FC), ±0.01", "error")
v.rule("fob_from_incoterm", "FOB(SB) = invoice − freight (CFR/CIF/CPT/CIP/DAP/DPU/DDP) − insurance (CIF/CIP) − destination costs/duties (D-terms); EXW: FOB = invoice + inland + origin charges", "error")
v.rule("av_calc", "AV_INR = CIF_FC × customs_import_rate(BE date) ± ₹1; freight proxy 20% FOB and insurance 1.125% FOB only when actuals not ascertainable", "error")
v.rule("bcd_sws_igst", "BCD = AV × rate; SWS = BCD × 10% (unless exempt); IGST = (AV + BCD + SWS + AIDC) × rate", "error")
v.rule("lut_legend", "If IGST = 0 on export/SEZ invoice → LUT ARN and Rule-46 'without payment' legend present", "error")
v.rule("igst_legend", "If IGST > 0 on export invoice → 'on payment of integrated tax' legend; IGST = taxable × goods rate", "error")
v.rule("export_igst_type", "Exports and SEZ supplies are inter-state: IGST only, never CGST/SGST", "error")
v.rule("merchant_rate", "0.1% supply: rate exactly 0.1% (0.05+0.05 or IGST 0.1) and merchant exporter GSTIN + EPC registration noted", "error")
v.rule("currency_conversion", "Goods: INR value = FC × CBIC rate on time of supply (rule 34); services: GAAP/RBI rate", "warn")
v.rule("leo_after_sb", "LEO date ≥ SB date; SB date ≥ invoice date", "warn")
v.rule("rodtep_cap", "RoDTEP = min(FOB_INR × rate, qty × cap)", "warn")
v.rule("realisation_match", "BRC realised FC + bank charges + declared commission/discount ≈ invoice FC", "warn")
v.rule("hss_no_gst", "High-seas sale invoice carries no GST; BE in buyer's name", "error")
v.rule("landing_charges_flag", "No 1% landing charge in AV for BEs after 2017", "warn")
v.rule("hsn_8", "ITC(HS) 8 digits on SB/BE lines", "warn")

data = {
 "id": "vert.import_export_trade",
 "name": "Import-export trade overlay (exports, imports, SEZ, deemed exports, high-seas & merchant trade)",
 "sector": "mixed",
 "summary": "Overlay applied on top of any manufacturing, trading or service vertical when goods or services cross the Indian customs frontier or move to SEZs/EOUs. Covers export invoices (LUT vs IGST-paid), commercial invoice & packing list, shipping bill (SB no., LEO date, port code), incoterm-driven derivation of FOB/CIF, customs assessable value and duty stack (BCD, SWS, AIDC, IGST, ADD/safeguard), exchange-rate rules (CBIC fortnightly customs rates, rule 34), incentives (RoDTEP, RoSCTL, drawback), FTP schemes (Advance Authorisation, EPCG, deemed exports, 0.1% merchant-export supply), SEZ/FTWZ supplies, high-seas and merchant trade outside GST, Nepal/Bhutan INR exports, export of services (LUT, FIRC/FIRA) and realisation (eBRC, EDPMS).",
 "subsegments": [
  {"id": "vert.import_export_trade.manufacturer_exporter", "name": "Manufacturer-exporter", "notes": "Exports own goods; uses AA/EPCG, drawback, RoDTEP.", "billing_specifics": ["Export invoice + packing list + SB; LUT or IGST-paid route", "Incentive income booked on LEO/EGM", "Domestic purchases under AA without GST (invalidation/ARO) – verify"]},
  {"id": "vert.import_export_trade.merchant_exporter", "name": "Merchant exporter", "notes": "Buys from domestic manufacturers and exports.", "billing_specifics": ["Purchases at 0.1% GST with conditions", "SB shows supplier GSTIN/invoice", "Often uses IGST route for refund, or LUT + ITC refund"]},
  {"id": "vert.import_export_trade.importer_trader", "name": "Importer-trader / distributor", "notes": "Imports and resells domestically.", "billing_specifics": ["Landed cost = AV + duties (non-creditable) + port/CFS/CHA + inland freight; IGST creditable", "Sale invoice in INR with GST", "High-seas sales before BE"]},
  {"id": "vert.import_export_trade.eou_sez_unit", "name": "EOU / SEZ unit", "notes": "Duty-free procurement, export obligation / NFE.", "billing_specifics": ["Supplies to SEZ zero-rated", "DTA clearances from SEZ = imports with BE", "EOU procurement = deemed export"]},
  {"id": "vert.import_export_trade.service_exporter", "name": "Service exporter (IT, consulting, BPO, design)", "notes": "", "billing_specifics": ["Invoice in FC under LUT", "FIRA/FIRC per remittance", "Intermediary services taxable in India (POS = supplier location)"]},
  {"id": "vert.import_export_trade.ecommerce_courier_exporter", "name": "E-commerce / courier / postal exporter", "notes": "Small sellers exporting via CSB-V courier or postal (Dak Ghar Niryat Kendra).", "billing_specifics": ["Low-value invoices in FC/INR via marketplace", "LUT; eBRC via marketplace/payment aggregator settlements (verify)"]},
  {"id": "vert.import_export_trade.border_trade", "name": "Land-border trade (Nepal, Bhutan, Bangladesh, Myanmar)", "notes": "LCS/ICP crossings.", "billing_specifics": ["INR invoices to Nepal/Bhutan", "Bangladesh exports via Petrapole/Benapole with USD/INR", "Truck-based; customs at LCS"]},
  {"id": "vert.import_export_trade.high_seas_merchanting", "name": "High-seas seller / merchanting trader", "notes": "", "billing_specifics": ["No GST on HSS or merchant trade (Schedule III)", "HSS agreement, endorsed BL", "Merchanting: matching inward/outward legs within RBI rules"]}
 ],
 "typical_roles": ["role.exporter", "role.merchant_exporter", "role.importer", "role.manufacturer", "role.trader_stockist", "role.customs_broker", "role.freight_forwarder", "role.commission_agent", "role.service_provider", "role.ecommerce_seller"],
 "typical_channels": ["chan.export", "chan.import", "chan.b2b_credit", "chan.marketplace"],
 "hsn_sac": [
  {"code": "ITC(HS) 8-digit", "description": "Goods classified per Customs Tariff; GST rate follows goods (0/5/18/40 etc.)", "gst_rate_pct": 18, "notes": "Rate shown is default; take goods rate from HSN map.", "confidence": "common_practice"},
  {"code": "996712", "description": "Customs house agency services", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
  {"code": "996713", "description": "Clearing and forwarding services", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
  {"code": "996521", "description": "Coastal & transoceanic water transport of goods", "gst_rate_pct": 5, "notes": "Freight purchased by exporter (export freight taxable since Oct 2022 – verify).", "confidence": "verify"},
  {"code": "996531", "description": "Air transport of goods", "gst_rate_pct": 18, "notes": "", "confidence": "verify"},
  {"code": "997113", "description": "Financial services – LC, forex, bank charges", "gst_rate_pct": 18, "notes": "Interest/discount exempt.", "confidence": "common_practice"},
  {"code": "996211", "description": "Commission agent / indent agent services (wholesale on fee basis)", "gst_rate_pct": 18, "notes": "Indian agent of foreign supplier = intermediary, POS India → taxable.", "confidence": "verify"}
 ],
 "billing_models": ["bm.per_piece", "bm.weight_based", "bm.contract_rate", "bm.commission", "bm.percentage_of_value", "bm.cost_plus"],
 "header_fields": v.hfields, "line_item_fields": v.lfields, "charge_elements": v.charges,
 "uses_universal_charges": ["chg.base_price", "chg.trade_discount", "chg.packing_forwarding", "chg.freight_outward", "chg.insurance_transit", "chg.bank_charges", "chg.documentation_fee", "chg.certification_fee", "chg.testing_inspection", "chg.demurrage", "chg.detention", "chg.reimbursement_pure_agent", "chg.brokerage_commission", "chg.advance_adjusted", "chg.igst", "chg.compensation_cess_legacy", "chg.round_off", "chg.tds_income_tax"],
 "computation_order": steps(
  ("Classify flow", "export goods / export services / SEZ / deemed / merchant 0.1% / import / HSS / merchanting / Nepal-Bhutan", "flow"),
  ("Invoice value FC", "Σ qty × unit_price_fc − discounts + packing (if separately charged)", "invoice_fc"),
  ("Strip to FOB (export)", "FOB = invoice − freight (C/D terms) − insurance (CIF/CIP) − destination costs (D terms) − foreign duties (DDP) − commission if paid abroad; EXW: FOB = invoice + inland + origin handling", "fob_fc"),
  ("Convert export values", "FOB_INR = FOB_fc × CBIC export rate (SB date); GST value = invoice_fc × CBIC rate on time of supply (goods) / GAAP rate (services)", "fob_inr, taxable_inr"),
  ("Export tax", "LUT → 0; IGST route → taxable_inr × goods rate (refund via SB); merchant supply → 0.1%", "export_tax"),
  ("Incentives", "RoDTEP = min(FOB_INR × rate, qty × cap); RoSCTL similarly; drawback = min(FOB_INR × AIR%, cap)", "incentives"),
  ("Realisation", "INR realised = FC credited × bank rate; forex diff = INR realised − INR booked; BRC links SB", "realisation"),
  ("Build CIF (import)", "CIF_fc = FOB + freight(actual | 20% FOB; air capped 20% FOB – verify) + insurance(actual | 1.125% FOB) + rule-10 additions (royalty, commissions, assists); EXW contract: + foreign inland & loading", "cif_fc"),
  ("Assessable value", "AV = CIF_fc × CBIC import rate on BE filing date (no 1% landing charge)", "av_inr"),
  ("BCD", "AV × BCD rate (tariff or exemption/FTA notification)", "bcd"),
  ("SWS & AIDC", "SWS = BCD × 10% (unless exempt); AIDC = AV × rate where notified", "sws, aidc"),
  ("Trade remedies", "ADD / safeguard / anti-subsidy per notification (ad valorem or specific)", "add"),
  ("IGST on import", "(AV + BCD + SWS + AIDC [+ ADD/SGD as per law – verify]) × goods rate", "igst_import"),
  ("Total duty", "BCD + SWS + AIDC + ADD + IGST (+ late filing/interest)", "duty_payable"),
  ("Landed cost", "AV + non-creditable duties + port/CFS/CHA (net of creditable GST) + inland freight; IGST import → ITC", "landed_cost")
 ),
 "documents": [
  {"doc": "doc.proforma_invoice", "when": "Quotation / advance payment / LC opening", "mandatory": False},
  {"doc": "doc.export_invoice", "when": "Every export of goods/services; Rule-46 legend, LUT ARN or IGST", "mandatory": True},
  {"doc": "doc.commercial_invoice", "when": "Customs/commercial copy for buyer and bank; may differ in format from GST export invoice", "mandatory": True},
  {"doc": "doc.packing_list", "when": "Every physical export/import", "mandatory": True},
  {"doc": "doc.shipping_bill", "when": "Export customs declaration (SB no., date, port code, LEO)", "mandatory": True},
  {"doc": "doc.bill_of_entry", "when": "Import customs declaration (home consumption / warehousing / ex-bond)", "mandatory": True},
  {"doc": "doc.bill_of_lading_master", "when": "Sea shipments (line BL)", "mandatory": False},
  {"doc": "doc.bill_of_lading_house", "when": "NVOCC/forwarder BL", "mandatory": False},
  {"doc": "doc.sea_waybill", "when": "Non-negotiable sea transport doc", "mandatory": False},
  {"doc": "doc.airway_bill_master", "when": "Air shipments (airline)", "mandatory": False},
  {"doc": "doc.airway_bill_house", "when": "Air consol (forwarder)", "mandatory": False},
  {"doc": "doc.delivery_order", "when": "Import cargo release by line/forwarder", "mandatory": False},
  {"doc": "doc.certificate_of_origin", "when": "Preferential (FTA) or non-preferential", "mandatory": False},
  {"doc": "doc.letter_of_credit", "when": "LC-backed trades", "mandatory": False},
  {"doc": "doc.insurance_policy", "when": "CIF/CIP or importer's marine policy", "mandatory": False},
  {"doc": "doc.ebrc", "when": "After export realisation (DGFT eBRC)", "mandatory": False},
  {"doc": "doc.e_way_bill", "when": "Movement to port/ICD/LCS; imports from port to premises", "mandatory": True},
  {"doc": "doc.lorry_receipt", "when": "Road leg factory–port/ICD/LCS", "mandatory": False},
  {"doc": "doc.sez_invoice", "when": "Supplies to SEZ unit/developer", "mandatory": False},
  {"doc": "doc.tax_invoice", "when": "Deemed export / 0.1% merchant supply / domestic resale of imports", "mandatory": False},
  {"doc": "doc.test_certificate", "when": "Inspection, phyto, EIC health certificates", "mandatory": False},
  {"doc": "doc.debit_note", "when": "Price revision upward on export/import", "mandatory": False},
  {"doc": "doc.credit_note", "when": "Export claims/discount after shipment", "mandatory": False}
 ],
 "document_flows": [
  {"name": "Export of goods by sea (LUT)", "flow": ["doc.proforma_invoice", "doc.export_invoice", "doc.packing_list", "doc.e_way_bill", "doc.shipping_bill", "doc.bill_of_lading_master", "doc.certificate_of_origin", "doc.ebrc"], "notes": "LEO → EGM → drawback/RoDTEP credit; realisation → eBRC"},
  {"name": "Import by sea (home consumption)", "flow": ["doc.purchase_order", "doc.commercial_invoice", "doc.packing_list", "doc.bill_of_lading_master", "doc.bill_of_entry", "doc.delivery_order", "doc.e_way_bill"], "notes": "IGM → BE (advance) → duty payment → out of charge → DO → CFS gate-out"},
  {"name": "Merchant export with 0.1% purchase", "flow": ["doc.purchase_order", "doc.tax_invoice", "doc.e_way_bill", "doc.export_invoice", "doc.shipping_bill", "doc.ebrc"]},
  {"name": "High-seas sale", "flow": ["doc.commercial_invoice", "doc.bill_of_lading_master", "doc.bill_of_entry"], "notes": "HSS agreement + endorsed BL; BE filed by buyer"}
 ],
 "taxes": [
  {"tax": "tax.gst.igst", "when": "Exports on payment of IGST, SEZ supplies (with payment), import of services (RCM)", "notes": "Always IGST for zero-rated supplies"},
  {"tax": "tax.customs.bcd", "when": "Imports", "notes": ""}, {"tax": "tax.customs.sws", "when": "Imports", "notes": "10% of BCD"},
  {"tax": "tax.customs.aidc", "when": "Notified imports", "notes": ""}, {"tax": "tax.customs.igst_import", "when": "Imports of goods", "notes": "Creditable"},
  {"tax": "tax.customs.anti_dumping", "when": "Notified origin/exporters", "notes": ""}, {"tax": "tax.customs.safeguard", "when": "Notified goods", "notes": ""},
  {"tax": "tax.customs.cvd", "when": "Anti-subsidy duty (or legacy additional duty on old BEs)", "notes": ""},
  {"tax": "tax.customs.export_duty", "when": "Notified exports", "notes": ""},
  {"tax": "tax.gst.compensation_cess", "when": "Legacy only – abolished for all goods from 1 Feb 2026", "notes": ""},
  {"tax": "tax.gst.rcm", "when": "Import of services; GTA leg to port", "notes": ""},
  {"tax": "tax.it.tds", "when": "Payments to non-residents for services (195 → 2025 Act s.393 – verify); resident CHA/forwarder 194C/194J", "notes": ""},
  {"tax": "tax.foreign.vat", "when": "DDP destination VAT borne by Indian exporter", "notes": "Outside Indian tax"}
 ],
 "compliance": v.comps,
 "scale_variations": {
  "scale.nano": "Home-based seller exporting handicrafts/jewellery via courier CSB-V or India Post DNK, marketplace payouts as realisation; single-page export invoice in USD with LUT legend made in a free invoicing app; border traders at Raxaul/Jaigaon export to Nepal/Bhutan with INR invoices and a CHA at the LCS.",
  "scale.micro": "Merchant exporter or small importer relying fully on CHA/forwarder: Tally export invoice, CHA files SB/BE, LUT filed annually, IGST-route refunds, drawback AIR; landed cost worked in Excel from CHA debit note (duty + CFS + DO + agency).",
  "scale.small": "Manufacturer-exporter with EPC membership, AA licences, RoDTEP e-scrips sold to importers at discount; forex in packing-credit loans; GST refund reconciliations (SB vs GSTR-1).",
  "scale.medium": "ERP-driven exports/imports to multiple ports, LC/DA terms, forward-contract hedging; e-Sanchit uploads; IDPMS/EDPMS reconciliation; AEO-T1 for faster clearance; landed-cost accounting with customs rate.",
  "scale.large": "EOU/SEZ units, multiple GSTINs, AEO-T2/T3, direct port delivery, self-filed SB/BE via ICEGATE APIs; transfer pricing on related-party imports (SVB); centralised refund cell.",
  "scale.enterprise_listed": "Global trade management (SAP GTS-type), FTA utilisation & CAROTAR files, SVB valuation, hedge accounting under Ind AS 109, export incentive accrual policies, segment disclosure of export revenue; group merchanting via IFSC (GIFT City) entities."
 },
 "role_variations": {
  "role.exporter": "Issues export invoice (LUT or IGST), files SB via CHA, claims incentives, realises proceeds, obtains eBRC.",
  "role.merchant_exporter": "Buys at 0.1% within 90-day export window; must ship directly from supplier to port/ICD/registered warehouse.",
  "role.importer": "Files BE, pays duty, takes IGST credit; resells with domestic GST; may sell on high seas before BE.",
  "role.manufacturer": "Supplies as deemed export to AA/EPCG/EOU or to merchant exporters at 0.1%; claims ITC refund if inverted.",
  "role.customs_broker": "Licensed under CBLR 2018; bills agency fee 18% + pure-agent reimbursements; files SB/BE.",
  "role.freight_forwarder": "Arranges main carriage; issues HBL/HAWB; bills freight and local charges.",
  "role.commission_agent": "Indian indenting agent of foreign supplier: commission taxable at 18% as intermediary (POS = agent's location).",
  "role.trader_stockist": "High-seas seller or merchanting trader – outside GST.",
  "role.service_provider": "Service exporter under LUT; FIRC/FIRA evidence.",
  "role.ecommerce_seller": "Courier/postal exports with marketplace settlement."
 },
 "state_variations": [
  sv("state.MH", "JNPT/Nhava Sheva (INNSA1), Mumbai port, Mumbai air cargo (INBOM4), SEEPZ SEZ; largest container gateway; Bhiwandi bonded/FTWZ.", ["INNSA1", "INBOM4"]),
  sv("state.GJ", "Mundra (INMUN1), Kandla/Deendayal (INIXY1), Pipavav, Hazira; GIFT City IFSC for merchanting/aircraft leasing; Rajkot/Morbi ceramics & engineering exports.", ["INMUN1", "GIFT IFSC"]),
  sv("state.TN", "Chennai (INMAA1), Kattupalli, Tuticorin/VOC; Tiruppur knitwear (RoSCTL), Karur made-ups, Ambur leather.", ["INMAA1", "INTUT1"]),
  sv("state.KL", "Cochin/Vallarpadam ICTT; spices, seafood (EIC health certificates), coir exports.", ["INCOK1"]),
  sv("state.KA", "Bengaluru air cargo (BLR), New Mangalore port, ICD Whitefield; IT services exporters (LUT, FIRA).", ["INBLR4", "INNML1"]),
  sv("state.DL", "ICD Tughlakabad (INTKD6), Patparganj; IGI air cargo (INDEL4).", ["INTKD6", "INDEL4"]),
  sv("state.HR", "ICD Garhi Harsaru, Panipat home-textile exports, Gurugram service exporters.", []),
  sv("state.UP", "ICD Dadri, Moradabad brassware, Bhadohi-Mirzapur carpets, Agra leather/footwear, Kanpur leather; Sonauli LCS (Nepal).", ["Sonauli LCS"]),
  sv("state.PB", "ICD Ludhiana (hosiery, bicycle parts, hand tools – Jalandhar sports goods); Attari ICP (Pakistan trade suspended; Afghan transit – verify).", ["Attari ICP"], "verify"),
  sv("state.RJ", "Jaipur gems & jewellery (SEZ Sitapura), ICD Kanakpura; Jodhpur handicrafts/furniture exports.", []),
  sv("state.WB", "Kolkata/Haldia ports, Petrapole ICP (Bangladesh), Jaigaon/Hasimara (Bhutan); tea exports.", ["Petrapole", "Jaigaon"]),
  sv("state.BR", "Raxaul (Birgunj) and Jogbani LCS – Nepal exports in INR; ICP Raxaul.", ["Raxaul", "Birgunj"]),
  sv("state.AS", "Sutarkandi and Karimganj LCS (Bangladesh); tea exports via Kolkata.", []),
  sv("state.ML", "Dawki LCS (Bangladesh) – coal/limestone/stone trade.", ["Dawki"]),
  sv("state.TR", "Akhaura ICP (Bangladesh).", ["Akhaura ICP"]),
  sv("state.MZ", "Zokhawthar LCS (Myanmar) – border trade.", []),
  sv("state.MN", "Moreh ICP (Myanmar) – border trade (subject to security restrictions – verify).", [], "verify"),
  sv("state.SK", "Nathu La border trade with Tibet (seasonal; suspended periods – verify).", [], "verify"),
  sv("state.AR", "No operational trade route for goods (verify).", [], "verify"),
  sv("state.JK", "Cross-LoC trade suspended since 2019 (verify); exports via Delhi/Mundra.", [], "verify"),
  sv("state.AP", "Visakhapatnam, Krishnapatnam, Gangavaram ports; aqua/shrimp exports.", ["INVTZ1"]),
  sv("state.TS", "Hyderabad air cargo – pharma exports (cold chain); IT services exports.", ["INHYD4"]),
  sv("state.OD", "Paradip port – iron ore/aluminium; export duty on some ores (verify).", [], "verify"),
  sv("state.GA", "Mormugao port – iron ore exports (export duty depends on Fe grade – verify).", [], "verify"),
  sv("state.CG", "Iron ore/steel exports via Vizag; ICD Raipur.", []),
  sv("state.JH", "Mica/ore; ICD exports via Kolkata.", []),
  sv("state.MP", "ICD Pithampur/Indore (pharma, soya meal exports).", []),
  sv("state.UK", "Exports via ICD Dadri/Moradabad from SIDCUL units.", []),
  sv("state.HP", "Baddi pharma exports via Delhi air/ICD.", []),
  sv("state.CH", "Exports via Ludhiana/Delhi ICD.", []),
  sv("state.AN", "Port Blair – limited direct trade.", []),
  sv("state.LD", "Minimal – fish/coconut via Kochi.", []),
  sv("state.PY", "Exports via Chennai; Karaikal port.", []),
  sv("state.DH", "Silvassa/Daman units export via JNPT.", []),
  sv("state.LA", "No international trade route.", []),
  sv("state.FX", "Foreign party state code 96 for place of supply outside India on GST returns.", ["96"], "statutory"),
  sv("state.OT", "Other Territory (code 97): offshore installations / continental shelf – supplies treated per IGST rules.", ["97"], "verify")
 ],
 "regional_terms": [
  rt("nirat / niryat", "hi_latn", "vert.import_export_trade", "export"), rt("aayat", "hi_latn", "vert.import_export_trade", "import"),
  rt("C&F / CNF", "en", f("incoterm"), "= CFR"), rt("FOB", "en", c("fob_value")), rt("CIF", "en", c("assessable_value")),
  rt("SB", "en", "doc.shipping_bill"), rt("BE / B/E", "en", "doc.bill_of_entry"), rt("BRC", "en", "doc.ebrc"),
  rt("DBK", "en", c("duty_drawback")), rt("scrip", "en", c("rodtep_credit")), rt("high sea sale / HSS", "en", c("high_seas_sale_margin")),
  rt("seema shulk", "hi_latn", c("bcd"), "customs duty"), rt("kastam duty", "hi_latn", c("bcd")), rt("CHA kharcha", "hi_latn", c("cha_agency_import"))
 ],
 "detection_signals": {
  "strong": ["supply meant for export", "under LUT", "LUT ARN", "shipping bill no", "LEO date", "bill of entry", "IEC", "FOB value", "port of loading", "incoterm", "RoDTEP", "drawback", "BCD", "SWS", "assessable value", "high seas sale", "SEZ authorised operations"],
  "medium": ["USD", "EUR", "exchange rate", "country of origin", "notify party", "HS code", "AD code", "eBRC", "FIRC", "packing list", "LC No"],
  "weak": ["export", "import", "overseas", "container"],
  "hsn_prefixes": ["996712", "996713", "996521", "996531"],
  "units": ["unit.kilogram", "unit.piece", "unit.metric_ton", "unit.container_20", "unit.container_40"],
  "regex": {
   "incoterm": "\\b(EXW|FCA|FAS|FOB|CFR|CNF|C&F|CIF|CPT|CIP|DAP|DPU|DDP|DAT)\\b",
   "shipping_bill": "(?i)(?:S\\.?/?B\\.?|shipping\\s*bill)\\s*(?:no\\.?)?\\s*[:\\-]?\\s*(\\d{7})",
   "bill_of_entry": "(?i)(?:B\\.?/?E\\.?|bill\\s*of\\s*entry)\\s*(?:no\\.?)?\\s*[:\\-]?\\s*(\\d{7})",
   "iec": "(?i)I\\.?E\\.?C\\.?\\s*(?:code|no\\.?)?\\s*[:\\-]?\\s*([A-Z0-9]{10})",
   "port_code": "\\bIN[A-Z]{3}[1-6]\\b",
   "lut_arn": "\\bAD\\d{2}\\d{4}\\d{6,7}[0-9A-Z]\\b",
   "currency_amount": "\\b(USD|EUR|GBP|AED|JPY|CNY|SGD)\\s?[\\d,]+(?:\\.\\d{2})?",
   "itc_hs8": "\\b\\d{8}\\b"
  },
  "negative": ["intra-state", "local sale", "CGST", "SGST"]
 },
 "validation_rules": v.rules,
 "example_invoices": [
  {"title": "Tiruppur knitwear export under LUT, FOB Tuticorin, with drawback & RoSCTL", "scale": "scale.small", "state": "state.TN",
   "header": {"invoice_category": "export_goods_lut", "invoice_no": "EXP/26-27/118", "lut_arn": "AD3303260001234", "incoterm": "FOB Tuticorin", "currency": "USD", "customs_export_rate": 87.50, "port_code": "INTUT1", "shipping_bill_no": "4512378", "legend": "SUPPLY MEANT FOR EXPORT UNDER LETTER OF UNDERTAKING WITHOUT PAYMENT OF INTEGRATED TAX"},
   "lines": [{"desc": "Men's cotton knitted T-shirts (6109 10 00)", "qty": 10000, "unit_price_usd": 2.50, "amount_usd": 25000}],
   "totals": {"fob_usd": 25000, "fob_inr": 2187500, "igst": 0, "drawback_illustrative_2pct": 43750, "rosctl_illustrative_5pct": 109375, "booked_inr_at_customs_rate": 2187500, "realised_usd_after_foreign_bank_charges": 24960, "bank_rate": 88.10, "inr_realised": 2198976, "forex_gain": 15000, "foreign_bank_charges_inr": 3524},
   "notes": "Drawback and RoSCTL rates are illustrative – take actual schedule rates/caps. Booked ₹21,87,500 (USD 25,000 × 87.50); forex gain = 25,000 × (88.10 − 87.50) = ₹15,000; foreign bank charges USD 40 × 88.10 = ₹3,524; credited 21,87,500 + 15,000 − 3,524 = ₹21,98,976. eBRC shows USD 24,960 realised."},
  {"title": "Rajkot engineering export CIF Rotterdam on payment of IGST (refund route)", "scale": "scale.medium", "state": "state.GJ",
   "header": {"invoice_category": "export_goods_igst_paid", "incoterm": "CIF Rotterdam", "currency": "EUR", "customs_export_rate": 102.00, "port_code": "INMUN1", "legend": "SUPPLY MEANT FOR EXPORT ON PAYMENT OF INTEGRATED TAX"},
   "lines": [{"desc": "Brass fittings (7412 20 19)", "amount_eur": 37600, "component": "goods (FOB)"}, {"desc": "Ocean freight", "amount_eur": 2200}, {"desc": "Marine insurance", "amount_eur": 200}],
   "totals": {"invoice_eur": 40000, "taxable_value_inr": 4080000, "igst_18pct": 734400, "invoice_total_inr": 4814400, "sb_fob_inr": 3835200, "rodtep_illustrative_1pct": 38352},
   "notes": "IGST on full transaction value (CIF) – refunded automatically after EGM if GSTR-1 table 6A matches (verify value used for refund). FOB on SB = 40,000 − 2,200 − 200 = EUR 37,600."},
  {"title": "Supply to merchant exporter at 0.1% – Pune manufacturer to Mumbai exporter", "scale": "scale.micro", "state": "state.MH",
   "header": {"invoice_category": "merchant_export_0_1pct", "supplier_gstin": "27…", "recipient_gstin": "27… (merchant exporter, EPC registered)", "export_deadline": "within 90 days of invoice"},
   "lines": [{"desc": "Auto components (8708 99 00)", "qty": 5000, "rate": 200, "amount": 1000000}],
   "totals": {"taxable_value": 1000000, "cgst_0_05": 500, "sgst_0_05": 500, "invoice_total": 1001000},
   "notes": "Goods to move directly to JNPT; merchant exporter's SB must quote supplier GSTIN + invoice. If export not within 90 days the supplier's concession is lost (pay differential with interest)."},
  {"title": "Import of machinery parts by Delhi trader – CIF, BE at ICD Tughlakabad with CHA bill", "scale": "scale.small", "state": "state.DL",
   "header": {"invoice_category": "import_purchase", "incoterm": "CIF Nhava Sheva / ICD TKD", "currency": "USD", "customs_import_rate_illustrative": 88.00, "bill_of_entry_no": "6234517", "port_code": "INTKD6"},
   "lines": [
    {"charge": c("assessable_value"), "desc": "CIF USD 20,000 × 88.00", "amount": 1760000},
    {"charge": c("bcd"), "desc": "10% of AV", "amount": 176000},
    {"charge": c("sws"), "desc": "10% of BCD", "amount": 17600},
    {"charge": c("igst_import"), "desc": "18% × (17,60,000 + 1,76,000 + 17,600 = 19,53,600)", "amount": 351648},
    {"charge": c("cha_agency_import"), "desc": "Agency fee ₹5,000 + 18% GST", "amount": 5900},
    {"charge": c("port_cfs_import_charges"), "desc": "CFS/ICD handling & DO ₹24,500 + 18% GST (invoices in importer's name)", "amount": 28910}],
   "totals": {"total_customs_duty": 545248, "non_creditable_duty": 193600, "creditable_igst_import": 351648, "creditable_gst_on_services": 5310, "landed_cost_excl_credits": 1983100},
   "notes": "Landed cost = AV 17,60,000 + BCD+SWS 1,93,600 + CHA 5,000 + CFS 24,500 = ₹19,83,100 (IGST and GST on services taken as ITC). Rates illustrative; take tariff/notification rate for the CTH."},
  {"title": "Raxaul border trader – FMCG export to Birgunj (Nepal) against INR, LUT", "scale": "scale.nano", "state": "state.BR",
   "header": {"invoice_category": "nepal_bhutan_inr_export", "currency": "INR", "lut_arn": "AD1004260004321", "port_code": "Raxaul LCS (verify code)", "transport": "truck via LCS; e-way bill from Raxaul godown to LCS"},
   "lines": [{"desc": "Biscuits (1905 31 00) 400 cartons × ₹800", "amount": 320000}],
   "totals": {"invoice_value_inr": 320000, "igst": 0, "cha_fee_at_lcs": 1500, "gst_on_cha_fee_18pct": 270},
   "notes": "Zero-rated export of goods though paid in INR through banking channel; handwritten-style invoice from a small trader is acceptable if Rule-46 particulars and LUT legend present. Incentive eligibility for INR exports – verify."},
  {"title": "High-seas sale by Mumbai importer before BE", "scale": "scale.small", "state": "state.MH",
   "header": {"invoice_category": "high_seas_sale", "currency": "USD", "bl_endorsed_to_buyer": True},
   "lines": [{"charge": c("high_seas_sale_margin"), "desc": "Steel coils, CIF cost USD 50,000 sold at USD 51,000", "amount_usd": 51000}],
   "totals": {"gst_on_hss_invoice": 0, "buyer_av_basis_usd": 51000},
   "notes": "Schedule III para 8(b) – no GST on HSS; buyer files BE, AV on HSS price (legacy 2% commission loading practice – verify), pays BCD/SWS/IGST and takes ITC."}
 ],
 "edge_cases": [
  "Export invoice in USD but GST return needs INR: goods → CBIC customs rate on time of supply (rule 34); mismatches with bank rate are forex differences, not tax differences.",
  "Exporter on IGST route who also claims drawback at higher (customs+central excise) rate may face refund blocks – check current conditions (verify).",
  "CIF export invoice: SB FOB must exclude freight/insurance; GST taxable value is the invoice (transaction) value – two different INR bases on the same shipment.",
  "Goods not exported within 3 months of LUT invoice → pay IGST with 18% interest; refund back when exported later.",
  "SEZ unit in the same state as supplier: still IGST (sec 7(5)(b)); CGST/SGST charged by mistake → re-issue.",
  "Imports on FOB terms with freight not ascertainable: 20% of FOB proxy; air freight above 20% of FOB capped (verify); 1% landing charges no longer added.",
  "Deemed exports (supplies to AA/EPCG/EOU) carry GST at normal rate – not zero-rated – with refund available; 0.1% merchant-export concession is a separate route with 90-day condition.",
  "High-seas sale and merchanting trade appear as invoices without GST – classify as outside scope, not as unregistered/composition bills.",
  "Commission paid by a foreign supplier to its Indian agent: intermediary, POS India → 18% GST, not export of service.",
  "Exports to Nepal/Bhutan billed in INR remain zero-rated for goods; services to Nepal/Bhutan for INR have special exemption treatment (verify).",
  "Compensation cess on imports: abolished for all goods from 1 Feb 2026 – any cess line on newer BEs is an error (check for other cesses such as AIDC/health cess instead).",
  "Bill of entry filed after deadline attracts late filing charges – non-GST, part of landed cost.",
  "Advance received in FC before export (P0103) – no GST on advance for goods; for export of services under LUT no tax.",
  "Short realisation (buyer discount after shipment) must be regularised in EDPMS and may affect incentive (RoDTEP/drawback recovery on non-realisation)."
 ],
 "related_verticals": ["vert.ocean_shipping_freight_forwarding", "vert.air_freight_cargo", "vert.courier_express_parcel", "vert.road_transport_gta", "vert.rail_freight_multimodal", "vert.warehousing_cold_storage_3pl", "vert.textiles_apparel", "vert.jewellery_bullion", "vert.industrial_machinery_spares", "vert.chemicals_plastics_packaging", "vert.it_software_saas", "vert.professional_services", "vert.ecommerce_marketplace_seller", "vert.steel_metals_scrap"],
 "sources_to_verify": [
  "CGST Rules rule 46 (legends), rule 34 (exchange rate), rule 89/96/96A (refunds, LUT export time limits)",
  "IGST Act sec 2(5)/2(6) (export of goods/services), sec 7(5), sec 13, sec 16 (zero-rating)",
  "Notification 40/2017-CT(R) & 41/2017-IT(R) – 0.1% merchant export supplies",
  "Notification 48/2017-CT – deemed exports",
  "CGST Act Schedule III paras 7 and 8 (merchanting, high-seas sale, warehoused goods)",
  "Customs Valuation (Determination of Value of Imported Goods) Rules 2007 rule 10 – freight/insurance proxies, air freight cap, landing charges omission",
  "CBIC fortnightly customs exchange-rate notifications",
  "Customs Tariff Act sec 3(7)/(8) (IGST base), sec 8B, 9, 9A",
  "Finance Act / Budget 2026-27 changes to BCD, AIDC, SWS exemptions",
  "Foreign Trade Policy 2023 & Handbook of Procedures – AA, EPCG, deemed exports, RoDTEP/RoSCTL validity, eBRC",
  "RBI Master Direction – Export of Goods & Services (realisation period), merchanting trade rules, INR settlement",
  "CAROTAR 2020",
  "Income-tax Act 2025 section 393 – payments to non-residents (195 equivalent)"
 ]
}
ver = write("import_export_trade", data)
print("\n".join(ver))
