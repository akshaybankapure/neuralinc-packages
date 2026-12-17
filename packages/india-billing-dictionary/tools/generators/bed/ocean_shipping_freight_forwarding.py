import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/generators/bed"))
from lib import *

v = V("ocean_shipping_freight_forwarding")
c, f = v.c, v.f
FF = ["role.freight_forwarder"]
LINE = ["role.service_provider", "role.freight_forwarder"]
CHA = ["role.customs_broker", "role.pure_agent"]
FRT_TT = ("Transport of goods by vessel (SAC 996521): 5% (ITC of input services only – verify). Export freight: exemption lapsed 30 Sep 2022 → taxable (verify); Indian supplier + Indian recipient → POS = destination outside India → IGST (sec 12(8) proviso). "
          "Import freight: RCM on CIF imports struck down (UOI v Mohit Minerals, SC May 2022) and the RCM entry later omitted (verify date ~Oct 2023); freight-collect import freight billed by an Indian NVOCC/forwarder – GST position verify.")
SUP_TT = "Supporting service in transport (SAC 9967) at 18% with ITC. POS for registered domestic recipient = recipient location (sec 12(2)); for foreign principal recipients sec 13 rules apply (verify)."
SURCH_TT = "Freight surcharge – part of ocean freight value → same 5% treatment as freight (composite with freight)."

# ---------------- header fields
v.hf("bl_no", "Bill of lading number (MBL / HBL)", "code", req=True, en=["B/L No", "BL No", "MBL", "HBL", "OBL", "MBL No", "HBL No", "BOL", "sea waybill no"], al={"hi_latn": ["bilti (jahaz)", "BL number"]},
     val="MBL usually SCAC (4 letters) + 8–12 alphanumerics (e.g. MAEU240123456, MEDUxx…, ONEY…, HLCU…); HBL forwarder-specific prefix.", ex=["MAEU245678901", "ONEYMAAE12345600", "NVO/NSA/HAM/2611/045"])
v.hf("bl_type", "BL type / release", "enum", enum=["master_bl", "house_bl", "sea_waybill", "telex_release", "express_release", "original_3_3"], en=["MBL", "HBL", "seaway bill", "telex release", "surrender", "OBL 3/3", "express BL"])
v.hf("booking_no", "Carrier booking number", "code", en=["booking no", "booking ref", "BKG", "DO booking"], ex=["NSA0123456"])
v.hf("vessel_voyage", "Vessel / voyage", "string", req=True, en=["vessel", "voyage", "VOY", "vessel/voy", "mother vessel", "feeder vessel", "rotation no"], al={"hi_latn": ["jahaz", "jahaj"]}, ex=["MSC ANNA / 2547W"])
v.hf("pol", "Port of loading", "code", req=True, en=["POL", "port of loading", "load port"], val="UN/LOCODE e.g. INNSA (Nhava Sheva), INMUN (Mundra); customs port codes INNSA1, INMUN1, INMAA1 (verify list)")
v.hf("pod", "Port of discharge", "code", req=True, en=["POD", "port of discharge", "discharge port"], ex=["DEHAM", "INNSA"])
v.hf("place_of_receipt", "Place of receipt (ICD/CFS)", "string", en=["place of receipt", "POR", "origin ICD"], ex=["ICD Ludhiana", "ICD Tughlakabad"])
v.hf("final_destination", "Place of delivery / final destination", "string", en=["place of delivery", "FPD", "final place of delivery", "FND"])
v.hf("shipment_mode", "Shipment mode", "enum", enum=["FCL", "LCL", "break_bulk", "ro_ro", "coastal_FCL", "coastal_LCL", "bulk"], req=True, en=["FCL", "LCL", "CY/CY", "CFS/CFS", "break bulk", "consol"], al={"hi_latn": ["poora container", "part container"]})
v.hf("freight_terms", "Freight terms", "enum", enum=["prepaid", "collect", "elsewhere"], req=True, en=["freight prepaid", "freight collect", "payable at", "PP", "CC"])
v.hf("incoterm", "Incoterm 2020", "enum", enum=["EXW", "FCA", "FAS", "FOB", "CFR", "CIF", "CPT", "CIP", "DAP", "DPU", "DDP"], en=["incoterms", "terms of delivery", "FOB", "CIF", "C&F", "CNF"], val="Decides who pays freight & destination charges; CIF/CFR → shipper pays ocean freight.")
v.hf("shipping_line", "Shipping line / carrier (SCAC)", "string", en=["carrier", "line", "shipping line", "liner", "SCAC"], ex=["MAEU", "MSCU", "CMDU", "HLCU", "ONEY", "COSU", "EGLV"])
v.hf("nvocc", "NVOCC / forwarder issuing HBL", "string", en=["NVOCC", "forwarder", "consolidator", "co-loader"])
v.hf("igm_egm_no", "IGM / EGM number & date, line no.", "code", en=["IGM No", "EGM No", "line no", "sub line no", "item no"], val="IGM no. + line + sub-line ties BL to bill of entry.")
v.hf("sb_be_ref", "Shipping bill / bill of entry number & date", "code", en=["SB No", "shipping bill no", "BE No", "bill of entry no", "LEO date"], val="7-digit SB/BE number + date + port code")
v.hf("roe", "Rate of exchange applied", "number", req=True, en=["ROE", "ex rate", "exchange rate", "conversion rate", "USD rate"], val="Line/forwarder ROE vs customs notified rate (goods) vs RBI/GAAP rate (services, rule 34); flag if > customs rate + 1.5%.", ex=["84.50"])
v.hf("invoice_currency", "Invoice currency", "enum", enum=["INR", "USD", "EUR", "AED", "SGD", "CNY", "GBP", "JPY"], en=["currency", "curr"])
v.hf("iec", "Importer-Exporter Code", "code", en=["IEC", "IE code"], val="10 characters (PAN-based)")
v.hf("etd_eta", "ETD / ETA / sailing date", "date", en=["ETD", "ETA", "sailed on", "on board date", "SOB"])
v.hf("free_days", "Free days (detention / demurrage)", "number", unit="unit.day", en=["free days", "free time", "DND free days", "combined free days"], val="Separate counts for line detention and port/CFS storage; some lines offer combined D&D.")
v.hf("cfs_name", "CFS / terminal / ICD", "string", en=["CFS", "terminal", "ICD", "DPD", "nominated CFS"], ex=["CFS at JNPT", "ICD TKD"])
v.hf("cha_licence", "Customs broker licence no. / CHA code", "code", en=["CB licence", "CHA no", "CHA code", "customs broker"])
v.hf("shipper_consignee", "Shipper / consignee / notify party", "string", req=True, en=["shipper", "consignee", "notify party", "exporter", "importer"])
v.hf("supplier_gstin_pos", "Supplier GSTIN and place of supply", "code", en=["GSTIN", "place of supply", "POS"], val="POS: registered recipient location; transport of goods to outside India = destination (IGST).")

# ---------------- line item fields
v.lf("container_no", "Container number (ISO 6346)", "code", en=["container no", "cntr no", "CTN no", "equipment no"], al={"hi_latn": ["dabba no", "container number"]},
     val="4 letters (3 owner code + U/J/Z category) + 6 digits + check digit; check = (Σ val(ch_i)·2^i for i=0..9) mod 11 mod 10, letters A=10,B=12…Z=38 skipping 11,22,33", ex=["MSKU1234565", "TGHU8765436"])
v.lf("container_type", "Container size/type (ISO)", "enum", enum=["20GP", "40GP", "40HC", "45HC", "20RF", "40RH", "20FR", "40FR", "20OT", "40OT", "20TK", "20PL"], req=True,
     en=["20'", "40'", "40HC", "HQ", "22G1", "42G1", "45G1", "45R1", "reefer", "flat rack", "open top", "ISO tank", "dry van"])
v.lf("teu", "TEU count", "quantity", unit="unit.teu", en=["TEU", "FEU"], val="20' = 1 TEU, 40'/45' = 2 TEU")
v.lf("seal_no", "Seal number (line / customs e-seal)", "code", en=["seal no", "line seal", "customs seal", "RFID e-seal"])
v.lf("packages", "Packages", "quantity", en=["pkgs", "packages", "cartons", "pallets"])
v.lf("commodity", "Commodity description / HS code", "string", en=["commodity", "description of goods", "HS code", "said to contain"])
v.lf("gross_weight", "Gross weight / VGM", "quantity", unit="unit.kilogram", en=["G.W.", "gross wt", "VGM", "cargo weight"], val="VGM = cargo + packing + tare; must not exceed container max gross")
v.lf("cbm", "Volume (CBM)", "quantity", unit="unit.cubic_metre", en=["CBM", "cu m", "m3", "measurement"])
v.lf("wm", "Revenue ton / W/M", "quantity", en=["W/M", "RT", "revenue ton", "freight ton", "FRT"], val="LCL: max(CBM, gross_kg/1000), min 1 W/M")
v.lf("charge_code", "Charge code", "code", en=["charge code", "code", "chg code"], ex=["OFR", "BAF", "THC", "DOC", "SEAL", "DO", "DET"])
v.lf("charge_desc", "Charge description", "string", req=True, en=["description", "particulars", "charge"])
v.lf("basis", "Charge basis", "enum", enum=["per_container", "per_teu", "per_bl", "per_wm", "per_cbm", "per_ton", "per_day", "per_shipment", "lump_sum", "at_actuals"], en=["per cntr", "per BL", "per W/M", "per day", "lumpsum", "at actuals"])
v.lf("qty", "Quantity", "quantity", en=["qty", "units", "no of cntrs"])
v.lf("rate_fc", "Rate in foreign currency", "money", en=["rate", "USD rate", "rate (USD)"])
v.lf("currency", "Line currency", "enum", enum=["INR", "USD", "EUR", "AED", "SGD", "CNY"], en=["curr", "currency"])
v.lf("amount_fc", "Amount in foreign currency", "money", en=["amount USD", "FC amount"])
v.lf("exchange_rate", "Exchange rate (line)", "number", en=["ROE", "ex rate"])
v.lf("amount_inr", "Amount in INR", "money", req=True, en=["amount INR", "INR", "taxable value"])
v.lf("sac", "SAC", "code", en=["SAC", "HSN/SAC"], ex=["996521", "996719", "996712"])
v.lf("gst_rate", "GST rate", "percent", en=["GST %", "IGST %", "rate of tax"], enum=None, val="5 for freight & freight surcharges; 18 for supporting services; 0 for pure-agent reimbursements (outside value)")
v.lf("taxable_flag", "Taxable / reimbursement flag", "enum", enum=["taxable", "pure_agent_reimbursement", "exempt", "non_gst", "outside_scope"], en=["taxable", "reimbursement", "at actuals", "non-taxable"])
v.lf("days_used", "Days used / chargeable days", "quantity", unit="unit.day", en=["days", "chargeable days", "detention days", "storage days"])
v.lf("slab", "Tariff slab", "string", en=["slab", "day slab", "1st slab", "2nd slab"], ex=["days 15-21", "22+"])
v.lf("ref_doc", "Supporting document (third-party invoice) ref", "string", en=["vendor invoice", "receipt no", "CFS invoice no"], val="Required for pure-agent reimbursement lines (rule 33)")

# ---------------- charges
v.ch("ocean_freight_fcl", "Ocean freight – FCL per container", "base_value", "Base sea freight for a full container from POL to POD (or through-rate from ICD).",
     ["ocean freight", "sea freight", "OFR", "O/F", "basic ocean freight", "BOF", "all-in rate", "freight"], ["ocean freight", "sea freight", "OFR", "O/F", "BOF"],
     ["calc.per_container", "calc.flat"], "containers × rate_per_container (USD) × ROE", al={"hi": ["समुद्री भाड़ा"], "hi_latn": ["samudri bhada", "jahaz bhada", "sea bhada"], "ta_latn": ["kappal kattanam"], "bn_latn": ["jahaj bhara"]},
     rx=["(?i)\\b(o\\.?f\\.?r|b\\.?o\\.?f|o/f)\\b", "(?i)(ocean|sea)\\s*freight"], co=[f("container_no"), f("bl_no")], neg=["air freight", "lorry freight"], basis=f("container_type"),
     rng={"USD_per_40HC_INNSA_to_NEurope": [800, 4500], "USD_per_20GP_INNSA_to_Jebel_Ali": [250, 1200]}, gst="own_rate", rate=5, sac="996521", itc="input_services_only", tnotes=FRT_TT, conf="verify",
     roles=LINE, ledger="Freight Income (forwarder) / Freight Outward (exporter)", side="cr", printed=["Ocean Freight", "O/F", "OFR"],
     edges=["All-in rates bundle BAF/CAF/THC – split for GST because THC is 18% and freight 5%.", "Freight shown in USD; INR value uses supplier's ROE – check against rule 34."])
v.ch("ocean_freight_lcl", "Ocean freight – LCL per W/M", "base_value", "Consolidated cargo charged per revenue ton = max(CBM, metric tonnes) with minimum 1 W/M.",
     ["LCL freight", "W/M freight", "per CBM", "consol freight", "co-load freight"], ["W/M", "per CBM", "LCL", "revenue ton", "RT"], ["calc.per_volume", "calc.chargeable_weight", "calc.minimum_charge"],
     "max(1, max(cbm, kg/1000)) × rate_per_wm × ROE", al={"hi_latn": ["part container bhada", "CBM bhada"]}, rx=["(?i)\\bw\\s*/\\s*m\\b", "(?i)per\\s*cbm"], co=[f("cbm"), f("wm")], basis=f("wm"),
     rng={"USD_per_WM": [0, 80]}, gst="own_rate", rate=5, sac="996521", tnotes=FRT_TT + " Many LCL export rates are zero or negative ('rebate') to the forwarder; revenue is in origin charges.", conf="verify", roles=FF)
v.ch("coastal_freight", "Coastal shipping freight (India–India)", "base_value", "Domestic container/bulk freight between Indian ports (e.g. Mundra–Tuticorin, Kolkata–Port Blair).",
     ["coastal freight", "domestic sea freight", "coastal container freight"], ["coastal", "domestic container", "Port Blair"], ["calc.per_container", "calc.per_weight"], "containers × rate (INR)",
     gst="own_rate", rate=5, sac="996521", tnotes="5% (ITC of input services) – verify; certain goods by vessel within India exempt (agri produce, food grains, milk, salt, relief material, defence, newspapers, organic manure – verify list).", conf="verify", roles=LINE)
v.ch("baf", "Bunker adjustment factor (BAF / BSC / FAF)", "charge", "Fuel surcharge on ocean freight, revised monthly/quarterly per bunker index.",
     ["BAF", "bunker surcharge", "BSC", "FAF", "fuel adjustment factor", "bunker adjustment factor", "marine fuel recovery", "MFR"], ["BAF", "bunker", "BSC", "FAF", "MFR"],
     ["calc.per_container", "calc.per_volume"], "containers × baf_per_container (USD) × ROE", rx=["(?i)\\b(b\\.?a\\.?f|b\\.?s\\.?c|f\\.?a\\.?f|m\\.?f\\.?r)\\b"], rng={"USD_per_TEU": [50, 900]}, gst="own_rate", rate=5, sac="996521", tnotes=SURCH_TT, conf="common_practice", roles=LINE)
v.ch("ebs", "Emergency bunker surcharge (EBS)", "charge", "Ad-hoc bunker surcharge added when fuel spikes between BAF reviews.", ["EBS", "emergency bunker surcharge", "emergency fuel surcharge"], ["EBS", "emergency bunker"],
     ["calc.per_container"], "containers × ebs_rate × ROE", rx=["(?i)\\be\\.?b\\.?s\\b"], rng={"USD_per_TEU": [25, 300]}, gst="own_rate", rate=5, sac="996521", tnotes=SURCH_TT, roles=LINE)
v.ch("lss", "Low sulphur surcharge (LSS / IMO 2020)", "charge", "Recovery of very-low-sulphur fuel cost after IMO 2020 0.5% sulphur cap.", ["LSS", "low sulphur surcharge", "IMO 2020 surcharge", "LSF", "ECA surcharge"], ["LSS", "low sulphur", "IMO2020", "ECA"],
     ["calc.per_container"], "containers × lss_rate × ROE", rx=["(?i)\\bl\\.?s\\.?s\\b", "(?i)low\\s*sulph?ur"], rng={"USD_per_TEU": [20, 250]}, gst="own_rate", rate=5, sac="996521", tnotes=SURCH_TT, roles=LINE)
v.ch("ets_surcharge", "EU ETS / emissions surcharge", "charge", "Surcharge recovering EU Emissions Trading System costs on voyages to/from EU ports (phased from 2024; FuelEU from 2025).",
     ["ETS surcharge", "EU ETS", "emission surcharge", "ECS", "green surcharge", "FuelEU surcharge"], ["ETS", "emission", "FuelEU", "green surcharge"], ["calc.per_container"], "containers × ets_rate × ROE",
     rx=["(?i)\\b(eu\\s*)?ets\\b", "(?i)fuel\\s*eu"], rng={"USD_per_TEU": [5, 120]}, gst="own_rate", rate=5, sac="996521", tnotes=SURCH_TT, conf="verify", roles=LINE)
v.ch("caf", "Currency adjustment factor (CAF)", "charge", "% of freight to offset currency movements.", ["CAF", "currency adjustment factor", "currency surcharge", "YAS"], ["CAF", "currency adjustment"],
     ["calc.percent_of_freight"], "ocean_freight × caf_pct/100", rx=["(?i)\\bc\\.?a\\.?f\\b"], rng={"pct_of_freight": [2, 15]}, gst="own_rate", rate=5, sac="996521", tnotes=SURCH_TT, roles=LINE)
v.ch("pss", "Peak season surcharge (PSS)", "charge", "Seasonal surcharge during peak demand.", ["PSS", "peak season surcharge", "peak surcharge"], ["PSS", "peak season"], ["calc.per_container"], "containers × pss_rate × ROE",
     rx=["(?i)\\bp\\.?s\\.?s\\b"], rng={"USD_per_TEU": [100, 1500]}, gst="own_rate", rate=5, sac="996521", tnotes=SURCH_TT, roles=LINE)
v.ch("gri", "General rate increase (GRI)", "charge", "Announced across-the-board freight increase added on top of contracted base.", ["GRI", "general rate increase", "rate restoration", "FAK increase"], ["GRI", "rate increase"],
     ["calc.per_container"], "containers × gri × ROE", rx=["(?i)\\bg\\.?r\\.?i\\b"], gst="own_rate", rate=5, sac="996521", tnotes=SURCH_TT, roles=LINE)
v.ch("war_risk_surcharge", "War risk / security / Red Sea surcharge", "charge", "Additional premium for routings through high-risk areas (Red Sea, Gulf of Aden).", ["war risk surcharge", "WRS", "contingency surcharge", "Red Sea surcharge", "transit disruption surcharge"],
     ["war risk", "WRS", "contingency", "Red Sea"], ["calc.per_container"], "containers × rate × ROE", rx=["(?i)\\bw\\.?r\\.?s\\b", "(?i)war\\s*risk"], gst="own_rate", rate=5, sac="996521", tnotes=SURCH_TT, roles=LINE)
v.ch("congestion_surcharge", "Port congestion surcharge", "charge", "Surcharge for congested discharge/load ports.", ["PCS", "port congestion surcharge", "congestion surcharge"], ["congestion", "PCS"], ["calc.per_container"],
     "containers × rate × ROE", rx=["(?i)congestion"], gst="own_rate", rate=5, sac="996521", tnotes=SURCH_TT, roles=LINE)
v.ch("canal_surcharge", "Suez / Panama canal transit surcharge", "charge", "Recovery of canal dues increases.", ["Suez canal surcharge", "SCS", "Panama canal surcharge", "canal transit fee"], ["Suez", "Panama", "canal"],
     ["calc.per_container"], "containers × rate × ROE", gst="own_rate", rate=5, sac="996521", tnotes=SURCH_TT, roles=LINE)
v.ch("equipment_imbalance", "Container imbalance / equipment surcharge (CIC / EIS)", "charge", "Recovery of empty repositioning cost to deficit locations (common on Indian inland ICDs).",
     ["CIC", "container imbalance charge", "EIS", "equipment imbalance surcharge", "equipment management fee", "EMF"], ["CIC", "imbalance", "EMF", "EIS"], ["calc.per_container"], "containers × rate",
     rx=["(?i)\\bc\\.?i\\.?c\\b", "(?i)imbalance"], rng={"USD_per_TEU": [25, 300]}, gst="own_rate", rate=5, sac="996521", tnotes=SURCH_TT + " Some lines bill CIC in INR at 18% as equipment charge – verify per line.", conf="verify", roles=LINE)
v.ch("thc_origin", "Terminal handling charges – origin (export THC)", "charge", "Line's charge for handling the box at the load terminal, billed in INR to the shipper.",
     ["THC", "terminal handling", "OTHC", "origin THC", "export THC", "CHC"], ["THC", "OTHC", "terminal handling"], ["calc.per_container", "calc.per_volume"], "containers × thc_rate_inr (by size/type); LCL: W/M × rate",
     al={"hi_latn": ["terminal kharcha", "THC"]}, rx=["(?i)\\b(o|d)?\\.?t\\.?h\\.?c\\b", "(?i)terminal\\s*handling"], rng={"INR_per_20GP_INNSA": [6000, 12000], "INR_per_40HC_INNSA": [9000, 18000]},
     gst="own_rate", rate=18, sac="996719", tnotes=SUP_TT + " Lines bill THC at 18%; contention that it is part of 5% ocean freight not generally accepted – verify per case.", conf="common_practice", roles=LINE)
v.ch("thc_destination", "Terminal handling charges – destination (import THC)", "charge", "Import THC billed by the line/agent to the consignee before DO release.", ["DTHC", "destination THC", "import THC", "THD"], ["DTHC", "THD", "import THC"],
     ["calc.per_container", "calc.per_volume"], "containers × rate | W/M × rate (LCL)", rx=["(?i)\\bd\\.?t\\.?h\\.?c\\b", "(?i)\\bthd\\b"], gst="own_rate", rate=18, sac="996719", tnotes=SUP_TT, roles=LINE)
v.ch("bl_fee", "Documentation / BL fee", "charge", "Per-BL issuance fee (export) or import documentation fee.", ["BL fee", "B/L charges", "documentation fee", "DOC fee", "BL issuance", "import documentation"], ["BL fee", "documentation", "DOC fee", "B/L charge"],
     ["calc.flat"], "per BL", al={"hi_latn": ["BL kharcha", "documentation kharcha"]}, rx=["(?i)\\b(b/?l|doc(umentation)?)\\s*(fee|chg|charges?)"], rng={"INR_per_BL": [2500, 6500]}, gst="own_rate", rate=18, sac="996719", tnotes=SUP_TT, roles=LINE)
v.ch("seal_fee", "Seal fee (line seal / e-seal)", "charge", "Charge for bolt seal; RFID e-seal for self-sealed export containers.", ["seal charges", "seal fee", "e-seal", "RFID seal", "bolt seal"], ["seal"],
     ["calc.per_container"], "containers × seal_rate", rx=["(?i)(e-?|rfid\\s*)?seal\\s*(fee|chg|charges?)"], rng={"INR_per_container": [300, 1000]}, gst="own_rate", rate=18, sac="996719", tnotes=SUP_TT, roles=LINE)
v.ch("isps", "ISPS / port security charge", "charge", "Port facility security (ISPS Code) recovery per container.", ["ISPS", "port security", "security surcharge", "ISPS charges"], ["ISPS", "port security"], ["calc.per_container"],
     "containers × isps_rate", rx=["(?i)\\bi\\.?s\\.?p\\.?s\\b"], rng={"USD_or_INR_per_container": [5, 1200]}, gst="own_rate", rate=18, sac="996751", tnotes=SUP_TT, roles=LINE)
v.ch("ihc", "Inland haulage – carrier haulage ICD↔port (IHC)", "charge", "Rail/road haulage arranged by the line between ICD and gateway port under a through BL.",
     ["IHC", "inland haulage", "carrier haulage", "ICD haulage", "rail haulage", "inland freight"], ["IHC", "inland haulage", "carrier haulage"], ["calc.per_container"], "containers × ihc_rate (by size & weight slab)",
     rx=["(?i)\\bi\\.?h\\.?c\\b", "(?i)inland\\s*haulage"], rng={"INR_per_40_ICD_Ludhiana_to_INNSA": [55000, 90000]}, gst="own_rate", rate=5, sac="996521",
     tnotes="Treatment varies: part of through-BL ocean transport (5%) or separate rail/multimodal transport (verify rate after GST 2.0). Merchant haulage instead is billed by CTO/GTA directly.", conf="verify", roles=LINE)
v.ch("cfs_handling", "CFS handling / stuffing / destuffing", "charge", "Container freight station charges for receiving, stuffing, destuffing, lift on/off.", ["CFS charges", "CFS handling", "stuffing charges", "destuffing", "de-stuffing", "LOLO", "lift on lift off"],
     ["CFS", "stuffing", "destuffing", "LOLO", "handling"], ["calc.per_container", "calc.per_volume", "calc.per_weight"], "containers × rate | W/M × rate (LCL)", al={"hi_latn": ["CFS kharcha", "stuffing kharcha"]},
     rx=["(?i)c\\.?f\\.?s\\s*(charges?|handling)", "(?i)de-?stuffing", "(?i)\\blolo\\b"], rng={"INR_per_20_import_handling": [8000, 18000]}, gst="own_rate", rate=18, sac="996711", tnotes=SUP_TT, roles=["role.service_provider"])
v.ch("cfs_ground_rent", "CFS / ICD ground rent (storage)", "charge", "Storage beyond free days at CFS/ICD, per container or per W/M per day in slabs.", ["ground rent", "storage", "CFS storage", "warehousing", "GR"],
     ["ground rent", "storage", "warehousing"], ["calc.per_time", "calc.tiered"], "Σ slabs: days_in_slab × rate_slab × containers", al={"hi_latn": ["ground rent", "godown kiraya"]}, rx=["(?i)ground\\s*rent"], rng={"INR_per_TEU_per_day": [100, 1500]},
     gst="own_rate", rate=18, sac="996729", tnotes=SUP_TT, roles=["role.service_provider"])
v.ch("cfs_examination", "Customs examination / grounding / seal cutting", "charge", "CFS charges when customs orders examination (grounding, opening, re-stuffing, seal cutting).",
     ["examination charges", "grounding", "customs exam", "seal cutting", "100% examination", "re-stuffing"], ["examination", "grounding", "seal cutting"], ["calc.per_container", "calc.flat"], "per container per exam",
     rx=["(?i)(examination|grounding)\\s*(chg|charges?)?"], rng={"INR_per_container": [2000, 8000]}, gst="own_rate", rate=18, sac="996711", tnotes=SUP_TT, roles=["role.service_provider"])
v.ch("scanning_charge", "Container scanning charge", "charge", "Container scanner (customs non-intrusive inspection) movement and scanning fees.", ["scanning", "scanning charges", "X-ray scanning", "scanner movement"], ["scanning", "scanner"],
     ["calc.per_container"], "containers × rate", rx=["(?i)scann?(ing|er)"], gst="own_rate", rate=18, sac="996711", tnotes=SUP_TT, roles=["role.service_provider"])
v.ch("port_charges", "Port / terminal operator charges (wharfage, port dues pass-through)", "charge", "Port authority wharfage on cargo, terminal charges, DPD charges billed to cargo.",
     ["wharfage", "port charges", "terminal charges", "DPD charges", "port dues", "berth hire"], ["wharfage", "port charges", "DPD"], ["calc.per_container", "calc.per_weight"], "per tariff (TAMP-era scale of rates / port's own)",
     rx=["(?i)wharfage", "(?i)\\bdpd\\b"], gst="own_rate", rate=18, sac="996751", tnotes=SUP_TT, conf="common_practice", roles=["role.service_provider"])
v.ch("line_detention", "Line detention (container days)", "charge", "Shipping line's charge when the container is kept beyond free days outside the terminal (with importer/exporter). Indian usage often calls this 'demurrage'.",
     ["detention", "container detention", "line detention", "DET", "container demurrage", "per diem", "equipment detention"], ["detention", "per diem", "DET", "container days"],
     ["calc.per_time", "calc.tiered"], "Σ slab_days × slab_rate (USD/day) × containers × ROE; days = gate-out to empty return − free days",
     al={"hi_latn": ["detention", "dabba rukai", "container kiraya"], "gu_latn": ["detention"]}, rx=["(?i)\\b(container\\s*)?detention\\b", "(?i)per\\s*diem"], co=[f("days_used"), f("free_days")], basis=f("days_used"),
     rng={"USD_per_20_per_day_slab1": [10, 40], "USD_per_40_per_day_slab1": [20, 80]}, gst="own_rate", rate=18, sac="996719",
     tnotes="Treated as consideration for extended use of container (taxable 18%) by most lines; argument that it is compensation (CBIC 2024 LD circular) – verify.", conf="verify", roles=LINE,
     edges=["Detention waiver obtained after billing → credit note.", "Exporter's detention when cargo is rolled over by the line is disputable."])
v.ch("port_demurrage", "Port / CFS demurrage (cargo storage)", "charge", "Storage charges by port/terminal/CFS for cargo/containers beyond free time inside the facility.", ["demurrage", "port demurrage", "terminal demurrage", "port storage", "CFS demurrage"],
     ["demurrage", "port storage"], ["calc.per_time", "calc.tiered"], "Σ slab_days × rate × units", al={"hi_latn": ["demurrage", "damrej", "damraj"]}, rx=["(?i)demurr?age"], gst="own_rate", rate=18, sac="996729", tnotes=SUP_TT, roles=["role.service_provider"])
v.ch("do_fee", "Delivery order (DO) fee", "charge", "Line/NVOCC fee to issue delivery order to consignee/CHA after charges are paid and OBL surrendered.", ["DO charges", "delivery order fee", "D/O fee", "DO release", "e-DO"], ["DO", "delivery order", "D/O"],
     ["calc.flat", "calc.per_container"], "per BL + per container", al={"hi_latn": ["DO kharcha", "DO charge"]}, rx=["(?i)\\bd\\.?/?o\\.?\\s*(fee|chg|charges?)", "(?i)delivery\\s*order"], rng={"INR_per_BL": [2500, 7000]},
     gst="own_rate", rate=18, sac="996719", tnotes=SUP_TT, roles=LINE)
v.ch("container_cleaning", "Container cleaning / washing", "charge", "Cleaning or chemical washing of returned empties.", ["cleaning charges", "washing", "container wash", "sweeping"], ["cleaning", "washing", "wash"], ["calc.per_container"],
     "containers × rate", rx=["(?i)(container\\s*)?(cleaning|washing)"], rng={"INR_per_container": [300, 3000]}, gst="own_rate", rate=18, sac="996719", tnotes=SUP_TT, roles=LINE)
v.ch("eir_charge", "EIR / container monitoring / empty handling charge", "charge", "Equipment interchange receipt and empty container handling/monitoring at line's yard.", ["EIR charges", "CMC", "container maintenance charge", "empty handling", "MNR"],
     ["EIR", "CMC", "empty handling"], ["calc.per_container"], "containers × rate", rx=["(?i)\\be\\.?i\\.?r\\b", "(?i)\\bc\\.?m\\.?c\\b"], gst="own_rate", rate=18, sac="996719", tnotes=SUP_TT, roles=LINE)
v.ch("vgm_charge", "VGM declaration / weighment fee", "charge", "Verified gross mass weighment/declaration fee (SOLAS, from 1 Jul 2016).", ["VGM", "VGM charges", "weighment", "verified gross mass"], ["VGM", "verified gross mass"],
     ["calc.per_container"], "containers × rate", rx=["(?i)\\bv\\.?g\\.?m\\b"], rng={"INR_per_container": [150, 800]}, gst="own_rate", rate=18, sac="996719", tnotes=SUP_TT, roles=LINE)
v.ch("bl_amendment", "BL / manifest amendment fee", "charge", "Correction of BL data or IGM/EGM after cut-off.", ["amendment fee", "BL correction", "manifest amendment", "COD change", "switch BL"], ["amendment", "correction", "switch BL"],
     ["calc.flat"], "per amendment", rx=["(?i)amendment\\s*(fee|chg|charges?)"], rng={"USD_per_amendment": [25, 150]}, gst="own_rate", rate=18, sac="996719", tnotes=SUP_TT, roles=LINE)
v.ch("manifest_filing", "Advance manifest filing (AMS / ENS / ACI / ACD / IGM-EGM)", "charge", "Electronic manifest filing fees for US AMS, EU ENS (ICS2), Canada ACI, China etc., and Indian SCMTR filings.",
     ["AMS", "ENS", "ACI", "ACD", "ISF", "manifest filing", "ICS2", "IGM filing"], ["AMS", "ENS", "ACI", "ISF", "ICS2"], ["calc.flat"], "per BL", rx=["(?i)\\b(ams|ens|aci|isf|acd|ics2)\\b"], rng={"USD_per_BL": [25, 50]},
     gst="own_rate", rate=18, sac="996719", tnotes=SUP_TT, roles=LINE)
v.ch("telex_release", "Telex release / BL surrender fee", "charge", "Fee for releasing cargo without original BL at destination.", ["telex release", "surrender fee", "express release fee"], ["telex", "surrender"], ["calc.flat"], "per BL",
     rx=["(?i)telex\\s*release"], gst="own_rate", rate=18, sac="996719", tnotes=SUP_TT, roles=LINE)
v.ch("late_cutoff_fee", "Late documentation / late VGM / late gate-in fee", "charge", "Penalty-like fee for missing SI/VGM/gate cut-offs.", ["late SI fee", "late documentation", "late VGM", "late gate in", "cut-off extension"], ["late SI", "late VGM", "cut-off"],
     ["calc.flat"], "per BL / per container", gst="own_rate", rate=18, sac="996719", tnotes=SUP_TT, roles=LINE)
v.ch("container_damage", "Container damage / repair recovery", "charge", "Repair cost of damage found at empty return (EIR inspection).", ["damage repair", "MNR", "container repair", "damage recovery"], ["damage", "repair", "MNR"],
     ["calc.actuals"], "surveyed repair estimate", gst="own_rate", rate=18, tnotes="Treated as service/recovery by lines (18%); compensation view possible – verify.", conf="verify", roles=LINE)
v.ch("reefer_charges", "Reefer plug-in / monitoring / PTI", "charge", "Electricity and monitoring for reefers at terminal/CFS; pre-trip inspection.", ["reefer plugging", "plug in", "reefer monitoring", "PTI", "genset"], ["reefer", "plug", "PTI", "genset"],
     ["calc.per_time"], "hours_or_days × rate × containers", rx=["(?i)reefer\\s*(plug|monitor)", "(?i)\\bp\\.?t\\.?i\\b"], gst="own_rate", rate=18, sac="996719", tnotes=SUP_TT, roles=LINE)
v.ch("dg_surcharge", "Hazardous / DG surcharge", "charge", "IMDG cargo premium and DG documentation/approval fees.", ["DG surcharge", "HAZ surcharge", "IMO surcharge", "dangerous goods fee", "IMDG"], ["DG", "HAZ", "IMO", "IMDG"],
     ["calc.per_container"], "containers × rate", rx=["(?i)\\b(dg|haz|imo|imdg)\\s*(surcharge|fee)"], gst="own_rate", rate=5, sac="996521", tnotes=SURCH_TT + " DG approval/documentation fees billed separately → 18%.", roles=LINE)
v.ch("oog_surcharge", "Out-of-gauge / flat rack / open top surcharge & lashing", "charge", "Premium for OOG cargo (lost slots) plus lashing/choking/securing charges.", ["OOG", "out of gauge", "lost slot", "lashing", "choking", "securing"], ["OOG", "lashing", "flat rack", "open top"],
     ["calc.per_container", "calc.flat"], "containers × oog_rate + lashing at actuals", rx=["(?i)\\bo\\.?o\\.?g\\b", "(?i)lashing"], gst="own_rate", rate=5, sac="996521", tnotes=SURCH_TT + " Lashing/securing by contractor billed separately → 18%.", conf="verify", roles=LINE)
v.ch("forwarder_handling", "Forwarder handling / agency fee", "charge", "Forwarder's own fee for booking, coordination, documentation (origin/destination handling).", ["handling charges", "agency fee", "service charge", "freight forwarding charges", "coordination fee", "forwarding fee"],
     ["handling", "agency", "forwarding", "service charge"], ["calc.flat", "calc.per_container", "calc.per_volume"], "per shipment | per container | per W/M", al={"hi_latn": ["handling kharcha", "agency"]},
     rx=["(?i)(agency|handling|forwarding)\\s*(fee|chg|charges?)"], rng={"INR_per_shipment": [1500, 10000]}, gst="own_rate", rate=18, sac="996713", tnotes=SUP_TT, roles=FF)
v.ch("forwarder_margin", "Freight margin / mark-up (principal basis)", "informational", "Forwarder acting as principal resells freight bought from the line; margin is embedded in the sold freight (not a separate line).",
     ["margin", "spread", "mark-up", "net freight vs sell rate"], ["margin", "mark up", "buy rate", "sell rate"], ["calc.formula"], "sell_rate − buy_rate (per container)", gst="follows_principal", inval=True,
     tnotes="Principal: entire freight is forwarder's supply (5% / 18% per component). Agent: only commission is its supply (18%); freight passed at actuals as pure agent if rule 33 met.", conf="common_practice", roles=FF)
v.ch("freight_commission", "Freight commission / brokerage from line", "charge", "Commission paid by line to IATA-like ocean freight agents/forwarders for bookings.", ["freight commission", "brokerage", "FAC", "booking commission"], ["commission", "brokerage", "FAC"],
     ["calc.percent_of_freight"], "ocean_freight × pct/100", rx=["(?i)\\bf\\.?a\\.?c\\b", "(?i)brokerage"], rng={"pct_of_freight": [1.25, 5]}, gst="own_rate", rate=18, sac="996713",
     tnotes="Commission from foreign line to Indian agent: intermediary service – POS = supplier location (sec 13(8)(b)) → taxable 18%, not export (verify).", conf="verify", roles=["role.commission_agent", "role.freight_forwarder"])
v.ch("cha_agency_fee", "Customs broker (CHA) agency / clearance fee", "charge", "Customs clearance service fee per shipment/BE/SB.", ["agency charges", "clearance charges", "CHA charges", "customs clearance", "service charges", "custom clearing"],
     ["agency", "clearance", "CHA", "customs clearing"], ["calc.flat", "calc.per_container", "calc.percent_of_base"], "per BE/SB | per container | % of assessable value with min",
     al={"hi_latn": ["CHA kharcha", "clearing kharcha", "custom kharcha"], "gu_latn": ["clearing charge"]}, rx=["(?i)(agency|clearance|clearing)\\s*(fee|chg|charges?)", "(?i)\\bc\\.?h\\.?a\\b"], rng={"INR_per_BE": [2000, 15000]},
     gst="own_rate", rate=18, sac="996712", tnotes="Customs house agency services 18%.", conf="statutory", roles=CHA, ledger="Clearing & Forwarding Income", side="cr")
v.ch("edi_filing", "EDI / BE-SB filing / e-Sanchit upload charges", "charge", "Filing via ICEGATE service centres or own EDI; document upload.", ["EDI charges", "filing charges", "e-sanchit", "ICEGATE filing", "documentation"], ["EDI", "filing", "e-sanchit"],
     ["calc.flat"], "per document", rx=["(?i)\\bedi\\b", "(?i)e-?sanchit"], rng={"INR_per_document": [250, 1500]}, gst="own_rate", rate=18, sac="996712", tnotes="Part of customs house agency service.", roles=CHA)
v.ch("duty_reimbursement", "Customs duty paid on behalf (pure agent)", "reimbursement", "BCD/SWS/IGST/ADD paid by the CHA from its account for the importer, recovered at actuals.",
     ["customs duty", "duty paid", "duty reimbursement", "IGST paid at customs", "duty at actuals"], ["duty", "customs duty", "challan"], ["calc.actuals"], "exact duty per ICEGATE challan",
     al={"hi_latn": ["duty", "custom duty", "chungi (galat)"]}, rx=["(?i)(customs?\\s*)?duty\\s*(paid|reimb)"], gst="outside_scope", inval=False,
     tnotes="Excluded from value under rule 33 if: paid as pure agent with recipient's authorisation, recipient liable for duty, shown separately, recovered at actuals. Import IGST credit goes to importer via BE, not via CHA invoice.", conf="statutory", roles=CHA, ledger="Recoverable from Client", side="dr")
v.ch("pure_agent_reimbursement", "Line / CFS / port charges reimbursed at actuals", "reimbursement", "Third-party invoices in the client's name paid by forwarder/CHA and recovered without margin.", ["reimbursement", "at actuals", "paid on your behalf", "disbursement", "PAOB"],
     ["at actuals", "reimbursement", "paid on behalf", "PAOB"], ["calc.actuals"], "Σ third-party invoice amounts (incl. their GST)", rx=["(?i)at\\s*actuals?", "(?i)paid\\s*on\\s*(your\\s*)?behalf"], gst="outside_scope", inval=False,
     tnotes="Rule 33 CGST Rules: recipient liable to pay third party, authorisation, separately indicated, actual amount, services procured are in addition to own supply. If third-party invoice is in forwarder's own name → not pure agent; include in value at applicable rate.", conf="statutory", roles=["role.pure_agent", "role.customs_broker", "role.freight_forwarder"])
v.ch("duty_facilitation_fee", "Duty payment facilitation / finance charge", "charge", "Fee or interest for funding duty/line charges on behalf of client.", ["duty payment charges", "finance charges", "funding charges", "interest on duty"], ["finance", "funding", "duty payment"],
     ["calc.percent_of_base", "calc.flat"], "funded_amount × pct/100 | flat", rng={"pct": [0.1, 1.0]}, gst="own_rate", rate=18, sac="996712", tnotes="Part of agency service; interest proper on a loan would be exempt – verify characterisation.", conf="verify", roles=CHA)
v.ch("cfs_to_factory_transport", "Transportation CFS/port → factory (and empty return)", "charge", "Road transport of container/cargo arranged by forwarder/CHA.", ["transportation", "trailer charges", "cartage", "local transport", "empty return"], ["transportation", "trailer", "cartage"],
     ["calc.per_container", "calc.per_trip"], "containers × trip rate", al={"hi_latn": ["gaadi bhada", "trailer bhada"]}, gst="own_rate", rate=5, sac="996791",
     tnotes="If forwarder issues consignment note → GTA (5% RCM / 5% / 18%); if bundled with clearing service, composite at 18% possible – verify.", conf="verify", roles=["role.freight_forwarder", "role.transporter"])
v.ch("fumigation", "Fumigation / ISPM-15 treatment", "charge", "Methyl bromide/ALP fumigation of cargo/wood packaging for export.", ["fumigation", "MBR fumigation", "ISPM 15", "phyto treatment"], ["fumigation", "ISPM"], ["calc.per_container"],
     "containers × rate", rx=["(?i)fumigat"], rng={"INR_per_container": [1200, 4000]}, gst="own_rate", rate=18, tnotes="18%; fumigation of agri produce in warehouse exempt – verify.", conf="verify", roles=["role.service_provider"])
v.ch("document_courier", "Original documents courier", "charge", "Courier of OBL/documents to consignee/bank.", ["courier charges", "DHL charges", "document courier"], ["courier"], ["calc.flat"], "per set", gst="own_rate", rate=18, sac="996812", tnotes="Courier 18%.", roles=FF)
v.ch("container_deposit", "Container / detention security deposit", "deposit", "Refundable deposit (or cheque/insurance bond) demanded by line before DO for empty return.", ["container deposit", "security deposit", "detention deposit", "CSD"], ["deposit", "CSD"],
     ["calc.per_container"], "containers × deposit", gst="not_applicable", inval=False, tnotes="Not consideration until forfeited/adjusted against detention (then taxable).", conf="common_practice", roles=LINE)
v.ch("roe_difference", "Exchange-rate (ROE) difference", "adjustment", "Difference arising from line's ROE vs customs/RBI rate, or between invoice and payment dates.", ["ROE difference", "exchange difference", "ex-rate difference", "currency difference"], ["ROE", "exchange difference"],
     ["calc.formula"], "amount_fc × (roe_supplier − roe_reference)", gst="follows_principal", tnotes="Taxable value for services in foreign currency: rate per GAAP on date of time of supply (rule 34); later forex gain/loss is not supply.", conf="statutory", roles=LINE)
v.ch("gst_freight_5", "GST on freight (IGST/CGST+SGST 5%)", "tax", "GST on ocean freight and freight surcharges.", ["IGST 5%", "GST 5%", "CGST 2.5%", "SGST 2.5%"], ["IGST", "CGST", "SGST", "5%"], ["calc.percent_of_subtotal"],
     "freight_group_taxable × 5/100", gst="own_rate", rate=5, inval=False, sac="996521", tnotes=FRT_TT, conf="verify", roles=LINE)
v.ch("gst_services_18", "GST on supporting services 18%", "tax", "GST on THC, DO, documentation, CFS, agency fees.", ["IGST 18%", "CGST 9%", "SGST 9%"], ["IGST", "CGST", "SGST", "18%"], ["calc.percent_of_subtotal"], "services_taxable × 18/100",
     gst="own_rate", rate=18, inval=False, tnotes=SUP_TT, conf="statutory", roles=LINE)
v.ch("tds_freight", "TDS on freight / clearing (194C) or nil for foreign lines", "tax_withholding", "Resident forwarders/CHAs/agents: 194C 1%/2%; payments to foreign shipping companies or their agents for freight: no TDS (taxed u/s 172; CBDT Circular 723/1995).",
     ["TDS", "TDS 194C", "TDS on freight"], ["TDS", "194C", "393"], ["calc.percent_of_subtotal"], "taxable_value_excl_gst × (1|2)/100; 0 for foreign line freight",
     gst="not_applicable", inval=False, tnotes="it_1961: 194C / s.172 + Circular 723; it_2025: s.393 Table (contractor) and the non-resident shipping provision (verify section numbers). Commission to agents: 194H. TDS on reimbursements shown separately with supporting bills – generally not deducted (verify).", conf="verify", roles=LINE)

# ---------------- assemble
data = {
 "id": "vert.ocean_shipping_freight_forwarding",
 "name": "Ocean shipping, NVOCC, freight forwarding, CFS and customs brokerage",
 "sector": "services",
 "summary": "Billing around sea freight in India: shipping lines and their agents, NVOCCs issuing house BLs, freight forwarders (principal or agent), CFS/ICD/port terminal operators and customs brokers (CHA). Invoices mix foreign-currency freight (USD/EUR per container or per W/M for LCL, with BAF/EBS/LSS/CAF/PSS/GRI/ETS surcharges) converted at a stated ROE, INR local charges (THC, BL/DO fee, seal, VGM, ISPS, CFS handling, ground rent, examination, scanning), time-based charges (line detention vs port/CFS demurrage), and pure-agent reimbursements (duty, CFS, line charges at actuals) excluded from GST value under rule 33. GST splits into 5% on freight and freight surcharges and 18% on supporting services; POS rules decide IGST vs CGST+SGST; import-freight RCM no longer applies after Mohit Minerals (verify current position).",
 "subsegments": [
  {"id": "vert.ocean_shipping_freight_forwarding.shipping_line_agent", "name": "Shipping line / line agent in India", "notes": "Maersk, MSC, CMA CGM, Hapag-Lloyd, ONE, COSCO, Evergreen and Indian agents.",
   "billing_specifics": ["Freight invoice in USD with ROE; local charges in INR", "Detention per diem tariff with slabs and free days", "DO release only after all dues + container deposit/undertaking", "IGM/EGM filing under SCMTR"]},
  {"id": "vert.ocean_shipping_freight_forwarding.nvocc", "name": "NVOCC / consolidator", "notes": "Issues HBL, buys MBL space, consolidates LCL.",
   "billing_specifics": ["HBL freight + destination charges billed to importer/exporter", "LCL W/M pricing with minimum 1 W/M", "Co-loading between NVOCCs; back-to-back MBL/HBL reconciliation", "Own DO fee + line DO collected separately"]},
  {"id": "vert.ocean_shipping_freight_forwarding.freight_forwarder", "name": "Freight forwarder (principal / agent)", "notes": "Sells door-to-port/door-to-door solutions.",
   "billing_specifics": ["Principal: single invoice, freight 5% + services 18%; margin embedded", "Agent: commission/handling 18% + pass-through at actuals", "Multi-currency invoicing; profit share with overseas agents (debit/credit notes in USD)"]},
  {"id": "vert.ocean_shipping_freight_forwarding.cfs_icd_operator", "name": "CFS / ICD / terminal operator", "notes": "Container freight stations near ports; dry ports inland.",
   "billing_specifics": ["Tariff per container size: handling, ground rent slabs, examination, scanning, weighment", "DPD (direct port delivery) clients skip CFS", "Invoices in importer's name → used as pure-agent proof by CHA"]},
  {"id": "vert.ocean_shipping_freight_forwarding.customs_broker", "name": "Customs broker (CHA)", "notes": "Licensed under Customs Brokers Licensing Regulations 2018.",
   "billing_specifics": ["Agency fee + EDI + documentation at 18%", "Reimbursement statement: duty, CFS, line, port, transport with vendor bills", "Often also arranges transport (GTA leg) – separate classification"]},
  {"id": "vert.ocean_shipping_freight_forwarding.coastal_shipping", "name": "Coastal shipping / Andaman & Lakshadweep supply", "notes": "India–India sea legs.", "billing_specifics": ["INR freight per container; 5% GST; some essential goods exempt (verify)"]},
  {"id": "vert.ocean_shipping_freight_forwarding.break_bulk_project", "name": "Break-bulk / project / chartering", "notes": "Per freight ton, lump-sum charters, laytime and vessel demurrage/despatch.",
   "billing_specifics": ["Freight per FRT (W/M) or lump sum; laytime statement → vessel demurrage/despatch", "Stevedoring, wharfage at port tariffs", "Charter hire of vessel – rental of water vessel (SAC 996602, verify rate)"]},
  {"id": "vert.ocean_shipping_freight_forwarding.inland_waterways", "name": "Inland waterways (NW-1 Ganga, NW-2 Brahmaputra, Indo-Bangladesh protocol)", "notes": "Barge freight per tonne.", "billing_specifics": ["Per tonne-km barge freight; terminal charges at IWAI terminals (verify)"]}
 ],
 "typical_roles": ["role.freight_forwarder", "role.customs_broker", "role.pure_agent", "role.service_provider", "role.commission_agent", "role.transporter", "role.importer", "role.exporter", "role.merchant_exporter"],
 "typical_channels": ["chan.export", "chan.import", "chan.b2b_credit"],
 "hsn_sac": [
  {"code": "9965", "description": "Goods transport services", "gst_rate_pct": 5, "notes": "Transport of goods by vessel 5%.", "confidence": "statutory"},
  {"code": "996521", "description": "Coastal and transoceanic water transport of goods", "gst_rate_pct": 5, "notes": "ITC of input services only (verify).", "confidence": "common_practice"},
  {"code": "996522", "description": "Inland water transport of goods", "gst_rate_pct": 5, "notes": "verify", "confidence": "verify"},
  {"code": "996602", "description": "Rental of water vessels with operator (charter)", "gst_rate_pct": 18, "notes": "verify GST 2.0 rate", "confidence": "verify"},
  {"code": "996711", "description": "Container handling services", "gst_rate_pct": 18, "notes": "CFS/terminal handling", "confidence": "common_practice"},
  {"code": "996712", "description": "Customs house agency services", "gst_rate_pct": 18, "notes": "CHA fees", "confidence": "common_practice"},
  {"code": "996713", "description": "Clearing and forwarding services", "gst_rate_pct": 18, "notes": "Forwarder handling", "confidence": "common_practice"},
  {"code": "996719", "description": "Other cargo and baggage handling", "gst_rate_pct": 18, "notes": "THC, DO, BL fee, detention as billed by lines", "confidence": "common_practice"},
  {"code": "996729", "description": "Other storage and warehousing", "gst_rate_pct": 18, "notes": "Ground rent / demurrage", "confidence": "common_practice"},
  {"code": "996751", "description": "Port and waterway operation services", "gst_rate_pct": 18, "notes": "Port dues, ISPS, wharfage", "confidence": "common_practice"},
  {"code": "996752", "description": "Pilotage and berthing services", "gst_rate_pct": 18, "notes": "Vessel-side; line cost", "confidence": "common_practice"}
 ],
 "billing_models": ["bm.contract_rate", "bm.volume_based", "bm.weight_based", "bm.chargeable_weight", "bm.time_based", "bm.cost_plus", "bm.commission", "bm.package", "bm.tariff_slab"],
 "header_fields": v.hfields,
 "line_item_fields": v.lfields,
 "charge_elements": v.charges,
 "uses_universal_charges": ["chg.documentation_fee", "chg.handling", "chg.detention", "chg.demurrage", "chg.insurance_transit", "chg.fuel_surcharge", "chg.surcharge", "chg.reimbursement_pure_agent", "chg.bank_charges", "chg.testing_inspection", "chg.weighment", "chg.packing_forwarding", "chg.loading", "chg.unloading", "chg.deposit_refundable", "chg.late_payment_interest", "chg.round_off", "chg.igst", "chg.cgst", "chg.sgst", "chg.tds_income_tax", "chg.brokerage_commission"],
 "computation_order": steps(
  ("LCL revenue ton", "wm = max(1, max(cbm, gross_kg/1000))", "wm"),
  ("Base freight (FC)", "FCL: Σ containers × rate(type) | LCL: wm × rate_per_wm | break bulk: FRT × rate", "freight_fc"),
  ("Freight surcharges (FC)", "BAF + EBS + LSS + ETS + PSS + GRI + war risk + congestion + canal + CIC (per container) ; CAF = freight_fc × caf_pct", "surcharges_fc"),
  ("Convert to INR", "freight_inr = (freight_fc + surcharges_fc) × ROE; ROE = supplier's stated rate; reference: CBIC customs rate (goods) / GAAP-RBI rate (services, rule 34)", "freight_group_inr"),
  ("Local charges (INR)", "THC + BL/doc + seal + VGM + ISPS + DO + EIR + cleaning + amendment + AMS/ENS + telex + forwarder handling", "local_inr"),
  ("Time-based", "detention = Σ_slabs days × rate × containers × ROE; days = empty_return − gate_out + 1 − free_days (line's counting convention); ground rent / port demurrage similarly per facility tariff", "time_inr"),
  ("CHA services", "agency + EDI + facilitation", "cha_inr"),
  ("Split GST groups", "group5 = freight_group_inr (+ freight-like surcharges); group18 = local_inr + time_inr + cha_inr", "groups"),
  ("GST", "group5 × 5% + group18 × 18%; IGST if POS state ≠ supplier state or export transport (destination outside India); else CGST+SGST", "gst"),
  ("Pure-agent reimbursements", "Σ third-party invoices in client's name at actuals (no GST added by agent)", "reimb"),
  ("Invoice total", "group5 + group18 + gst + reimb ± round_off", "invoice_total"),
  ("TDS by payer", "resident supplier: (group5 + group18) × 1%/2% (194C); foreign line freight: nil", "tds"),
  ("Net payable", "invoice_total − tds − deposits_adjusted", "net_payable")
 ),
 "documents": [
  {"doc": "doc.commercial_invoice", "when": "Exporter's invoice; basis of shipping bill value and incoterm", "mandatory": True},
  {"doc": "doc.export_invoice", "when": "GST export invoice (LUT or IGST paid)", "mandatory": True},
  {"doc": "doc.packing_list", "when": "Every export/import shipment", "mandatory": True},
  {"doc": "doc.shipping_bill", "when": "Export customs declaration (SB no., LEO date, port code)", "mandatory": True},
  {"doc": "doc.bill_of_entry", "when": "Import customs declaration linked to IGM/line no.", "mandatory": True},
  {"doc": "doc.bill_of_lading_master", "when": "Issued by line to NVOCC/shipper", "mandatory": True},
  {"doc": "doc.bill_of_lading_house", "when": "Issued by NVOCC/forwarder to actual shipper", "mandatory": False},
  {"doc": "doc.sea_waybill", "when": "Non-negotiable alternative to BL (open account shipments)", "mandatory": False},
  {"doc": "doc.delivery_order", "when": "Issued by line/NVOCC after charges paid; needed by CFS/port to release", "mandatory": True},
  {"doc": "doc.gate_pass", "when": "Equipment Interchange Receipt (EIR) for empty pick-up/return and CFS/port gate passes", "mandatory": True, "local_name": "EIR / gate-in-gate-out"},
  {"doc": "doc.weighbridge_slip", "when": "VGM declaration (SOLAS) with weighbridge slip before gate-in", "mandatory": True, "local_name": "VGM certificate"},
  {"doc": "doc.certificate_of_origin", "when": "FTA/preferential origin", "mandatory": False},
  {"doc": "doc.letter_of_credit", "when": "LC shipments – BL terms must match LC", "mandatory": False},
  {"doc": "doc.insurance_policy", "when": "CIF/CIP shipments – marine cargo policy", "mandatory": False},
  {"doc": "doc.tax_invoice", "when": "Line / forwarder / CFS / CHA invoices (5% freight, 18% services)", "mandatory": True},
  {"doc": "doc.debit_note", "when": "Detention, amendments, profit-share with overseas agent", "mandatory": False},
  {"doc": "doc.credit_note", "when": "Detention waiver, rate correction", "mandatory": False},
  {"doc": "doc.statement_of_account", "when": "Reimbursement statement from CHA with vendor bills", "mandatory": False},
  {"doc": "doc.e_way_bill", "when": "Road movement port/CFS ↔ factory (export goods to port; imports from CFS)", "mandatory": True},
  {"doc": "doc.lorry_receipt", "when": "Trailer movement", "mandatory": False},
  {"doc": "doc.railway_receipt", "when": "ICD–port rail leg", "mandatory": False},
  {"doc": "doc.ebrc", "when": "Export proceeds realisation", "mandatory": False},
  {"doc": "doc.e_invoice_irn", "when": "Forwarder/CHA/line with AATO > ₹5 cr (transport-of-goods-by-vessel services are not in the e-invoice exclusion list except GTA/passenger – verify)", "mandatory": False},
  {"doc": "doc.tds_certificate", "when": "TDS deducted by client", "mandatory": False}
 ],
 "document_flows": [
  {"name": "Export FCL", "flow": ["doc.commercial_invoice", "doc.packing_list", "doc.export_invoice", "doc.gate_pass", "doc.weighbridge_slip", "doc.e_way_bill", "doc.shipping_bill", "doc.bill_of_lading_master", "doc.bill_of_lading_house", "doc.tax_invoice", "doc.ebrc"], "notes": "Booking → empty pick-up (EIR) → stuffing → VGM → gate-in → SB/LEO → on-board → BL → freight & local charges invoice."},
  {"name": "Import FCL", "flow": ["doc.bill_of_lading_master", "doc.bill_of_entry", "doc.tax_invoice", "doc.delivery_order", "doc.gate_pass", "doc.e_way_bill", "doc.lorry_receipt", "doc.gate_pass", "doc.debit_note"], "notes": "Arrival notice → pay line charges → DO → BE assessment/duty → CFS out-of-charge → transport → empty return (EIR) → detention invoice."},
  {"name": "Import LCL via NVOCC", "flow": ["doc.bill_of_lading_house", "doc.tax_invoice", "doc.delivery_order", "doc.bill_of_entry", "doc.statement_of_account"]},
  {"name": "CHA billing", "flow": ["doc.bill_of_entry", "doc.tax_invoice", "doc.statement_of_account"], "notes": "Agency invoice (18%) + reimbursement statement with duty challans, CFS and line invoices in importer's name."}
 ],
 "taxes": [
  {"tax": "tax.gst.igst", "when": "Inter-state POS; export transport (destination outside India) between Indian parties", "notes": "5% freight, 18% services"},
  {"tax": "tax.gst.cgst", "when": "Intra-state supporting services", "notes": "9% (or 2.5% freight if intra-state POS)"},
  {"tax": "tax.gst.sgst", "when": "Intra-state", "notes": ""},
  {"tax": "tax.gst.utgst", "when": "Intra-UT", "notes": ""},
  {"tax": "tax.gst.rcm", "when": "Import of services from foreign forwarder/agent by Indian business (e.g. destination handling paid abroad); import ocean freight RCM no longer applies (verify)", "notes": ""},
  {"tax": "tax.customs.bcd", "when": "On imported goods, paid via BE (CHA reimbursement)", "notes": ""},
  {"tax": "tax.customs.sws", "when": "Imports", "notes": "10% of BCD (verify exemptions)"},
  {"tax": "tax.customs.igst_import", "when": "Imports", "notes": "Credit to importer"},
  {"tax": "tax.it.tds", "when": "Resident forwarders/CHA/CFS (194C), agents (194H); none on foreign line freight", "notes": "it_2025: s.393 (verify)"},
  {"tax": "tax.foreign.vat", "when": "Destination charges abroad passed through by overseas agents", "notes": "Not Indian GST"}
 ],
 "compliance": v.comps,
 "scale_variations": {
  "scale.nano": "Unregistered sub-agents/runners at ports (Tuticorin, Kolkata, Mundra) handling paperwork for small exporters: kacha lump-sum bills ('line + CFS kharcha'), receipts of line/CFS payments attached, no GST if below ₹20 L. Informal 'speed money' entries appear in their own notes – never billable.",
  "scale.micro": "Single-office CHA or small forwarder: Tally invoices with agency fee 18% + reimbursement sheet; rates from co-loaders; WhatsApp quotes in USD per container 'all-in'.",
  "scale.small": "Regional NVOCC/forwarder with 2–5 branches: freight invoices in USD+INR, HBL issuance, LCL consolidation, detention tracking in spreadsheets; LUT not relevant (services), IGST on export freight.",
  "scale.medium": "Multi-port forwarder/CFS operator: ERP/freight software (CargoWise-type), e-invoicing (AATO > ₹5 cr), multi-GSTIN, customer credit, overseas agent profit-share settlements.",
  "scale.large": "Large 3PL/forwarder, port-based CFS chains: API bookings, auto-ROE from bank feeds, automated detention billing from EIR feeds, e-DO platforms.",
  "scale.enterprise_listed": "Global lines' Indian arms and listed logistics/port companies (e.g. port terminal operators, listed CFS/ICD operators, CONCOR-type): tariff publications, ESG surcharges, centralised billing and collection portals, segment reporting."
 },
 "role_variations": {
  "role.service_provider": "Shipping line/agent: freight (5%) + local charges (18%); detention; DO; files IGM/EGM.",
  "role.freight_forwarder": "Principal (buys/sells space, issues HBL as NVOCC, margin taxable) or agent (commission + pure-agent pass-through). MTO registration with DGS for through multimodal documents.",
  "role.customs_broker": "Agency fees 18%; reimbursements at actuals under rule 33; obligations under CBLR 2018 (KYC, advising compliance).",
  "role.pure_agent": "Recovery of third-party charges strictly at actuals with invoices in client's name.",
  "role.importer": "Pays destination charges (CFR/CIF) or all freight (FOB); claims ITC on 18% services; detention exposure.",
  "role.exporter": "Pays origin charges (FOB) or freight too (CFR/CIF); IGST on export freight is ITC; VGM responsibility.",
  "role.commission_agent": "Freight commission from foreign line – intermediary, taxable in India (verify).",
  "role.transporter": "Trailer operators for port/CFS haulage (GTA rules)."
 },
 "state_variations": [
  sv("state.MH", "JNPT/Nhava Sheva (INNSA1; JNPCT, NSICT, GTI, BMCT/PSA, NSFT terminals) – India's largest container port with many CFSs (Dronagiri, Uran, Panvel); Mumbai port (break bulk); ICDs at Nagpur (MIHAN), Pune (Talegaon/Chakan). DPD widely used. Mathadi labour at CFS. Western DFC linking to North Indian ICDs.", ["Nhava Sheva", "JNPT", "Dronagiri", "DPD"]),
  sv("state.GJ", "Mundra (APSEZ, INMUN1) – largest private port; Kandla/Deendayal (INIXY1) bulk & containers; Pipavav (APM); Hazira (Adani/AMNS); ICD Khodiyar (Ahmedabad). Port-led rail to NCR via Western DFC.", ["Mundra", "Kandla", "Deendayal", "Pipavav", "Hazira", "Khodiyar"]),
  sv("state.TN", "Chennai port (INMAA1), Kattupalli (Adani), Ennore/Kamarajar (bulk & cars), Tuticorin/VOC (coir, granite, textiles). Chennai CFS cluster on Manali/Ponneri roads.", ["Chennai", "Kattupalli", "Ennore", "VOC", "Tuticorin"]),
  sv("state.AP", "Visakhapatnam (VCT), Gangavaram, Krishnapatnam (Adani). Pharma/aquaculture exports; reefer charges common.", ["Vizag", "Krishnapatnam", "Gangavaram"]),
  sv("state.WB", "Kolkata (KPD) and Haldia (HDC) riverine ports with draft limits – feeder services, higher THC/feeder surcharges; Nepal/Bhutan transit cargo under transit treaties (customs transit declarations).", ["Kolkata", "Haldia", "Nepal transit"]),
  sv("state.KL", "Cochin – Vallarpadam ICTT (DP World); Vizhinjam deep-water transhipment port (opened 2024-25 – verify tariffs); spices/seafood reefer exports; headload workers' rules at CFS.", ["Vallarpadam", "ICTT", "Vizhinjam"], "verify"),
  sv("state.KA", "New Mangalore port (NMPA, INNML1); ICD Whitefield (Bengaluru, CONCOR) and private ICDs; Bengaluru exporters move via Chennai/Kattupalli.", ["Mangalore", "Whitefield"]),
  sv("state.OD", "Paradip (bulk, some containers), Dhamra, Gopalpur – mostly bulk/break-bulk; coal/iron ore laytime billing.", ["Paradip", "Dhamra"]),
  sv("state.GA", "Mormugao (iron ore bulk, small container volumes).", ["Mormugao"]),
  sv("state.DL", "ICD Tughlakabad (INTKD6, CONCOR) and ICD Patparganj (INPPG6) – import BEs filed at ICD; ground rent and rail haulage to JNPT/Mundra; IHC on through BLs.", ["ICD TKD", "Patparganj"]),
  sv("state.UP", "ICD Dadri (Greater Noida, multiple CFS operators), ICD Kanpur, Moradabad (handicrafts); Eastern/Western DFC junction at Dadri.", ["Dadri", "ICD Dadri"]),
  sv("state.HR", "ICD Garhi Harsaru (Gurugram), Rewari, Ballabgarh, Sonipat private ICDs.", ["Garhi Harsaru", "Rewari"]),
  sv("state.PB", "ICDs at Ludhiana (Dhandari Kalan, Sahnewal), Mandi Gobindgarh area – hosiery, cycles, auto parts exports via Mundra/JNPT; high IHC & CIC (imbalance).", ["ICD Ludhiana", "Dhandari Kalan", "Sahnewal"]),
  sv("state.RJ", "ICD Jaipur (Kanakpura), Jodhpur (Bhagat ki Kothi), Bhilwara – handicraft/stone exports.", ["ICD Jaipur", "Kanakpura"]),
  sv("state.MP", "ICD Pithampur/Indore, Mandideep (Bhopal).", ["Pithampur", "Mandideep"]),
  sv("state.TS", "ICD Sanathnagar/Hyderabad dry ports; pharma exports via Chennai/Krishnapatnam/Vizag.", ["ICD Hyderabad"]),
  sv("state.CG", "ICD Raipur/Naya Raipur – steel and rice exports via Vizag.", []),
  sv("state.AS", "ICD Amingaon (Guwahati); Pandu IWT terminal on NW-2; Indo-Bangladesh protocol route barge freight.", ["Amingaon", "Pandu", "NW-2"]),
  sv("state.BR", "Kalughat IWT terminal (NW-1); ICD Patna/Bihta – verify operations.", [], "verify"),
  sv("state.JH", "Sahibganj multimodal terminal on NW-1; ICD Jamshedpur.", ["Sahibganj"]),
  sv("state.AN", "Coastal shipping from Chennai/Kolkata/Vizag to Port Blair; Shipping Corporation/Directorate of Shipping Services; essential goods freight concessions (verify).", ["Port Blair"], "verify"),
  sv("state.LD", "Supplies by sea from Kochi/Beypore/Mangalore; barge and ship freight per tonne.", []),
  sv("state.PY", "Karaikal port (bulk) – coal/cement; Puducherry small port.", ["Karaikal"]),
  sv("state.UK", "ICD near Rudrapur/Kashipur (private) – verify.", [], "verify"),
  sv("state.HP", "No port/ICD of note (Baddi pharma exports via ICD Ludhiana/Garhi Harsaru).", []),
  sv("state.JK", "No sea access; cargo via Punjab/Delhi ICDs; Ladakh/JK special carrier tariffs inland.", []),
  sv("state.DH", "Silvassa/Daman exporters via JNPT/Hazira – short road haul.", [])
 ],
 "regional_terms": [
  rt("samudri bhada / jahaz bhada", "hi_latn", c("ocean_freight_fcl")), rt("dabba", "hi_latn", f("container_no"), "slang for container"),
  rt("detention / damrej", "hi_latn", c("line_detention"), "Indian trade often says 'demurrage' for line detention – resolve by issuer (line = detention, CFS/port = demurrage)"),
  rt("ground rent", "en", c("cfs_ground_rent")), rt("CHA kharcha", "hi_latn", c("cha_agency_fee")), rt("DO kharcha", "hi_latn", c("do_fee")),
  rt("all-in", "en", c("ocean_freight_fcl"), "rate bundling surcharges – needs split"), rt("C&F / CNF", "en", f("incoterm"), "= CFR"), rt("PAOB", "en", c("pure_agent_reimbursement"), "paid on account of buyer"),
  rt("telex", "en", c("telex_release")), rt("rebate / negative freight", "en", c("ocean_freight_lcl"), "LCL export rate below zero to forwarder"),
  rt("kappal kattanam", "ta_latn", c("ocean_freight_fcl")), rt("jahaj bhara", "bn_latn", c("ocean_freight_fcl")),
  rt("speed money", "en", c("pure_agent_reimbursement"), "Informal payment – NOT a reimbursement; exclude and flag"),
  rt("DPD", "en", c("port_charges"), "Direct port delivery – bypass CFS"), rt("Mathadi", "mr_latn", c("cfs_handling"), "union labour at CFS in Maharashtra")
 ],
 "detection_signals": {
  "strong": ["B/L No", "MBL / HBL", "container no matching ISO 6346", "vessel / voyage", "POL / POD", "ocean freight + BAF/THC", "ROE", "DO charges", "detention days with free days", "IGM / line no", "SAC 996521 / 996719 / 996712", "W/M"],
  "medium": ["CFS", "ground rent", "seal", "VGM", "ISPS", "LCL", "FCL", "20GP / 40HC", "telex release", "shipping bill no / bill of entry no"],
  "weak": ["USD", "freight", "port", "handling"],
  "hsn_prefixes": ["9965", "996521", "996522", "996602", "9967", "996711", "996712", "996713", "996719", "996729", "996751"],
  "units": ["unit.container_20", "unit.container_40", "unit.teu", "unit.cubic_metre", "unit.metric_ton", "unit.kilogram", "unit.day"],
  "regex": {
   "container_iso6346": "\\b[A-Z]{3}[UJZ]\\s?\\d{6}\\s?\\d\\b",
   "container_check_digit": "values: 0-9 = face; A=10,B=12,C=13,D=14,E=15,F=16,G=17,H=18,I=19,J=20,K=21,L=23,M=24,N=25,O=26,P=27,Q=28,R=29,S=30,T=31,U=32,V=34,W=35,X=36,Y=37,Z=38; check = (Σ_{i=0..9} v_i × 2^i) mod 11, 10→0",
   "mbl_scac": "\\b(MAEU|MSCU|MEDU|CMDU|HLCU|ONEY|COSU|EGLV|OOLU|YMLU|ZIMU|HDMU|SUDU|APLU|WHLC|KMTC|SMLM)[A-Z0-9]{6,12}\\b",
   "bl_generic": "(?i)\\b(?:M|H|O)?B/?L\\s*(?:no\\.?|#|number)?\\s*[:\\-]?\\s*([A-Z0-9/\\-]{6,20})",
   "shipping_bill_or_be": "(?i)\\b(?:S\\.?B\\.?|shipping\\s*bill|B\\.?E\\.?|bill\\s*of\\s*entry)\\s*(?:no\\.?)?\\s*[:\\-]?\\s*(\\d{7})\\b",
   "indian_port_code": "\\bIN[A-Z]{3}[1-6]\\b",
   "unlocode": "\\b[A-Z]{2}[A-Z2-9]{3}\\b",
   "igm_line": "(?i)IGM\\s*(?:no\\.?)?\\s*\\d{5,7}.*?line\\s*(?:no\\.?)?\\s*\\d+",
   "container_type": "\\b(20|40|45)\\s?(GP|DV|HC|HQ|RF|RH|FR|OT|TK)\\b|\\b(22G1|42G1|45G1|22R1|45R1|22U1|42U1|22P1|42P1|22T1)\\b"
  },
  "negative": ["MAWB", "HAWB", "IATA", "per kg chargeable weight", "lorry receipt", "railway receipt", "docket"]
 },
 "validation_rules": v.rules,
 "example_invoices": [],
 "edge_cases": [
  "All-in freight quotes that include THC/BL fee must be split: THC/doc 18%, freight 5%.",
  "Import CIF shipment: importer receives no freight invoice; destination charges only (18%). No RCM on ocean freight after Mohit Minerals and omission of the entry (verify).",
  "FOB import with freight collect billed by an Indian NVOCC: GST on the freight component is unsettled – check current CBIC position (verify) before charging/claiming.",
  "Export freight billed by Indian forwarder to Indian exporter: POS = destination outside India → IGST even if both in same state.",
  "Forwarder billing a foreign agent for Indian origin services: may qualify as export of service if POS outside India (sec 13(9) omitted from 1 Oct 2023 → POS = recipient location – verify) and payment in convertible foreign exchange.",
  "Detention vs demurrage naming: Indian importers often call line detention 'demurrage'; classify by issuer (line/NVOCC vs port/CFS) and by what is stored (container vs cargo).",
  "Line ROE higher than customs/RBI rate: taxable value per rule 34 for services; disputes over ROE mark-ups are commercial – flag deviation > 1.5%.",
  "CHA reimbursement lines with vendor invoices in the CHA's own name fail rule 33 → must be included in taxable value at the vendor service's rate.",
  "Container deposit forfeited against detention becomes consideration → invoice detention with GST.",
  "LCL minimum 1 W/M: 0.4 CBM, 150 kg shipment charged as 1 W/M.",
  "Negative LCL freight (rebate) from co-loader to forwarder – appears as credit; GST on rebate via credit note.",
  "High-seas sale before BE: line DO endorsed to buyer; freight already in CIF; BL endorsements; no GST on the high-seas sale itself.",
  "Shipping line invoice issued by agent on behalf of foreign principal – GSTIN of agent; the agent may be intermediary for its commission.",
  "Coastal movement of export cargo to transhipment hub (e.g. Mundra→Colombo is foreign; Mundra→Vizhinjam is coastal) – rate & POS differ.",
  "Free-days counting conventions (calendar vs working days, gate-out day counted or not) produce ±1-day detention differences."
 ],
 "related_verticals": ["vert.import_export_trade", "vert.road_transport_gta", "vert.rail_freight_multimodal", "vert.air_freight_cargo", "vert.warehousing_cold_storage_3pl", "vert.courier_express_parcel"],
 "sources_to_verify": [
  "CBIC Notification 11/2017-CTR as amended (transport of goods by vessel 5%; GST 2.0 changes Sep 2025)",
  "CBIC Notification 12/2017-CTR & 9/2017-IT(R) – lapse of export freight exemption after 30 Sep 2022; goods exempt when transported by vessel within India",
  "Union of India v Mohit Minerals (SC, 19 May 2022) and subsequent omission of import ocean-freight RCM entry (date/notification to verify)",
  "IGST Act sec 12(8) proviso and sec 13(9) omission (Finance Act 2023, effective 1 Oct 2023 – verify)",
  "Rule 33 (pure agent) and Rule 34 (exchange rate) CGST Rules",
  "Customs Brokers Licensing Regulations 2018; Sea Cargo Manifest and Transhipment Regulations 2018",
  "DG Shipping VGM guidelines (SOLAS, 2016); DG Shipping / Ministry advisories on shipping line charges transparency (verify)",
  "CBIC fortnightly customs exchange rate notifications",
  "Income-tax: s.172 and CBDT Circular 723/1995 (1961 Act); Income-tax Act 2025 equivalents and s.393 table (verify)",
  "CBIC circular on liquidated damages/compensation (2024) – detention characterisation",
  "Major Port Authorities Act 2021 – port scale of rates (replaced TAMP)"
 ]
}

v.comp("cblr_2018", "Customs Brokers Licensing Regulations 2018", "Any person acting as CHA", "Licence, KYC of clients, obligations; G-card/H-card staff.", "statutory")
v.comp("scmtr_manifest", "IGM/EGM and manifest filing (SCMTR 2018)", "Shipping lines/agents/NVOCCs (consol manifests)", "Arrival/departure manifests filed electronically; amendments attract fees/penalties.", "statutory")
v.comp("vgm", "Verified Gross Mass (SOLAS)", "Every export container", "Shipper declares VGM before gate-in (Method 1 or 2); from 1 Jul 2016.", "statutory")
v.comp("mto_registration", "MTO registration (Multimodal Transportation of Goods Act 1993)", "Forwarders issuing multimodal transport documents/through BLs", "Registration with Directorate General of Shipping (competent authority) – validity and renewal.", "statutory")
v.comp("rule33_pure_agent", "Pure agent conditions (rule 33)", "CHA/forwarder recovering third-party costs", "Contractual authorisation, recipient liability, invoice in recipient's name, separate disclosure, actual amount.", "statutory")
v.comp("rule34_exchange", "Exchange rate for taxable value (rule 34)", "Invoices in foreign currency", "Goods: CBIC customs notified rate on date of time of supply; services: rate per GAAP on date of time of supply.", "statutory")
v.comp("be_timelines", "Bill of entry filing timeline & late-filing charges", "Imports", "BE to be filed before end of day preceding arrival (advance filing regime, verify) – late filing charges per day.", "verify")
v.comp("lut_irrelevant_services", "Export of services documentation", "Forwarder billing overseas principal", "LUT for zero-rated export of services, FIRC/eFIRC for realisation; else IGST and refund.", "statutory")
v.comp("tds_foreign_line", "No TDS on freight to foreign shipping lines", "Payment of freight to non-resident shipping companies/agents", "Covered by s.172 regime; CBDT Circular 723/1995 (verify 2025-Act equivalent).", "verify")
v.comp("e_invoice", "E-invoice (IRN)", "Line/forwarder/CHA/CFS with AATO > ₹5 cr", "Report B2B invoices to IRP; 30-day limit for AATO ≥ ₹10 cr.", "statutory")
v.comp("eway_bill_port", "E-way bill for port/CFS movements", "Road movement of export goods to port or imports from CFS", "Export: from factory to port; imports: BE no. in EWB; transit to ICD under customs bond (verify exemptions for customs-sealed containers).", "verify")

v.rule("container_check_digit", "container_no passes ISO 6346 check digit", "error")
v.rule("lcl_wm", "wm = max(1, max(cbm, kg/1000)); freight = wm × rate (± 0.01 FC)", "error")
v.rule("fcl_freight", "freight_fc = Σ containers(type) × rate(type)", "error")
v.rule("caf_pct", "CAF = freight × caf_pct/100", "warn")
v.rule("inr_conversion", "amount_inr = amount_fc × ROE (± ₹1 per line)", "error")
v.rule("roe_deviation", "ROE within +1.5% of CBIC customs rate (goods) / RBI reference (services) for invoice date", "warn")
v.rule("detention_arith", "detention = Σ_slab (days_in_slab × rate) × containers; days = empty_return − gate_out (+1 if inclusive) − free_days ≥ 0", "error")
v.rule("gst_split", "Freight & freight surcharges at 5%; THC/DO/BL/CFS/agency at 18%; reimbursements 0% and outside taxable value", "error")
v.rule("pos_export_freight", "Export transport between Indian parties → IGST regardless of states", "error")
v.rule("pure_agent_proof", "Every reimbursement line has third-party invoice ref in client's name", "warn")
v.rule("vgm_vs_max_gross", "VGM ≤ container max gross (e.g. 20GP ~30,480 kg, 40HC ~30,480–32,500 kg)", "warn")
v.rule("bl_matches_containers", "Containers on invoice ⊆ containers on BL; types consistent", "warn")
v.rule("tds_foreign_line_nil", "No TDS deducted on freight paid to foreign line; TDS on resident forwarder services only on taxable value excl. GST", "info")
v.rule("ihc_rate", "IHC GST rate consistent with supplier's declared treatment (5% vs 18%) across invoices", "info")

data["validation_rules"] = v.rules
data["compliance"] = v.comps

data["example_invoices"] = [
 {"title": "Export FCL – Mumbai forwarder (principal) to Ludhiana exporter, 2×40HC Nhava Sheva → Hamburg, CIF", "scale": "scale.medium", "state": "state.MH",
  "header": {"invoice_no": "MUM/EXP/26-27/1182", "date": "2026-12-04", "supplier_state": "MH", "recipient": "Ludhiana hosiery exporter (GSTIN 03…)", "bl_no": "NVO/NSA/HAM/2612/045 (HBL); MBL HLCU…", "pol": "INNSA", "pod": "DEHAM", "incoterm": "CIF", "freight_terms": "prepaid", "roe": 84.50, "customs_export_rate_reference": 83.95, "containers": "HLXU1234561, HLXU7654324 (40HC)"},
  "lines": [
   {"charge": c("ocean_freight_fcl"), "qty": 2, "rate_fc": "USD 1,450", "amount_fc": 2900, "amount_inr": 245050, "gst_pct": 5},
   {"charge": c("baf"), "qty": 2, "rate_fc": "USD 150", "amount_fc": 300, "amount_inr": 25350, "gst_pct": 5},
   {"charge": c("ets_surcharge"), "qty": 2, "rate_fc": "USD 45", "amount_fc": 90, "amount_inr": 7605, "gst_pct": 5},
   {"charge": c("thc_origin"), "qty": 2, "rate": 16500, "amount_inr": 33000, "gst_pct": 18},
   {"charge": c("bl_fee"), "amount_inr": 4500, "gst_pct": 18},
   {"charge": c("seal_fee"), "qty": 2, "rate": 600, "amount_inr": 1200, "gst_pct": 18},
   {"charge": c("vgm_charge"), "qty": 2, "rate": 300, "amount_inr": 600, "gst_pct": 18},
   {"charge": c("forwarder_handling"), "amount_inr": 2500, "gst_pct": 18}],
  "totals": {"freight_group_usd": 3290, "freight_group_inr": 278005, "igst_5": 13900.25, "services_group_inr": 41800, "igst_18": 7524, "round_off": -0.25, "invoice_total": 341229, "tds_194c_2pct_by_exporter": 6396, "net_receivable": 334833},
  "notes": "Export transport between Indian parties → POS destination outside India → IGST on freight even though THC is a domestic supporting service (POS = recipient PB ≠ MH → IGST anyway). At customs rate 83.95 the freight group would be ₹2,76,195.50 – ROE uplift ₹1,809.50 (0.65%, within tolerance). IHC from ICD Ludhiana billed separately by CTO (see rail vertical)."},
 {"title": "Import LCL – Chennai NVOCC destination invoice to small importer, 3.2 CBM / 850 kg ex Shenzhen, FOB (freight collect)", "scale": "scale.small", "state": "state.TN",
  "header": {"invoice_no": "MAA/IMP/1906", "date": "2026-11-21", "hbl_no": "CNSZX/MAA/26/0912", "igm_line": "IGM 2345678 line 41 sub-line 3", "recipient": "Chennai hardware importer (GSTIN 33…)", "roe": 85.10, "wm": 3.2},
  "lines": [
   {"charge": c("ocean_freight_lcl"), "desc": "USD 35/W/M × 3.2 W/M (freight collect)", "amount_fc": 112, "amount_inr": 9531.20, "gst": "not charged – import freight (verify current position)"},
   {"charge": c("do_fee"), "amount_inr": 3500, "gst_pct": 18},
   {"charge": c("thc_destination"), "desc": "₹750/W/M × 3.2", "amount_inr": 2400, "gst_pct": 18},
   {"charge": c("bl_fee"), "desc": "Import documentation", "amount_inr": 1500, "gst_pct": 18},
   {"charge": c("pure_agent_reimbursement"), "desc": "CFS charges at actuals – CFS invoice in importer's name", "amount_inr": 6840}],
  "totals": {"taxable_18": 7400, "cgst_9": 666, "sgst_9": 666, "non_taxed_freight": 9531.20, "reimbursement": 6840, "round_off": -0.20, "invoice_total": 25103},
  "notes": "Intra-state (TN supplier, TN registered recipient) → CGST+SGST on services. Freight-collect GST treatment flagged for verification. LCL W/M = max(3.2 CBM, 0.85 t) = 3.2."},
 {"title": "CHA bill – Mundra clearance of PVC resin for Ahmedabad importer (agency + reimbursements)", "scale": "scale.micro", "state": "state.GJ",
  "header": {"invoice_no": "CHA/26-27/0377", "date": "2026-12-09", "be_no": "1234567 dt 2026-12-06, INMUN1", "cha_licence": "CB licence (Kandla)", "recipient": "Ahmedabad PVC pipe maker (GSTIN 24…)"},
  "lines": [
   {"charge": c("cha_agency_fee"), "amount_inr": 3500, "gst_pct": 18},
   {"charge": c("edi_filing"), "amount_inr": 750, "gst_pct": 18},
   {"charge": c("duty_facilitation_fee"), "amount_inr": 500, "gst_pct": 18},
   {"charge": c("duty_reimbursement"), "desc": "BCD+SWS+IGST per ICEGATE challan", "amount_inr": 482560},
   {"charge": c("pure_agent_reimbursement"), "desc": "CFS invoice (importer's name)", "amount_inr": 18420},
   {"charge": c("pure_agent_reimbursement"), "desc": "Line DO & THC invoice (importer's name, incl. line's GST)", "amount_inr": 9440}],
  "totals": {"taxable_18": 4750, "cgst_9": 427.50, "sgst_9": 427.50, "reimbursements": 510420, "invoice_total": 516025, "tds_194c_2pct_on_fees": 95, "net_payable": 515930},
  "notes": "Only ₹4,750 is the CHA's supply; IGST on imports in the duty challan is the importer's ITC (via BE), not via this invoice. Whether TDS applies on reimbursements – verify (common practice: TDS only on fee when bills support reimbursements)."},
 {"title": "Sub-agent kacha bill – Tuticorin coir pith exporter, 1×40HC (unregistered)", "scale": "scale.nano", "state": "state.TN",
  "header": {"document": "handwritten bill on letterhead, no GSTIN", "exporter": "small coir pith unit, Pollachi", "container": "1×40HC", "port": "VOC Tuticorin (INTUT1)"},
  "lines": [
   {"charge": c("pure_agent_reimbursement"), "desc": "Line charges (THC+BL+seal) – receipts attached", "amount_inr": 21960},
   {"charge": c("cfs_handling"), "desc": "CFS stuffing & handling – receipt attached", "amount_inr": 7800},
   {"charge": c("fumigation"), "desc": "Fumigation (vendor receipt)", "amount_inr": 2200},
   {"charge": "chg.hamali_labour", "desc": "Labour / coolie", "amount_inr": 1500},
   {"charge": c("forwarder_handling"), "desc": "Our service charges", "amount_inr": 3000}],
  "totals": {"total": 36460, "gst": 0, "payment": "bank transfer / cash"},
  "notes": "Unregistered (turnover < ₹20 L) so no GST on service charge; line/CFS receipts themselves carry the providers' 18% GST in the exporter's name (exporter can claim ITC only if invoices are in its name/GSTIN). Sub-agent's own diary shows '₹1,000 office' (informal) – not billed and not to be normalised."},
 {"title": "Line detention invoice – import 1×20GP via ICD Tughlakabad, 23 days used vs 14 free", "scale": "scale.large", "state": "state.DL",
  "header": {"invoice_no": "DET/DEL/26/55821", "supplier": "line agent (GSTIN 27…, MH)", "recipient": "Delhi importer (GSTIN 07…)", "container": "MSKU1234565 (20GP)", "free_days": 14, "days_used": 23, "roe": 85.30},
  "lines": [
   {"charge": c("line_detention"), "slab": "days 15–21", "qty_days": 7, "rate_fc": "USD 20", "amount_fc": 140},
   {"charge": c("line_detention"), "slab": "days 22+", "qty_days": 2, "rate_fc": "USD 40", "amount_fc": 80}],
  "totals": {"amount_fc": 220, "taxable_inr": 18766, "igst_18": 3377.88, "round_off": 0.12, "invoice_total": 22144},
  "notes": "Inter-state (MH → DL recipient) → IGST. ICD ground rent is billed separately by the ICD operator (rail vertical). Container deposit of ₹20,000 adjusted on settlement."}
]

ver = write("ocean_shipping_freight_forwarding", data)
print("\n".join(ver))
