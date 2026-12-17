import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/generators/bed"))
from lib import *

v = V("air_freight_cargo")
c, f = v.c, v.f
AR = ["role.freight_forwarder", "role.transporter", "role.customs_broker", "role.service_provider"]
FTT = ("Transport of goods by air: domestic 18% (SAC 996531). Export (India → abroad) became taxable from 1 Oct 2022 when the exemption lapsed; between Indian supplier and Indian recipient POS = destination outside India (IGST Act sec 12(8) proviso) → IGST 18%. "
       "Import (abroad → customs station in India) is exempt (value already in customs assessable value). Surcharges billed with the freight follow it.")
LTT = "Local ancillary service (handling, clearance, documentation) – 18%; POS = recipient location if registered (sec 12(2)) → usually CGST+SGST; may be pure agent only if rule 33 conditions met."

# ---------------- header fields
v.hf("mawb_no", "Master air waybill (MAWB) number", "code", req=True, en=["MAWB", "MAWB No", "master AWB", "air waybill no", "AWB"],
     val="11 digits: 3-digit IATA airline prefix + 8-digit serial; last serial digit = (first 7 serial digits) mod 7. E.g. 176-12345675, 098-87654324.", ex=["176-12345675", "098-87654324"])
v.hf("hawb_no", "House air waybill (HAWB) number", "code", en=["HAWB", "house AWB", "HAWB No", "house bill"], val="Forwarder-generated alphanumeric (6–20 chars), often prefixed with forwarder code/branch", ex=["BOMFRA26-0412", "DEL2611457"])
v.hf("carrier", "Airline / carrier (and IATA prefix)", "string", req=True, en=["carrier", "airline", "by first carrier", "operating carrier"], ex=["Emirates SkyCargo (176)", "Air India (098)"])
v.hf("flight_no_date", "Flight number / date", "string", en=["flight", "flight/date", "FLT", "requested flight"], ex=["EK 505 / 03 DEC"])
v.hf("airport_of_departure", "Airport of departure (IATA code)", "code", req=True, en=["AOD", "airport of departure", "origin", "from"], val="3-letter IATA code e.g. BOM DEL BLR MAA HYD CCU COK AMD", ex=["BOM"])
v.hf("airport_of_destination", "Airport of destination (IATA code)", "code", req=True, en=["AODest", "airport of destination", "destination", "to"], ex=["FRA"])
v.hf("routing", "Routing / transit points", "string", en=["routing", "via", "to/by"], ex=["BOM-DXB-FRA"])
v.hf("shipper", "Shipper name & address", "string", req=True, en=["shipper", "exporter", "consignor"])
v.hf("consignee", "Consignee name & address", "string", req=True, en=["consignee", "importer", "receiver"])
v.hf("notify_party", "Notify party / also notify", "string", en=["notify", "also notify", "notify party"])
v.hf("agent_iata_code", "Issuing carrier's agent & IATA/CASS code", "code", en=["agent IATA code", "IATA code", "CASS code", "agent"], val="IATA agent numeric code (7 digits + check, format varies – verify)")
v.hf("charges_code", "Charges code / payment", "enum", enum=["PP", "CC", "PX", "CX", "partial"], req=True, en=["PP", "prepaid", "CC", "collect", "WT/VAL PPD COLL", "other PPD COLL"],
     val="PP = prepaid at origin; CC = charges collect at destination (attracts CC fee)")
v.hf("currency", "Currency of AWB/invoice", "code", en=["currency", "curr", "CUR"], ex=["INR", "USD", "EUR"])
v.hf("declared_value_carriage", "Declared value for carriage", "string", en=["declared value for carriage", "DVC", "NVD"], val="NVD = no value declared → airline liability limited (Montreal Convention SDR/kg – verify current limit)")
v.hf("declared_value_customs", "Declared value for customs", "string", en=["declared value for customs", "NCV", "DVC customs"])
v.hf("handling_information", "Handling information / SHC", "string", en=["handling information", "SHC", "special handling", "SSR"], ex=["PIL CRT 15-25C", "DGR UN3481", "PER COL"])
v.hf("sb_be_no", "Shipping bill / bill of entry no & date", "code", en=["SB No", "shipping bill", "BE No", "bill of entry", "LEO date"], val="SB/BE numbers 7 digits + date; port code e.g. INBOM4 (air cargo Mumbai) – verify codes")
v.hf("incoterm", "Incoterm 2020", "enum", enum=["EXW", "FCA", "CPT", "CIP", "DAP", "DPU", "DDP", "FOB", "CFR", "CIF"], en=["incoterm", "terms of delivery", "FCA BOM", "EXW"])
v.hf("roe", "Rate of exchange applied", "number", en=["ROE", "ex rate", "exchange rate", "conversion rate"], val="Rule 34 CGST Rules: services → GAAP rate on date of time of supply; customs assessable value uses CBIC notified rate")
v.hf("igm_egm_no", "IGM / EGM number", "code", en=["IGM", "EGM", "import general manifest", "export general manifest"])
v.hf("terminal_operator", "Cargo terminal operator", "string", en=["terminal", "cargo terminal", "TSP", "custodian"], ex=["AAICLAS Chennai", "Mumbai air cargo terminal (MIAL)", "GMR Hyderabad Air Cargo"])
v.hf("free_time_expiry", "Free storage time expiry", "date", en=["free time", "free period till", "demurrage from"])
v.hf("forwarder_invoice_no", "Forwarder invoice number", "code", en=["invoice no", "bill no", "debit note no"], val="≤16 chars per FY; freight (IGST) and local charges (CGST/SGST) often on separate invoices")
v.hf("accounting_information", "Accounting information box", "string", en=["accounting information", "acctg info"], ex=["FREIGHT PREPAID", "FREIGHT COLLECT"])

# ---------------- line fields
v.lf("pieces", "No. of pieces (RCP)", "quantity", unit="unit.piece", req=True, en=["pieces", "RCP", "no of pcs", "pkgs"])
v.lf("gross_weight", "Gross weight", "quantity", unit="unit.kilogram", req=True, en=["gross weight", "G/W", "actual weight"])
v.lf("weight_unit", "kg / lb", "enum", enum=["K", "L"], en=["kg lb", "K/L"])
v.lf("rate_class", "Rate class", "enum", enum=["M", "N", "Q", "C", "R", "S", "U", "E", "X", "Y", "K"], req=True, en=["rate class", "RC"],
     val="M minimum; N normal (<45 kg); Q quantity (45/100/300/500/1000 breaks); C specific commodity; R class-rate reduction; S class-rate surcharge; U/E/X/Y ULD; K rate per kg (verify ULD codes)")
v.lf("commodity_item_no", "Commodity item no. (for C) / % (for R/S)", "code", en=["commodity item no", "CIN", "item no"])
v.lf("weight_break", "Weight break applied", "enum", enum=["MIN", "N", "Q45", "Q100", "Q300", "Q500", "Q1000"], en=["+45", "+100", "+300", "+500", "+1000", "slab"])
v.lf("dimensions", "Dimensions L×B×H (cm) × pieces", "string", en=["dims", "dimensions", "measurements"], ex=["8 × 80×60×60 cm"])
v.lf("volume_cbm", "Volume (CBM)", "quantity", unit="unit.cubic_metre", en=["CBM", "volume", "MC"])
v.lf("volumetric_weight", "Volumetric weight", "quantity", unit="unit.kilogram", en=["vol wt", "volume weight", "dimensional weight"], val="cm³/6000 (= CBM × 166.67)")
v.lf("chargeable_weight", "Chargeable weight", "quantity", unit="unit.kilogram", req=True, en=["chargeable weight", "C/W", "chg wt"], val="max(gross, volumetric) rounded up to next 0.5 kg; may be raised to next weight break if cheaper")
v.lf("rate_charge", "Rate / charge per kg", "money", req=True, en=["rate/charge", "rate", "tariff"])
v.lf("freight_total", "Total weight charge", "money", req=True, en=["total", "weight charge", "freight"])
v.lf("nature_quantity", "Nature & quantity of goods", "string", req=True, en=["nature and quantity of goods", "description", "commodity", "said to contain"])
v.lf("uld_type", "ULD type", "string", en=["ULD", "PMC", "AKE", "PAG", "pallet"], ex=["PMC", "AKE"])
v.lf("shc_line", "Special handling code", "string", en=["SHC"], ex=["PER", "PIL", "DGR", "AVI", "VAL", "HEA", "COL", "CRT", "ERT", "RCL", "ELI", "ELM"])
v.lf("temperature_range", "Temperature range", "string", en=["temp", "temperature", "2-8C", "15-25C"])
v.lf("other_charge_code", "Other charges code", "code", en=["other charges", "OC code"], val="2-letter code + C (due carrier) or A (due agent): AWC, MYC, SCC, FCC, RAC, PUA, CHA, CDA …")
v.lf("due_party", "Due agent / due carrier", "enum", enum=["A", "C"], en=["due agent", "due carrier"])
v.lf("pp_cc_line", "Prepaid / collect (line)", "enum", enum=["PP", "CC"], en=["prepaid", "collect"])
v.lf("amount_fc", "Amount in foreign currency", "money", en=["USD", "EUR", "amount FC"])
v.lf("roe_line", "ROE (line)", "number", en=["ROE", "ex rate"])
v.lf("amount_inr", "Amount in INR", "money", en=["INR", "amount ₹"])
v.lf("gst_rate_line", "GST rate / treatment (line)", "string", en=["GST", "tax", "IGST 18%", "exempt"])
v.lf("pure_agent_flag", "Pure-agent reimbursement flag", "boolean", en=["reimbursement", "at actuals", "pure agent", "on behalf"])

# ---------------- charges
v.ch("airline_freight", "Air freight – weight charge (N/Q weight breaks)", "base_value", "Chargeable weight × rate for the applicable weight break (N <45 kg, Q45, Q100, Q300, Q500, Q1000).",
     ["air freight", "weight charge", "freight", "A/F", "airfreight", "tariff freight", "net net rate"], ["air freight", "weight charge", "Q45", "Q100", "+45", "+100", "+300", "+500"],
     ["calc.chargeable_weight", "calc.tiered", "calc.minimum_charge"],
     "best = min over breaks b ≥ applicable of max(chargeable_kg, b_kg) × rate_b ; never below M",
     al={"hi_latn": ["hawai bhada", "air ka bhada", "hawai jahaz bhada"], "ta_latn": ["vimana sarakku kattanam"]},
     rx=["(?i)\\bQ\\s?(45|100|300|500|1000)\\b", "(?i)\\+\\s?(45|100|300|500|1000)\\s*kg", "(?i)air\\s*freight"], co=[f("chargeable_weight"), f("rate_class")], basis=f("chargeable_weight"),
     rng={"INR_per_kg_export_Europe": [120, 320], "USD_per_kg_export_US": [2.5, 6], "INR_per_kg_domestic": [25, 90]}, gst="own_rate", rate=18, sac="996531", itc="available", tnotes=FTT, conf="verify",
     roles=AR, ledger="Freight Income (forwarder) / Freight Outward (exporter)", side="cr", printed=["Weight charge", "Air freight", "A/F"],
     edges=["Weight-break check: 290 kg × Q100 rate may exceed 300 kg × Q300 rate – charge at 300 kg.", "Net-net forwarder rates differ from published TACT rates; AWB may show 'AS AGREED'."])
v.ch("minimum_charge_m", "Minimum charge (rate class M)", "charge", "Airline minimum per AWB for the route when weight charge is lower.", ["minimum", "M", "min charge", "MIN"],
     ["minimum", "MIN", " M "], ["calc.minimum_charge"], "max(M_amount, weight_charge)", rx=["(?i)\\bmin(imum)?\\b"], rng={"INR_domestic": [800, 2000], "USD_international": [50, 150]},
     gst="follows_principal", rate=18, tnotes=FTT, conf="verify", roles=AR)
v.ch("specific_commodity_rate", "Specific commodity rate (C)", "base_value", "Lower rate for a commodity item number on a route (e.g. perishables, garments) with a minimum weight.",
     ["SCR", "specific commodity rate", "commodity rate", "C rate"], ["SCR", "commodity rate", "C"], ["calc.per_weight", "calc.minimum_charge"], "max(kg, scr_min_kg) × scr_rate",
     rx=["(?i)\\bscr\\b", "(?i)specific\\s*commodity"], co=[f("commodity_item_no")], gst="follows_principal", rate=18, tnotes=FTT, conf="common_practice", roles=AR)
v.ch("class_rate_rs", "Class rate reduction / surcharge (R/S)", "adjustment", "Percent of normal rate for classes (newspapers/books R; live animals, valuables, human remains S).",
     ["class rate", "R", "S", "% of N"], ["class rate", "% of normal"], ["calc.percent_of_base"], "N_rate × class_pct/100 × chargeable_kg", gst="follows_principal", rate=18, tnotes=FTT, conf="common_practice", roles=AR)
v.ch("uld_rate", "ULD / pivot weight charge (U/E)", "base_value", "Bulk unitised rate per ULD up to pivot weight plus over-pivot rate per kg.", ["ULD rate", "pivot weight", "BUC", "per pallet", "PMC rate"],
     ["ULD", "pivot", "PMC", "AKE", "BUC"], ["calc.per_unit", "calc.per_weight"], "uld_basic_charge + max(0, kg − pivot_kg) × over_pivot_rate", gst="follows_principal", rate=18, tnotes=FTT, conf="verify", roles=AR)
v.ch("fuel_surcharge_my", "Fuel surcharge (MY / MYC)", "charge", "Per-kg fuel surcharge, normally on chargeable weight (some carriers on gross).",
     ["fuel surcharge", "FSC", "MY", "MYC", "fuel"], ["FSC", "MYC", "fuel surcharge", "MY"], ["calc.per_weight"], "chargeable_kg × fsc_per_kg",
     al={"hi_latn": ["fuel charge"]}, rx=["(?i)\\bMY[CA]?\\b", "(?i)\\bf\\.?s\\.?c\\b", "(?i)fuel\\s*sur"], basis=f("chargeable_weight"), rng={"INR_per_kg_international": [40, 140], "INR_per_kg_domestic": [10, 30]},
     gst="follows_principal", rate=18, tnotes=FTT, conf="verify", roles=AR)
v.ch("security_surcharge_sc", "Security surcharge (SC / SCC)", "charge", "Per-kg airline security surcharge (chargeable or gross weight).", ["security surcharge", "SSC", "SCC", "war risk/security"],
     ["SSC", "SCC", "security surcharge"], ["calc.per_weight"], "chargeable_kg × ssc_per_kg", rx=["(?i)\\bSC[CA]\\b", "(?i)\\bs\\.?s\\.?c\\b"], rng={"INR_per_kg": [3, 20]},
     gst="follows_principal", rate=18, tnotes=FTT, conf="verify", roles=AR)
v.ch("xray_screening", "X-ray / security screening charge", "charge", "Screening of cargo (by airline, terminal or BCAS regulated agent) per kg with minimum.", ["X-ray", "xray", "screening charges", "XRY", "ETD screening"],
     ["x-ray", "xray", "screening", "XDC", "XRC"], ["calc.per_weight", "calc.minimum_charge"], "max(min, gross_kg × rate_per_kg)", rx=["(?i)x[- ]?ray", "(?i)screening"],
     rng={"INR_per_kg": [1, 6], "INR_min": [150, 500]}, gst="follows_principal", rate=18, tnotes="With freight → freight treatment; billed separately by terminal/RA → 18% local. Other-charge code used varies by carrier (verify).", conf="verify", roles=AR)
v.ch("awb_fee", "AWB fee (AWC) / e-AWB fee", "charge", "Per-AWB documentation fee due carrier; forwarders add own HAWB fee.", ["AWB fee", "AWC", "airway bill fee", "AWB charges", "e-AWB"],
     ["AWB fee", "AWC", "AWA", "airway bill fee"], ["calc.flat"], "flat per AWB", rx=["(?i)\\bAW[CA]\\b", "(?i)a\\.?w\\.?b\\.?\\s*(fee|chg|charges?)"], rng={"INR": [150, 2000]},
     gst="follows_principal", rate=18, tnotes=FTT, conf="common_practice", roles=AR)
v.ch("hawb_doc_fee", "HAWB / documentation fee (forwarder)", "charge", "Forwarder's documentation/handling fee per house bill.", ["HAWB fee", "documentation", "doc fee", "handling fee", "DO fee origin"],
     ["HAWB", "documentation", "doc charges", "handling"], ["calc.flat"], "flat per HAWB", rx=["(?i)h\\.?a\\.?w\\.?b\\.?\\s*(fee|chg)", "(?i)doc(umentation)?\\s*(fee|chg|charges?)"],
     gst="own_rate", rate=18, tnotes=LTT, conf="common_practice", roles=["role.freight_forwarder"])
v.ch("cc_fee", "Charges collect fee (FC / CC fee)", "charge", "Fee at destination on collect shipments – % of collect charges with minimum.", ["CC fee", "charges collect fee", "FCC", "collect fee", "disbursement on collect"],
     ["CC fee", "FCC", "collect fee"], ["calc.percent_of_base", "calc.minimum_charge"], "max(min_cc, collect_charges × cc_pct/100)", rx=["(?i)\\bFC[CA]\\b", "(?i)c\\.?c\\.?\\s*fee"],
     rng={"pct": [2, 5], "USD_min": [10, 30]}, gst="own_rate", rate=18, tnotes=LTT, conf="common_practice", roles=AR)
v.ch("dg_surcharge", "Dangerous goods surcharge (RA / RAC)", "charge", "Carrier DG acceptance fee per AWB (often with per-kg element); DGR shipments need Shipper's Declaration.",
     ["DG surcharge", "dangerous goods fee", "RAC", "DGR", "haz surcharge"], ["DGR", "RAC", "dangerous goods", "UN"], ["calc.flat", "calc.per_weight"], "flat_per_awb (+ kg × rate)",
     rx=["(?i)\\bRA[CA]\\b", "(?i)\\bdgr?\\b", "(?i)\\bUN\\s?\\d{4}\\b"], gst="follows_principal", rate=18, tnotes=FTT, conf="common_practice", roles=AR)
v.ch("dg_documentation", "DG declaration preparation / DG check fee", "charge", "Forwarder fee for preparing/ checking DG declaration and labels (IATA DGR-trained staff).", ["DG documentation", "DGD fee", "DG check"],
     ["DGD", "DG check", "dangerous goods declaration"], ["calc.flat"], "flat per AWB", gst="own_rate", rate=18, tnotes=LTT, roles=["role.freight_forwarder"])
v.ch("perishable_handling", "Perishable / pharma handling (PER/PIL/COL)", "charge", "Special handling for perishables (fruit, vegetables, flowers, fish) and pharma at terminals – cool chain, priority build-up.",
     ["perishable handling", "PER", "PIL", "pharma handling", "cool chain", "COL"], ["perishable", "PER", "PIL", "pharma", "COL", "2-8"], ["calc.per_weight", "calc.minimum_charge"],
     "max(min, kg × rate)", rx=["(?i)\\b(PER|PIL|COL|CRT|ERT)\\b"], gst="follows_principal", rate=18, tnotes="Terminal charges for perishables may carry separate exemptions only where agricultural produce handling is exempt (verify for terminal cool-room services).", conf="verify", roles=AR)
v.ch("active_container_rental", "Active temperature-controlled container rental", "charge", "Rental of active containers (e.g. RKN/RAP-type) per unit per lease period, plus dry ice/battery recharge.",
     ["active container", "Envirotainer", "RKN", "RAP", "container lease", "temp-controlled unit"], ["RKN", "RAP", "active container", "lease"], ["calc.per_container", "calc.per_time"],
     "units × rental_per_unit (+ extra days × rate)", gst="follows_principal", rate=18, tnotes="Billed with freight → follows transport (POS destination for exports); billed standalone → rental of equipment 18%.", conf="verify", roles=["role.freight_forwarder"])
v.ch("passive_packaging", "Passive thermal packaging / thermal blankets", "charge", "Thermal blankets, gel packs, insulated shippers.", ["thermal blanket", "passive packaging", "gel packs", "dry ice"],
     ["thermal blanket", "dry ice", "gel"], ["calc.per_piece", "calc.flat"], "units × price", gst="follows_principal", tnotes="Composite with forwarding service; sold separately = goods at goods rate.", conf="verify", roles=["role.freight_forwarder"])
v.ch("live_animals", "Live animals handling (AVI)", "charge", "Special handling and S-class rates for pets/livestock; vet certificates.", ["AVI", "live animals", "pet shipping"], ["AVI", "live animal", "pet"],
     ["calc.flat", "calc.percent_of_base"], "AVI fee + S-class freight", rx=["(?i)\\bAVI\\b"], gst="follows_principal", rate=18, tnotes=FTT, conf="common_practice", roles=AR)
v.ch("valuable_cargo", "Valuable cargo surcharge (VAL)", "charge", "Surcharge for gold, jewellery, banknotes, high-value electronics; % of declared value or S-class rate; strongroom.",
     ["VAL", "valuable cargo", "valuables surcharge", "strongroom"], ["VAL", "valuable", "strong room"], ["calc.percent_of_base", "calc.per_weight"], "declared_value_carriage × pct | S-class rate",
     rx=["(?i)\\bVAL\\b"], gst="follows_principal", rate=18, tnotes=FTT, conf="common_practice", roles=AR)
v.ch("heavy_outsize", "Heavy / outsize piece surcharge (HEA/BIG)", "charge", "Per piece above ~150 kg or maindeck-only dimensions; special loading.", ["HEA", "heavy piece", "outsize", "BIG", "maindeck"],
     ["HEA", "heavy", "outsize", "BIG"], ["calc.per_piece", "calc.per_weight"], "pieces × rate | kg × rate", rx=["(?i)\\b(HEA|BIG)\\b"], gst="follows_principal", rate=18, tnotes=FTT, conf="common_practice", roles=AR)
v.ch("terminal_export_tsp", "Export terminal storage & processing (TSP) charges", "charge", "Cargo terminal export handling per kg (chargeable/gross per tariff) with minimum per AWB; separate tariffs for general, perishables, DG, valuables.",
     ["TSP", "terminal charges", "export handling", "cargo terminal charges", "AAICLAS charges", "terminal handling"], ["TSP", "terminal", "AAICLAS", "export handling"],
     ["calc.per_weight", "calc.minimum_charge"], "max(min_per_awb, kg × tsp_rate)", rx=["(?i)\\bt\\.?s\\.?p\\b", "(?i)terminal\\s*(storage|handling|charges?)"],
     rng={"INR_per_kg_export_general": [3, 10], "INR_min_per_AWB": [300, 1500]}, gst="own_rate", rate=18, sac="996719",
     tnotes="Terminal operator charges 18% to the party named on its invoice; forwarder recovering it at actuals is pure agent only if the terminal invoice is in the client's name.", conf="verify", roles=AR)
v.ch("terminal_import_tsp", "Import terminal storage & processing (TSP) charges", "charge", "Import handling per kg with minimum; free-time storage then demurrage.", ["import TSP", "import handling", "terminal charges import", "ICH"],
     ["import handling", "TSP", "terminal"], ["calc.per_weight", "calc.minimum_charge"], "max(min, chargeable_kg × rate)", rng={"INR_per_kg_import": [6, 20]}, gst="own_rate", rate=18, sac="996719",
     tnotes="Same as export TSP.", conf="verify", roles=AR)
v.ch("airport_demurrage", "Airport cargo terminal demurrage / storage", "charge", "Storage after free time (import commonly ~48–72 hours excluding holidays – verify per terminal), per kg per day with slab escalation.",
     ["demurrage", "storage", "ground rent", "warehouse charges", "SR", "SRC"], ["demurrage", "storage", "SRC", "SRA"], ["calc.per_time", "calc.per_weight", "calc.tiered"],
     "Σ_days_after_free (kg × rate_slab(day))", al={"hi_latn": ["demurage", "damrej", "godown kiraya"]}, rx=["(?i)demurr?age", "(?i)\\bS[OR][CA]\\b"],
     gst="own_rate", rate=18, sac="996719", tnotes="18%; demurrage waivers via custodian/customs certificate for detention by authorities.", conf="verify", roles=AR)
v.ch("cold_room_storage", "Cold room / cool chain storage at terminal", "charge", "Temperature-controlled storage per kg per day/hour at terminal pharma/perishable centres.", ["cold room", "cool room", "cold storage", "pharma zone storage"],
     ["cold room", "cool room", "2-8"], ["calc.per_time", "calc.per_weight"], "kg × hours/days × rate", gst="own_rate", rate=18, tnotes="Storage of agricultural produce may be exempt (verify for fresh produce at terminals).", conf="verify", roles=AR)
v.ch("delivery_order_fee", "Delivery order (DO) charges", "charge", "Fee by airline/consol agent for issuing DO to the consignee/CHA for import release.", ["DO charges", "delivery order", "DO fee", "release order"],
     ["DO", "delivery order"], ["calc.flat"], "flat per HAWB/MAWB", rx=["(?i)\\bd\\.?o\\.?\\s*(chg|charges?|fee)", "(?i)delivery\\s*order"], rng={"INR": [1000, 6000]},
     gst="own_rate", rate=18, tnotes=LTT, conf="common_practice", roles=AR)
v.ch("pickup_trucking", "Pickup / trucking to airport (PU)", "charge", "Road leg from shipper to airport terminal (or terminal to consignee).", ["pickup", "PU", "PUA", "cartage", "trucking", "local transport"],
     ["pickup", "PUA", "trucking", "cartage"], ["calc.per_trip", "calc.per_weight"], "per trip by vehicle | kg × rate", rx=["(?i)\\bPU[CA]\\b"],
     gst="follows_principal", tnotes="Forwarder's integrated road leg → part of forwarding service 18% (or within export freight); separately invoiced by GTA → GTA rules.", conf="verify", roles=AR)
v.ch("origin_clearance_handling", "Clearance & handling – origin (CH)", "charge", "Origin forwarder handling, carting, tallying, labelling at terminal.", ["origin handling", "CHA", "clearance and handling origin", "carting"],
     ["origin handling", "CHA", "carting"], ["calc.flat", "calc.per_weight"], "flat + kg × rate", gst="own_rate", rate=18, tnotes=LTT, conf="verify", roles=AR)
v.ch("destination_clearance_handling", "Clearance & handling – destination (CD)", "charge", "Destination agent handling/clearance (shown on collect AWBs or billed by destination agent).", ["destination handling", "CDA", "clearance and handling destination", "DTHC"],
     ["destination handling", "CDA"], ["calc.flat", "calc.per_weight"], "flat + kg × rate", gst="own_rate", rate=18, tnotes="If performed abroad and billed in foreign currency to Indian importer → import of service (RCM) where applicable (verify).", conf="verify", roles=AR)
v.ch("customs_brokerage", "Customs clearance / CHA agency fee", "charge", "Customs broker's fee for filing SB/BE, examination attendance, LEO/OOC.", ["agency charges", "CHA charges", "customs clearance", "clearing charges", "brokerage"],
     ["agency", "CHA", "clearance", "clearing"], ["calc.flat", "calc.percent_of_base"], "flat per SB/BE (+ % of CIF for imports)", al={"hi_latn": ["clearing charge", "CHA kharcha"]},
     rx=["(?i)c\\.?h\\.?a\\.?\\s*(fee|chg|charges?)", "(?i)customs\\s*clearance"], rng={"INR_per_SB": [1500, 6000]}, gst="own_rate", rate=18, sac="996712", tnotes=LTT, conf="statutory", roles=["role.customs_broker"])
v.ch("edi_filing", "EDI / ICEGATE filing charges", "charge", "Electronic filing of shipping bill/bill of entry through service centre or own ICEGATE.", ["EDI charges", "filing charges", "ICEGATE", "SB filing", "BE filing"],
     ["EDI", "filing", "ICEGATE"], ["calc.flat"], "flat per document", rx=["(?i)\\bedi\\b"], rng={"INR": [300, 1500]}, gst="own_rate", rate=18, tnotes=LTT, roles=["role.customs_broker", "role.freight_forwarder"])
v.ch("customs_examination", "Customs examination / opening & re-packing", "charge", "Labour and terminal charges for customs examination, opening, re-packing.", ["examination charges", "opening charges", "repacking", "exam charges"],
     ["examination", "opening", "repacking"], ["calc.flat", "calc.per_piece"], "flat or per package", gst="own_rate", rate=18, tnotes=LTT, roles=AR)
v.ch("customs_overtime_fee", "Customs overtime / merchant overtime (MOT) fee", "reimbursement", "Fee payable to Customs for services outside working hours, recovered at actuals.", ["MOT", "overtime fee", "customs OT", "merchant overtime"],
     ["MOT", "overtime"], ["calc.actuals"], "as per Customs (Fees for Rendering Services by Customs Officers) regulations – actuals", gst="not_applicable", inval=False,
     tnotes="Government fee – pure-agent reimbursement (verify current applicability).", conf="verify", roles=["role.customs_broker"])
v.ch("packing_crating", "Packing / crating / palletisation (PK)", "charge", "Export-worthy packing, ISPM-15 wooden crates, pallets, shrink wrap, strapping.", ["packing", "crating", "palletisation", "shrink wrap", "strapping", "PK"],
     ["packing", "crating", "pallet", "shrink"], ["calc.per_piece", "calc.per_volume"], "pieces × rate | cbm × rate", al={"hi_latn": ["packing kharcha", "lakdi ki peti"]}, gst="own_rate", rate=18, tnotes="Packing service 18%; goods (pallets/crates) sold at their rate – verify.", conf="verify", roles=["role.freight_forwarder"])
v.ch("labelling_marking", "Labelling / marking", "charge", "Shipping marks, DG/orientation labels, HAWB labels.", ["labelling", "marking", "labels"], ["label", "marking"], ["calc.per_piece"], "pieces × rate", gst="own_rate", rate=18, tnotes=LTT, roles=["role.freight_forwarder"])
v.ch("uld_buildup", "ULD build-up / breakdown charges", "charge", "Forwarder-built ULDs (BUP) at terminal – build-up and breakdown fees.", ["build up", "BUP", "breakdown", "ULD handling", "UH"],
     ["BUP", "build up", "UHC"], ["calc.per_unit"], "ulds × rate", rx=["(?i)\\bBUP\\b", "(?i)\\bUH[CA]\\b"], gst="follows_principal", rate=18, tnotes=FTT, conf="verify", roles=AR)
v.ch("cargo_insurance", "Cargo insurance (IN)", "reimbursement", "Marine cargo (air) insurance arranged by forwarder – premium % of CIF+10%.", ["insurance", "IN", "INA", "cargo insurance", "marine policy"],
     ["insurance", "INA", "premium"], ["calc.percent_of_base"], "(CIF × 110%) × premium_pct", rx=["(?i)\\bIN[CA]\\b", "(?i)insurance"], rng={"premium_pct": [0.05, 0.3]},
     gst="own_rate", rate=18, tnotes="Insurance premium 18% charged by insurer; forwarder recovering at actuals in client's name = pure agent; markup → its own 18% service.", conf="common_practice", roles=["role.freight_forwarder"])
v.ch("awb_amendment", "AWB / SB amendment or cancellation fee", "charge", "Correction of AWB, manifest, or shipping bill; cancellation after booking.", ["amendment fee", "correction charges", "cancellation", "no-show"],
     ["amendment", "correction", "cancellation", "no show"], ["calc.flat"], "flat per amendment", gst="own_rate", rate=18, tnotes=LTT, roles=AR)
v.ch("charter_freight", "Charter freight (lump sum)", "base_value", "Full/part aircraft charter for project/urgent cargo.", ["charter", "ACMI", "part charter", "freighter charter"], ["charter", "part charter"],
     ["calc.flat", "calc.per_trip"], "lump sum per flight (+ positioning)", gst="own_rate", rate=18, tnotes=FTT, conf="verify", roles=AR)
v.ch("consol_margin", "Consolidation / co-loading spread", "informational", "Difference between MAWB (airline) cost and HAWB selling rate – forwarder's margin, not a separate line.", ["consol", "co-loading", "margin", "buy-sell"],
     ["consol", "co-load", "co-loader"], ["calc.formula"], "Σ HAWB charges − MAWB cost", gst="not_applicable", inval=False,
     tnotes="Forwarder acting as principal pays GST on full HAWB value (not only margin); pure-agent treatment of airline freight is rarely valid when the forwarder issues its own HAWB.", conf="common_practice", roles=["role.freight_forwarder"])
v.ch("domestic_air_freight", "Domestic air cargo freight", "base_value", "Domestic AWB: per kg with minimum + FSC + security + X-ray; booked via airline cargo/GSA or agents.",
     ["domestic air freight", "domestic cargo", "air cargo charges", "airline cargo"], ["domestic", "air cargo", "per kg"], ["calc.chargeable_weight", "calc.minimum_charge"], "max(min, chargeable_kg × rate)",
     al={"hi_latn": ["hawai cargo", "flight se maal"]}, rng={"INR_per_kg": [25, 90]}, gst="own_rate", rate=18, sac="996531", tnotes="18%; POS registered recipient location, else origin airport state.", conf="statutory", roles=AR)
v.ch("domestic_terminal", "Domestic terminal charges (outbound/inbound)", "charge", "Domestic cargo terminal handling per kg with minimum (e.g. AAICLAS domestic).", ["domestic TSP", "domestic terminal", "dom handling"],
     ["domestic terminal", "TSP"], ["calc.per_weight", "calc.minimum_charge"], "max(min, kg × rate)", rng={"INR_per_kg": [1.5, 6]}, gst="own_rate", rate=18, sac="996719", conf="verify", roles=AR)
v.ch("ra_screening", "Regulated agent screening / known-consignor fee", "charge", "Screening and secure storage by BCAS-approved regulated agent before tender to airline.", ["RA screening", "regulated agent", "known consignor", "secure cargo"],
     ["regulated agent", "RA", "screening"], ["calc.per_weight", "calc.minimum_charge"], "max(min, kg × rate)", gst="own_rate", rate=18, tnotes=LTT, conf="verify", roles=["role.freight_forwarder"])
v.ch("duties_on_behalf", "Customs duty / IGST paid on behalf", "reimbursement", "Duty paid by forwarder/CHA from its ICEGATE account on importer's behalf.", ["duty", "customs duty", "duty paid", "IGST paid on behalf"],
     ["duty", "customs duty", "BCD", "IGST"], ["calc.actuals"], "as per bill of entry challan", gst="not_applicable", inval=False, tnotes="Pure agent (rule 33): excluded from forwarder's taxable value.", conf="statutory", roles=["role.customs_broker", "role.freight_forwarder"])
v.ch("disbursement_fee", "Disbursement / finance fee on duty advanced", "charge", "Fee (% of duty with minimum) for funding duty.", ["disbursement fee", "finance charges", "duty funding fee"], ["disbursement", "finance"],
     ["calc.percent_of_base", "calc.minimum_charge"], "max(min, duty × pct)", gst="own_rate", rate=18, tnotes=LTT, roles=AR)
v.ch("forwarder_storage", "Forwarder warehouse storage / consolidation handling", "charge", "Storage at forwarder's warehouse before tendering; consolidation handling per kg.", ["warehouse charges", "storage", "consolidation handling"],
     ["warehouse", "storage", "consol handling"], ["calc.per_time", "calc.per_weight"], "kg × days × rate", gst="own_rate", rate=18, sac="996729", roles=["role.freight_forwarder"])
v.ch("transit_charges", "Transit / transhipment charges (TR)", "charge", "Transit handling at hub airports.", ["transit", "transhipment", "TR"], ["transit", "transhipment"], ["calc.per_weight"], "kg × rate", gst="follows_principal", rate=18, tnotes=FTT, conf="verify", roles=AR)
v.ch("roe_difference", "Exchange-rate difference / ROE adjustment", "adjustment", "Difference between ROE used on invoice and bank/agreed rate; lines often bill USD at their own ROE.", ["exchange difference", "ROE difference", "currency adjustment", "CAF"],
     ["ROE", "exchange", "currency"], ["calc.formula"], "amount_fc × (roe_invoice − roe_agreed)", gst="follows_principal",
     tnotes="Taxable value in foreign currency converted per Rule 34 (services: GAAP rate on date of time of supply); ROE markup is part of consideration.", conf="statutory", roles=AR)
v.ch("agent_commission_incentive", "Airline commission / incentive to agent", "adjustment", "IATA agent commission (legacy) or volume incentives from airlines – reduces agent's net cost.", ["commission", "incentive", "PLB", "volume incentive"],
     ["commission", "incentive"], ["calc.percent_of_base"], "freight × pct", gst="own_rate", rate=18, inval=False, tnotes="Incentive received by agent from airline is the agent's supply to the airline (18%) – verify.", conf="verify", roles=["role.freight_forwarder"])
v.ch("gst_air", "GST on air freight & forwarding (18%)", "tax", "IGST 18% on export/domestic freight; CGST+SGST on local charges; import freight exempt.", ["IGST", "CGST", "SGST", "GST 18%"], ["IGST", "CGST", "SGST"],
     ["calc.percent_of_subtotal"], "taxable × 18/100 by line POS", gst="own_rate", rate=18, inval=False, sac="996531", tnotes=FTT, conf="verify", roles=AR)
v.ch("tds_194c", "TDS on freight/forwarding (194C / 2025 Act s.393)", "tax_withholding", "1%/2% on resident forwarder/agent bills excluding GST & pure-agent items; foreign airlines' freight not subject to TDS (s.172 regime).",
     ["TDS", "194C"], ["TDS", "194C"], ["calc.percent_of_subtotal"], "taxable_value × (1|2)/100", gst="not_applicable", inval=False,
     tnotes="it_1961: 194C; 194J may be applied by some on CHA fees (verify); non-resident airlines taxed under s.172/44BBA with no TDS per CBDT Circular 723/1995; it_2025 equivalents – verify section numbers.", conf="verify", roles=AR)

data = {
 "id": "vert.air_freight_cargo",
 "name": "Air freight and air cargo – export/import forwarding, airlines/GSAs, terminals, domestic air cargo",
 "sector": "services",
 "summary": "Billing for goods moved by air: airline MAWB and forwarder HAWB freight priced on chargeable weight (max of gross and L×B×H/6000, rounded to 0.5 kg) under IATA rate classes (M, N, Q45…Q1000, C, R/S, ULD), plus per-kg fuel and security surcharges, X-ray, AWB fee and coded 'Other Charges' (due carrier / due agent); cargo-terminal TSP and demurrage; DO, CC fee, customs brokerage and EDI; special cargo (DG, perishables, pharma active containers, valuables, live animals). GST: domestic and export freight 18% (export exemption lapsed 1 Oct 2022; POS destination for Indian parties → IGST), import freight up to the Indian customs station exempt; local charges 18% at recipient POS; pure-agent recovery of terminal/duty costs. Freight is often in USD (Rule 34 conversion).",
 "subsegments": [
  {"id": "vert.air_freight_cargo.export_forwarding", "name": "Export air forwarding (IATA agent / consolidator)", "notes": "Books airline space, issues HAWBs under a MAWB, clears customs via CHA.",
   "billing_specifics": ["Freight + MYC + SCC + X-ray + AWB fee on chargeable weight", "Two invoices common: transport (IGST, POS destination) and local charges (CGST+SGST)", "TSP recovered at actuals when terminal invoices are in exporter's name", "Prepaid vs collect per incoterm"]},
  {"id": "vert.air_freight_cargo.import_forwarding", "name": "Import air forwarding & DO", "notes": "Destination agent for overseas forwarders; collect shipments.",
   "billing_specifics": ["Inbound freight (collect) exempt; CC fee, DO, handling, CHA taxable 18%", "Terminal import TSP + demurrage after free time", "Duty paid on behalf as pure agent"]},
  {"id": "vert.air_freight_cargo.airline_gsa", "name": "Airline cargo / GSA (general sales agent)", "notes": "Sells airline capacity to agents; CASS settlement.",
   "billing_specifics": ["MAWB charges: weight charge + due-carrier other charges", "CASS billing to IATA agents fortnightly", "Agent incentives/commission adjustments"]},
  {"id": "vert.air_freight_cargo.cargo_terminal", "name": "Airport cargo terminal operator (custodian)", "notes": "AAICLAS and private terminal operators at metro airports.",
   "billing_specifics": ["Published tariff per kg with minimum per AWB; export, import, transhipment, courier, perishables, DG, valuables", "Demurrage after free time on slab rates; waivers on customs orders", "18% GST; invoices in name of exporter/importer/CHA"]},
  {"id": "vert.air_freight_cargo.domestic_air_cargo", "name": "Domestic air cargo (airline/agents)", "notes": "Metro-to-metro, NE, A&N, Ladakh, perishables.",
   "billing_specifics": ["Per kg with minimum + FSC + SSC + X-ray + AWB fee; 18%", "POS: registered recipient location, else origin state", "Sub-agents sell 'all-in per kg' rates on cash receipts"]},
  {"id": "vert.air_freight_cargo.pharma_cold_chain", "name": "Pharma / perishables cold chain", "notes": "Hyderabad, Mumbai, Bengaluru, Ahmedabad pharma exports; Kerala/Punjab perishables to Gulf.",
   "billing_specifics": ["Active container rental per unit + dry ice; temperature logs", "PIL/PER/COL handling and cool-room storage", "Krishi UDAN-type support for perishables at notified airports (verify)"]},
  {"id": "vert.air_freight_cargo.special_cargo", "name": "DG, valuables, live animals, outsize/charter", "notes": "", "billing_specifics": ["DG fee per AWB + DGD preparation", "VAL % of declared value; strongroom", "AVI fees; charter lump sum"]},
  {"id": "vert.air_freight_cargo.express_via_air", "name": "Courier / e-commerce exports via air (CSB-IV/V)", "notes": "Express operators using courier terminals.",
   "billing_specifics": ["Courier slab tariffs (see vert.courier_express_parcel)", "CSB-V for commercial exports with benefits (value cap – verify)"]}
 ],
 "typical_roles": ["role.freight_forwarder", "role.customs_broker", "role.transporter", "role.service_provider", "role.exporter", "role.importer", "role.pure_agent", "role.commission_agent"],
 "typical_channels": ["chan.export", "chan.import", "chan.b2b_credit", "chan.b2b_cash"],
 "hsn_sac": [
  {"code": "9965", "description": "Goods transport services", "gst_rate_pct": 18, "notes": "Air transport of goods 18%.", "confidence": "statutory"},
  {"code": "996531", "description": "Air transport services of letters, parcels and other goods", "gst_rate_pct": 18, "notes": "Inbound international (to customs station in India) exempt; export taxable since 1 Oct 2022.", "confidence": "verify"},
  {"code": "996712", "description": "Customs house agency services", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
  {"code": "996713", "description": "Clearing and forwarding services", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
  {"code": "996719", "description": "Other cargo and baggage handling services (terminal TSP)", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
  {"code": "996729", "description": "Other storage and warehousing", "gst_rate_pct": 18, "notes": "Forwarder warehouse/demurrage", "confidence": "common_practice"},
  {"code": "996761", "description": "Airport operation services (excl. cargo handling)", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
  {"code": "996763", "description": "Other supporting services for air transport", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
  {"code": "996603", "description": "Rental services of aircraft with operator (charter)", "gst_rate_pct": 18, "notes": "Classification of cargo charters vs transport of goods – verify", "confidence": "verify"}
 ],
 "billing_models": ["bm.chargeable_weight", "bm.tariff_slab", "bm.weight_based", "bm.per_piece", "bm.contract_rate", "bm.cost_plus", "bm.commission", "bm.time_based", "bm.percentage_of_value"],
 "header_fields": v.hfields,
 "line_item_fields": v.lfields,
 "charge_elements": v.charges,
 "uses_universal_charges": ["chg.fuel_surcharge", "chg.surcharge", "chg.handling", "chg.packing_forwarding", "chg.insurance_transit", "chg.documentation_fee", "chg.demurrage", "chg.reimbursement_pure_agent", "chg.bank_charges", "chg.late_payment_interest", "chg.round_off", "chg.cgst", "chg.sgst", "chg.utgst", "chg.igst", "chg.tds_income_tax"],
 "computation_order": steps(
  ("Volume & volumetric weight", "cbm = Σ L×B×H/1,000,000 ; vol_kg = Σ L×B×H(cm)/6000 (= cbm × 166.67)", "volumetric_weight"),
  ("Chargeable weight", "ceil_0.5(max(gross_kg, vol_kg))", "chargeable_weight", "lb shipments: round to next 1 lb"),
  ("Rate class & weight break", "class = C if SCR applies & cheaper; else N/Q by weight; for each higher break b: alt = max(chargeable, b) × rate_b; choose min", "weight_charge"),
  ("Minimum", "weight_charge = max(weight_charge, M)", "weight_charge"),
  ("Class adjustments", "R/S: N_rate × pct; ULD: basic + over-pivot", "weight_charge"),
  ("Carrier surcharges", "MYC = chargeable × fsc_per_kg ; SCC = chargeable × ssc_per_kg ; X-ray = max(min, gross × rate) ; AWC flat ; RAC/DG ; VAL ; HEA", "due_carrier"),
  ("Agent charges", "HAWB/doc fee, pickup, packing, RA screening, DGD, insurance", "due_agent"),
  ("Collect handling", "CC fee = max(min, collect_total × pct) at destination", "cc_fee"),
  ("Terminal", "TSP = max(min_per_awb, kg × tariff); demurrage = Σ days beyond free × kg × slab_rate", "terminal"),
  ("Customs", "CHA fee + EDI + examination + MOT (actuals) + duty on behalf (actuals)", "customs"),
  ("Currency", "amount_inr = amount_fc × ROE (Rule 34: services – GAAP rate on time of supply)", "inr"),
  ("Classify lines for GST", "export/domestic transport (+ surcharges) → IGST 18% (export POS destination); import transport → exempt; local services → POS recipient (CGST+SGST/IGST); pure-agent → outside value", "tax_class"),
  ("Tax", "Σ taxable_by_class × 18%", "gst"),
  ("Invoice total", "taxable + gst + exempt + pure_agent ± round_off", "invoice_total"),
  ("Withholding", "TDS 194C on taxable value excluding GST & reimbursements (resident forwarders)", "tds")
 ),
 "documents": [
  {"doc": "doc.airway_bill_master", "when": "Airline contract of carriage (MAWB), 11-digit number, issued by airline/IATA agent", "mandatory": True},
  {"doc": "doc.airway_bill_house", "when": "Forwarder's HAWB to each shipper under a consol MAWB", "mandatory": False},
  {"doc": "doc.commercial_invoice", "when": "Exporter's invoice for customs and consignee", "mandatory": True},
  {"doc": "doc.export_invoice", "when": "GST export invoice (LUT or IGST) for the goods", "mandatory": True},
  {"doc": "doc.packing_list", "when": "Pieces, dims, weights – basis for volumetric weight", "mandatory": True},
  {"doc": "doc.shipping_bill", "when": "Export customs declaration (LEO before tendering)", "mandatory": True},
  {"doc": "doc.bill_of_entry", "when": "Import customs declaration", "mandatory": True},
  {"doc": "doc.delivery_order", "when": "Import release order from airline/consol agent", "mandatory": True},
  {"doc": "doc.certificate_of_origin", "when": "Preferential/required by buyer", "mandatory": False},
  {"doc": "doc.insurance_policy", "when": "Cargo insurance (CIP/CIF)", "mandatory": False},
  {"doc": "doc.tax_invoice", "when": "Forwarder/CHA/terminal invoices (often split: freight IGST vs local CGST/SGST)", "mandatory": True},
  {"doc": "doc.e_invoice_irn", "when": "Forwarders/terminals with AATO > ₹5 cr – B2B and export-of-service invoices", "mandatory": False},
  {"doc": "doc.debit_note", "when": "Post-shipment charges (demurrage, amendments)", "mandatory": False},
  {"doc": "doc.credit_note", "when": "Rate corrections, weight re-measurement", "mandatory": False},
  {"doc": "doc.pod", "when": "Delivery to consignee/terminal release", "mandatory": False},
  {"doc": "doc.letter_of_credit", "when": "LC-backed exports require AWB consigned to bank", "mandatory": False},
  {"doc": "doc.ebrc", "when": "Export realisation (exporter's side)", "mandatory": False},
  {"doc": "doc.courier_docket", "when": "Express/courier exports via air", "mandatory": False}
 ],
 "document_flows": [
  {"name": "Export air consol", "flow": ["doc.proforma_invoice", "doc.export_invoice", "doc.packing_list", "doc.shipping_bill", "doc.airway_bill_house", "doc.airway_bill_master", "doc.tax_invoice", "doc.ebrc"],
   "notes": "Booking → carting at terminal (TSP) → customs exam/LEO → MAWB/HAWB → flight → forwarder invoices."},
  {"name": "Import air (collect)", "flow": ["doc.airway_bill_master", "doc.airway_bill_house", "doc.delivery_order", "doc.bill_of_entry", "doc.tax_invoice", "doc.pod"],
   "notes": "IGM → DO against CC charges → BE & duty → terminal TSP/demurrage → out-of-charge → delivery."},
  {"name": "Domestic air cargo", "flow": ["doc.tax_invoice", "doc.e_way_bill", "doc.airway_bill_master", "doc.pod"], "notes": "E-way bill applies to goods moved by air too (Part B: AWB no. & date)."}
 ],
 "taxes": [
  {"tax": "tax.gst.igst", "when": "Export freight between Indian parties (POS destination); inter-state domestic air cargo/local charges", "notes": "18%"},
  {"tax": "tax.gst.cgst", "when": "Local charges / domestic air cargo where POS = supplier state", "notes": "9%"},
  {"tax": "tax.gst.sgst", "when": "Same", "notes": "9%"},
  {"tax": "tax.gst.utgst", "when": "Intra-UT (e.g. Chandigarh, Ladakh, A&N)", "notes": "9%"},
  {"tax": "tax.gst.rcm", "when": "Import of services from overseas agents (destination handling billed to Indian party) where applicable", "notes": "Verify case by case"},
  {"tax": "tax.it.tds", "when": "Resident forwarders/CHA/terminals", "notes": "it_1961: 194C (194J sometimes on CHA – verify); it_2025: s.393 Table (verify)"},
  {"tax": "tax.customs.bcd", "when": "Import duty (pure-agent recovery)", "notes": "Air freight included in assessable value (capped at 20% of FOB – verify)"},
  {"tax": "tax.customs.igst_import", "when": "Import IGST paid on BE", "notes": "Pure-agent recovery"},
  {"tax": "tax.customs.sws", "when": "Import social welfare surcharge", "notes": ""},
  {"tax": "tax.foreign.vat", "when": "Destination charges billed by foreign agents may include foreign VAT", "notes": ""}
 ],
 "compliance": v.comps,
 "scale_variations": {
  "scale.nano": "Sub-agent near an airport (often unregistered or composition-ineligible service provider) booking domestic cargo for traders – 'all-in ₹/kg' cash receipt, airline AWB issued by a registered GSA/agent; no volumetric checks until the terminal weighs; perishables (fish, flowers, vegetables) booked daily on cash.",
  "scale.micro": "Small IATA/non-IATA forwarder co-loading through consolidators; Excel/Tally invoices; CHA tie-up; buys MAWB space via co-loaders, issues HAWBs.",
  "scale.small": "Registered forwarder + CHA licence under CBLR 2018; forwarding software; separate freight (IGST) and local charge invoices; LUT for export-of-service billing to overseas agents.",
  "scale.medium": "Multi-city IATA agent with CASS, own consol MAWBs, pharma/perishable desks, e-AWB, ICEGATE direct filing; e-invoicing.",
  "scale.large": "National forwarder/3PL with ERP, rate engines, customer portals, multi-GSTIN, contract airline allocations, active container leasing.",
  "scale.enterprise_listed": "Listed logistics groups and airport/terminal operators: published tariffs, Ind-AS revenue (principal vs agent judgments), large pharma contracts, airline GSA businesses, automated CASS reconciliation."
 },
 "role_variations": {
  "role.freight_forwarder": "Principal on HAWB: GST on full HAWB value; pure agent only for items billed in client's name at actuals; may export services to overseas agents under LUT.",
  "role.customs_broker": "CBLR 2018 licence; agency fee 18%; duties/terminal charges as pure agent.",
  "role.transporter": "Airline/GSA: MAWB charges due carrier; foreign airlines bill in FC; domestic airlines issue tax invoices.",
  "role.exporter": "Chooses incoterm; pays prepaid freight (IGST 18% since Oct 2022, ITC available); terminal invoices in own name.",
  "role.importer": "Pays collect charges, DO, TSP, demurrage, duty; inbound freight exempt.",
  "role.pure_agent": "Recovers terminal/duty/MOT at actuals meeting rule 33 conditions.",
  "role.commission_agent": "Airline sales agent earning incentives/commission (18% on supply to airline – verify).",
  "role.service_provider": "Cargo terminal operator billing published TSP tariffs."
 },
 "state_variations": [
  sv("state.MH", "Mumbai CSIA – largest international air cargo gateway (terminal operated under MIAL); Pune limited international freighter ops; pharma/garment/engineering exports.", ["BOM", "TSP", "MIAL"]),
  sv("state.DL", "Delhi IGI – multiple cargo terminal operators (verify current operators); North India gateway incl. garments from NCR.", ["DEL"], "verify"),
  sv("state.KA", "Bengaluru KIA – electronics, perishables, pharma; private terminal operators (verify names).", ["BLR"], "verify"),
  sv("state.TS", "Hyderabad RGIA – GMR Hyderabad Air Cargo, major pharma export hub with temperature-controlled zone.", ["HYD", "pharma zone"]),
  sv("state.TN", "Chennai – AAICLAS-operated cargo complex; Coimbatore & Tiruchirappalli for Gulf perishables.", ["MAA", "AAICLAS"]),
  sv("state.WB", "Kolkata – AAICLAS; gateway for NE and Bangladesh/Bhutan transhipments.", ["CCU"]),
  sv("state.KL", "Kochi (CIAL), Thiruvananthapuram, Kozhikode – seafood, vegetables & fruits to Gulf in bellies.", ["COK", "TRV", "CCJ"]),
  sv("state.GJ", "Ahmedabad – pharma/diamonds/textiles; Surat limited cargo.", ["AMD"]),
  sv("state.PB", "Amritsar – perishables (kinnow, vegetables) to Gulf; Mohali/Chandigarh limited.", ["ATQ"]),
  sv("state.CH", "Chandigarh airport cargo – UT → CGST + UTGST on intra-UT local charges.", ["IXC", "UTGST"], "statutory"),
  sv("state.UP", "Lucknow/Varanasi cargo; Noida International (Jewar) airport cargo hub coming up (verify operational status).", ["LKO", "VNS"], "verify"),
  sv("state.AS", "Guwahati – NE air cargo gateway; perishables (pineapple, ginger) under Krishi UDAN type schemes (verify).", ["GAU", "Krishi UDAN"], "verify"),
  sv("state.MN", "Imphal – air cargo lifeline during road blockades; high demand-driven domestic rates.", ["IMF"]),
  sv("state.TR", "Agartala – domestic cargo; special category state.", ["IXA"]),
  sv("state.MZ", "Lengpui (Aizawl) – limited cargo.", []),
  sv("state.NL", "Dimapur – domestic cargo.", ["DMU"]),
  sv("state.AR", "Itanagar (Hollongi) – limited cargo.", []),
  sv("state.ML", "Shillong (Umroi) – limited; cargo via Guwahati.", []),
  sv("state.SK", "Pakyong limited; cargo via Bagdogra (WB).", ["IXB"]),
  sv("state.JK", "Srinagar – fruit/saffron/handicrafts outbound; winter road closures raise air demand.", ["SXR"]),
  sv("state.LA", "Leh – essential supplies by air; UT → CGST+UTGST; high rates & weight restrictions in summer heat.", ["IXL"]),
  sv("state.AN", "Port Blair – air cargo for perishables/medicines; UT → CGST+UTGST intra-UT; mainland-to-island POS rules matter.", ["IXZ"]),
  sv("state.LD", "Agatti – very limited cargo capacity.", []),
  sv("state.GA", "Goa – Dabolim and Mopa (Manohar International) airports; seafood/pharma limited.", []),
  sv("state.OD", "Bhubaneswar – domestic & limited international cargo.", ["BBI"]),
  sv("state.RJ", "Jaipur – gems/jewellery/handicraft exports; valuables handling.", ["JAI", "VAL"]),
  sv("state.MP", "Indore – cargo terminal with perishables/pharma exports (verify international freighter ops).", ["IDR"], "verify"),
  sv("state.BR", "Patna – domestic cargo; litchi season perishables (Muzaffarpur) via Patna/Darbhanga.", ["PAT"]),
  sv("state.AP", "Visakhapatnam, Vijayawada – seafood (shrimp) perishables.", ["VTZ"]),
  sv("state.CG", "Raipur – domestic.", []),
  sv("state.JH", "Ranchi – domestic.", []),
  sv("state.UK", "Dehradun – domestic limited.", []),
  sv("state.HR", "No major cargo airport; uses Delhi IGI.", []),
  sv("state.HP", "Negligible air cargo.", []),
  sv("state.PY", "Negligible air cargo; Chennai gateway.", []),
  sv("state.DH", "Uses Mumbai/Surat gateways.", [])
 ],
 "regional_terms": [
  rt("hawai bhada", "hi_latn", c("airline_freight")), rt("hawai cargo / flight se maal", "hi_latn", c("domestic_air_freight")),
  rt("MAWB", "en", "doc.airway_bill_master"), rt("HAWB", "en", "doc.airway_bill_house"), rt("DO", "en", c("delivery_order_fee")),
  rt("TSP", "en", c("terminal_export_tsp"), "terminal storage & processing"), rt("MYC", "en", c("fuel_surcharge_my")), rt("SCC", "en", c("security_surcharge_sc")),
  rt("AWC", "en", c("awb_fee")), rt("FCC / CC fee", "en", c("cc_fee")), rt("RAC", "en", c("dg_surcharge")), rt("demurage / damrej", "hi_latn", c("airport_demurrage")),
  rt("CHA charges / clearing charge", "hi_latn", c("customs_brokerage")), rt("co-loader", "en", c("consol_margin")), rt("PIL / PER", "en", c("perishable_handling")),
  rt("RKN", "en", c("active_container_rental")), rt("NVD", "en", f("declared_value_carriage"), "no value declared"), rt("AS AGREED", "en", f("rate_charge"), "rate suppressed on AWB")
 ],
 "detection_signals": {
  "strong": ["MAWB / HAWB number", "airport of departure/destination IATA codes", "chargeable weight + rate class", "MYC / SCC / AWC other charges", "Q45/Q100/+45 weight breaks", "TSP / terminal charges", "delivery order", "IGM/EGM", "SAC 996531"],
  "medium": ["volumetric /6000", "X-ray", "CC fee", "DGR / PIL / PER", "shipping bill / bill of entry", "ROE USD"],
  "weak": ["air", "cargo", "freight", "flight"],
  "hsn_prefixes": ["9965", "996531", "996712", "996713", "996719", "996761", "996763"],
  "units": ["unit.kilogram", "unit.cubic_metre", "unit.piece", "unit.pallet", "unit.day"],
  "regex": {
   "awb": "\\b(\\d{3})[- ]?(\\d{4})[ ]?(\\d{3})(\\d)\\b",
   "awb_compact": "\\b(\\d{3})[- ]?(\\d{8})\\b",
   "awb_check": "int(serial[:7]) % 7 == int(serial[7]); e.g. 176-12345675 (1234567 mod 7 = 5), 098-87654324 (8765432 mod 7 = 4)",
   "hawb": "(?i)\\bHAWB\\s*(?:no\\.?|#)?\\s*[:\\-]?\\s*([A-Z0-9][A-Z0-9\\-/]{5,19})",
   "iata_airport": "\\b(BOM|DEL|BLR|MAA|HYD|CCU|COK|AMD|TRV|CCJ|ATQ|GAU|IXZ|IXL|SXR|PNQ|JAI|LKO|GOI|GOX|BBI|IDR|PAT|VTZ|IXC|IMF|IXA|IXB|CJB|TRZ|NAG|[A-Z]{3})\\b",
   "other_charge_code": "\\b(AW|MY|SC|FC|RA|IN|PU|CH|CD|SO|SR|UH|XB|XD|CG|FE|TR|PK)(C|A)\\b",
   "weight_break": "(?i)\\b(Q\\s?(45|100|300|500|1000)|\\+\\s?(45|100|300|500|1000))\\b",
   "volumetric": "(?i)/\\s*6000|166\\.67\\s*kg"
  },
  "negative": ["bill of lading", "container", "TEU", "LR No", "vehicle no", "per MT", "consignment note GTA", "rake"]
 },
 "validation_rules": v.rules,
 "example_invoices": [],
 "edge_cases": [
  "Weight-break 'next break cheaper' rule: 280 kg at Q100 ₹210 = ₹58,800 vs 300 kg at Q300 ₹185 = ₹55,500 → bill 300 kg at Q300.",
  "Low-density cargo (garments, thermocol): volumetric 1.8× gross – shipper disputes; forwarder must show dims.",
  "AWB check digit fails (mod 7) → mis-keyed MAWB; reject before matching airline invoice.",
  "Export freight billed without GST citing the pre-Oct-2022 exemption – no longer valid; IGST 18% applies between Indian parties (verify).",
  "Indian forwarder billing a foreign agent (recipient abroad) for Indian-origin services – export of service under LUT possible after sec 13(9) omission (verify).",
  "Import freight shown on Indian forwarder's invoice: exempt only for transport up to the customs station; destination handling/DO taxable.",
  "Forwarder shows airline freight 'at actuals' as reimbursement while issuing own HAWB – pure-agent claim fails; GST on full value.",
  "TSP invoice in forwarder's name recovered from client: not pure agent (forwarder took ITC) – must charge GST on recovery.",
  "FSC/SSC computed on gross weight by one airline and chargeable by another – check contract before flagging.",
  "Demurrage free time excludes Sundays/holidays at some terminals – count working hours per tariff (verify).",
  "Collect shipment's CC fee percentage applied on total collect charges including MYC/SCC (not only weight charge).",
  "USD invoice converted at forwarder's ROE above bank rate – excess is taxable consideration; customs uses CBIC rate for assessable value.",
  "Customs valuation: air freight above 20% of FOB capped at 20% for assessable value (verify current proviso).",
  "Domestic air cargo to an unregistered buyer: POS = state where goods handed over (origin) → CGST+SGST at origin even for Port Blair or Leh deliveries.",
  "E-way bill still needed for domestic air movement > ₹50,000; Part B carries airway bill number and date."
 ],
 "related_verticals": ["vert.courier_express_parcel", "vert.ocean_shipping_freight_forwarding", "vert.import_export_trade", "vert.road_transport_gta", "vert.warehousing_cold_storage_3pl", "vert.pharma_medical_distribution", "vert.agri_mandi_apmc", "vert.jewellery_bullion"],
 "sources_to_verify": [
  "CBIC Notification 12/2017-CTR and IGST exemption notification – lapse of export air/sea freight exemption on 30 Sep 2022; inbound air freight exemption",
  "IGST Act sec 12(8) proviso and omission of sec 13(9) (Finance Act 2023, from 1 Oct 2023)",
  "Rule 33 (pure agent) and Rule 34 (exchange rate) of CGST Rules 2017",
  "Customs Valuation (Determination of Value of Imported Goods) Rules 2007 rule 10 – air freight 20% of FOB proviso",
  "IATA TACT rules – rate classes, weight breaks, chargeable weight rounding; IATA Other Charges codes (Resolution 600a-type list)",
  "Airport cargo terminal tariffs (AAICLAS, MIAL, Delhi, Bengaluru, GMR Hyderabad) – free time and demurrage slabs",
  "BCAS air cargo security programme – regulated agent / known consignor",
  "Customs Brokers Licensing Regulations 2018",
  "CBDT Circular 723/1995 (no TDS on freight to non-resident shipping/airlines) and Income-tax Act 2025 equivalents",
  "Customs (Fees for Rendering Services by Customs Officers) Regulations – overtime fees",
  "Courier Imports and Exports (Electronic Declaration and Processing) Regulations 2010 – CSB-V value cap",
  "Montreal Convention 1999 liability limit (SDR per kg) as revised"
 ]
}

v.comp("awb_issuance", "AWB issuance & e-AWB", "Every air shipment", "MAWB by airline/IATA agent with valid prefix & check digit; e-AWB under IATA e-freight resolutions; HAWB by forwarder.", "common_practice")
v.comp("bcas_security", "BCAS cargo security", "All outbound air cargo", "Screening by airline/terminal or BCAS regulated agent; known consignor programme.", "statutory")
v.comp("dgr", "IATA Dangerous Goods Regulations", "DG shipments", "Shipper's Declaration, trained staff, labels; carrier acceptance check.", "statutory")
v.comp("customs_export", "Export customs – shipping bill & LEO", "International exports", "SB via ICEGATE; LEO before loading; EGM by airline.", "statutory")
v.comp("customs_import", "Import customs – bill of entry", "International imports", "BE filed (advance/prior), duty payment, out-of-charge; IGM by airline.", "statutory")
v.comp("cblr", "Customs broker licence (CBLR 2018)", "Persons filing customs documents for others", "Licence, KYC of clients, obligations.", "statutory")
v.comp("gst_pos_export_freight", "POS & taxability of export freight", "Forwarder/airline billing Indian exporter", "POS destination outside India (sec 12(8) proviso) → IGST 18%; export exemption lapsed 30 Sep 2022 (verify continuing position).", "verify")
v.comp("lut_export_service", "LUT for export of services", "Forwarder billing overseas agents/recipients", "LUT (RFD-11) each FY; realisation in convertible foreign exchange (or INR where RBI permits).", "statutory")
v.comp("e_invoice", "E-invoice", "AATO > ₹5 cr", "IRN for B2B and export invoices of forwarders/terminals.", "statutory")
v.comp("eway_air", "E-way bill for domestic air", "Domestic air movement > ₹50,000", "Part B: transport document no. (AWB) and date.", "statutory")
v.comp("tds_nonresident_airline", "No TDS on freight to non-resident airlines", "Payments to foreign airlines/GSA for freight", "s.172/44BBA regime and CBDT Circular 723/1995 (1961 Act); verify 2025-Act equivalents.", "verify")

v.rule("vol_6000", "volumetric_weight = Σ L×B×H(cm)/6000 (±0.1 kg)", "error")
v.rule("chargeable_max", "chargeable_weight = ceil_0.5(max(gross_weight, volumetric_weight))", "error")
v.rule("weight_break", "weight_charge = min over breaks of max(chargeable, break) × rate_break; ≥ M minimum", "error")
v.rule("fsc_per_kg", "MYC = chargeable_weight × fsc_rate (or gross if contract says) (±₹1)", "warn")
v.rule("ssc_per_kg", "SCC = chargeable_weight × ssc_rate (±₹1)", "warn")
v.rule("xray_min", "X-ray = max(min, gross_kg × rate)", "warn")
v.rule("awb_mod7", "MAWB 8-digit serial: last digit = first 7 digits mod 7; prefix is a valid IATA airline code", "error")
v.rule("cc_fee", "CC fee = max(min, collect_total × pct) only when charges_code = CC", "warn")
v.rule("demurrage_days", "demurrage days = max(0, storage_days − free_days) per terminal calendar; amount = Σ kg × slab_rate", "warn")
v.rule("export_freight_gst", "Export freight between Indian parties carries IGST 18% (not exempt, not CGST/SGST)", "error")
v.rule("import_freight_exempt", "Inbound international freight up to Indian customs station shown as exempt; destination local charges taxed 18%", "warn")
v.rule("pure_agent_conditions", "Reimbursement lines excluded from taxable value only if third-party invoice is in client's name and recovered at actuals", "warn")
v.rule("roe_rule34", "INR = FC × ROE; ROE within tolerance of RBI/GAAP rate on invoice date; flag markup > 1%", "info")
v.rule("hawb_le_mawb_wt", "Σ HAWB chargeable weights ≤ MAWB chargeable weight (consol)", "warn")

data["validation_rules"] = v.rules
data["compliance"] = v.comps

data["example_invoices"] = [
 {"title": "Export air consol – Mumbai (BOM) → Frankfurt (FRA), engineering parts, prepaid", "scale": "scale.medium", "state": "state.MH",
  "header": {"forwarder_invoice_no": "BOM/AE/26-27/1182 (freight) & BOM/LC/26-27/0907 (local)", "mawb_no": "176-12345675", "hawb_no": "BOMFRA26-0412", "airport_of_departure": "BOM", "airport_of_destination": "FRA", "routing": "BOM-DXB-FRA", "charges_code": "PP", "incoterm": "CPT", "shipper": "Bhiwandi engineering exporter (GSTIN 27…)", "sb_no": "SB 7xxxxxx dated 02-12-2026"},
  "lines": [
   {"field": f("volumetric_weight"), "desc": "8 × 80×60×60 cm / 6000", "value": 384}, {"field": f("gross_weight"), "value": 340}, {"field": f("chargeable_weight"), "value": 384},
   {"charge": c("airline_freight"), "desc": "Q300 384 kg × ₹185 (Q500 check: 500 × ₹170 = ₹85,000 – not cheaper)", "amount": 71040},
   {"charge": c("fuel_surcharge_my"), "desc": "MYC 384 × ₹95", "amount": 36480},
   {"charge": c("security_surcharge_sc"), "desc": "SCC 384 × ₹12", "amount": 4608},
   {"charge": c("xray_screening"), "desc": "340 kg gross × ₹4", "amount": 1360},
   {"charge": c("awb_fee"), "desc": "AWC", "amount": 1500},
   {"charge": c("hawb_doc_fee"), "desc": "local invoice", "amount": 1000},
   {"charge": c("customs_brokerage"), "desc": "local invoice", "amount": 2500},
   {"charge": c("edi_filing"), "desc": "local invoice", "amount": 1000},
   {"charge": c("pickup_trucking"), "desc": "Bhiwandi → BOM terminal, local invoice", "amount": 3500},
   {"charge": c("terminal_export_tsp"), "desc": "Pure agent: terminal invoice in exporter's name 384 × ₹7 = ₹2,688 + GST 18% ₹483.84", "amount": 3171.84}],
  "totals": {"freight_invoice_taxable": 114988, "freight_invoice_igst_18": 20697.84, "local_invoice_taxable": 8000, "local_cgst_9": 720, "local_sgst_9": 720, "pure_agent_reimbursement": 3171.84, "grand_total_both": 148297.68, "round_off": 0.32, "grand_total_rounded": 148298, "tds_194c_2pct_on_122988": 2460},
  "notes": "Freight invoice: POS = destination outside India (sec 12(8) proviso) → IGST although both parties in MH. Local invoice: POS = recipient (MH) → CGST+SGST. Exporter takes ITC of both and of the terminal's GST."},
 {"title": "Import air collect – Hong Kong (HKG) → Delhi (DEL), electronics, USD freight", "scale": "scale.small", "state": "state.DL",
  "header": {"mawb_no": "160-xxxxxxxx (airline prefix 160)", "hawb_no": "HKGDEL2611457", "charges_code": "CC", "incoterm": "FCA Hong Kong", "consignee": "Delhi electronics importer (GSTIN 07…)", "roe": "84.50 (illustrative)", "chargeable_weight": 250},
  "lines": [
   {"charge": c("airline_freight"), "desc": "Collect freight 250 kg × USD 5.80 = USD 1,450 × 84.50", "amount": 122525, "gst": "exempt – inbound air freight to customs station"},
   {"charge": c("cc_fee"), "desc": "5% × ₹1,22,525", "amount": 6126.25},
   {"charge": c("delivery_order_fee"), "amount": 3500},
   {"charge": c("customs_brokerage"), "amount": 3000},
   {"charge": c("edi_filing"), "desc": "BE filing", "amount": 800},
   {"charge": c("terminal_import_tsp"), "desc": "Pure agent: 250 × ₹10.50 = ₹2,625 + demurrage 2 days × 250 kg × ₹2 = ₹1,000; + GST 18% ₹652.50 (terminal invoice in importer's name)", "amount": 4277.50}],
  "totals": {"exempt_value": 122525, "taxable_value": 13426.25, "cgst_9": 1208.36, "sgst_9": 1208.36, "pure_agent": 4277.50, "invoice_total": 142645.47, "round_off": -0.47, "payable": 142645},
  "notes": "Customs assessable value includes the air freight (capped at 20% of FOB if higher – verify). Duty paid by importer directly on ICEGATE (not on this invoice)."},
 {"title": "Domestic air cargo – Chennai (MAA) → Port Blair (IXZ), medicines & groceries, unregistered buyer", "scale": "scale.micro", "state": "state.TN",
  "header": {"mawb_no": "098-87654324", "airport_of_departure": "MAA", "airport_of_destination": "IXZ", "shipper": "Port Blair shopkeeper (unregistered) booking via Chennai agent", "pieces": 5, "gross_weight": 120},
  "lines": [
   {"field": f("volumetric_weight"), "desc": "5 × 60×40×40/6000", "value": 80}, {"field": f("chargeable_weight"), "value": 120},
   {"charge": c("domestic_air_freight"), "desc": "120 × ₹48 (min ₹1,500)", "amount": 5760},
   {"charge": c("fuel_surcharge_my"), "desc": "120 × ₹18", "amount": 2160},
   {"charge": c("security_surcharge_sc"), "desc": "120 × ₹4", "amount": 480},
   {"charge": c("xray_screening"), "desc": "120 × ₹2", "amount": 240},
   {"charge": c("awb_fee"), "amount": 250},
   {"charge": c("hawb_doc_fee"), "desc": "agent handling", "amount": 500}],
  "totals": {"taxable_value": 9390, "cgst_9": 845.10, "sgst_9": 845.10, "round_off": -0.20, "invoice_total": 11080},
  "notes": "Unregistered recipient → POS = location where goods handed over for transport (Chennai, TN) → CGST+SGST. AAICLAS domestic outbound charges (₹420) paid by shipper at terminal separately."},
 {"title": "Sub-agent cash receipt – Imphal (IMF) → Delhi, handloom, all-in per kg", "scale": "scale.nano", "state": "state.MN",
  "header": {"document": "handwritten cash receipt", "agent": "unregistered sub-agent (services turnover below ₹10 L Manipur threshold)", "awb": "airline domestic AWB issued by registered GSA", "gross_weight": 35},
  "lines": [
   {"charge": c("domestic_air_freight"), "desc": "All-in 35 kg × ₹95/kg (includes airline freight, FSC, SSC, X-ray, AWB fee)", "amount": 3325},
   {"charge": c("packing_crating"), "desc": "gunny + carton packing", "amount": 200},
   {"charge": c("pickup_trucking"), "desc": "shop to airport", "amount": 150}],
  "totals": {"total_cash": 3675, "gst": 0},
  "notes": "Airline's own invoice (18%) is raised on the GSA/agent; the sub-agent's markup is outside GST only while below threshold. During highway blockades all-in rates double – no contract, rate on WhatsApp."},
 {"title": "Pharma export – Hyderabad (HYD) → New York (JFK), active containers, USD billing", "scale": "scale.enterprise_listed", "state": "state.TS",
  "header": {"mawb_no": "157-xxxxxxxx (airline prefix 157)", "shc": "PIL CRT 15-25C", "charges_code": "PP", "chargeable_weight": 1250, "roe": "84.40 (GAAP/bank rate on invoice date, illustrative)", "shipper": "Hyderabad pharma exporter (GSTIN 36…)"},
  "lines": [
   {"charge": c("airline_freight"), "desc": "Q1000 1,250 kg × USD 3.10", "amount_fc": 3875},
   {"charge": c("fuel_surcharge_my"), "desc": "1,250 × USD 0.95", "amount_fc": 1187.50},
   {"charge": c("security_surcharge_sc"), "desc": "1,250 × USD 0.15", "amount_fc": 187.50},
   {"charge": c("active_container_rental"), "desc": "2 × USD 2,600", "amount_fc": 5200},
   {"charge": c("customs_brokerage"), "amount": 4000}, {"charge": c("edi_filing"), "amount": 1000},
   {"charge": c("pickup_trucking"), "desc": "reefer truck plant → terminal", "amount": 12000}],
  "totals": {"freight_usd": 10450, "freight_inr": 881980, "freight_igst_18": 158756.40, "local_taxable": 17000, "local_cgst_9": 1530, "local_sgst_9": 1530, "grand_total": 1060796.40, "round_off": -0.40, "grand_total_rounded": 1060796},
  "notes": "Active container rental billed with the carriage follows the freight (POS destination → IGST). Weight break check: Q1000 used (Q500 rate higher)."}
]

ver = write("air_freight_cargo", data)
print("\n".join(ver))
