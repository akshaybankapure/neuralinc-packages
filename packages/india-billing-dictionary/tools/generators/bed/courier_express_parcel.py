import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/generators/bed"))
from lib import *

v = V("courier_express_parcel")
c, f = v.c, v.f
CR = ["role.service_provider", "role.transporter", "role.franchisee", "role.aggregator"]
CTT = "Courier services (SAC 996812) are taxable at 18% with ITC; courier agency is excluded from the road-transport exemption and is not a GTA, so no 5% option and no RCM. Ancillary charges on the same docket follow the freight (composite supply)."

# ---------------- header fields
v.hf("awb_no", "AWB / docket / consignment / waybill number", "code", req=True,
     en=["AWB No", "Air Waybill", "docket no", "consignment no", "CN No", "waybill", "tracking no", "POD No", "article no"],
     al={"hi": ["डॉकेट नं", "रसीद नं"], "hi_latn": ["docket number", "dokit no", "parchi no", "raseed no"], "ta_latn": ["docket en"]},
     val="Carrier-specific: Blue Dart 11 digits; Delhivery 13–14 digits; DTDC letter + 8–10 digits (e.g. D/Z/V/7X prefixes); India Post UPU S10 'EE123456789IN' (2 letters + 8 digits + check digit + IN). See detection_signals.regex.",
     ex=["50123456781", "1490811234567", "Z51234567", "EK123456785IN"])
v.hf("booking_date", "Booking / pickup date", "date", req=True, en=["booking date", "pickup date", "manifest date", "date"])
v.hf("service_type", "Service / product", "enum", req=True,
     enum=["surface_express", "air_express", "priority", "same_day", "next_day_time_definite", "document_envelope", "non_document", "b2b_heavy_surface", "ecom_forward", "ecom_reverse", "international_export", "speed_post", "registered_post", "business_parcel"],
     en=["service", "product", "mode", "surface", "air", "priority", "express", "domestic priority", "document", "non-doc", "dox", "non dox", "SPX"],
     al={"hi_latn": ["hawai", "sadak", "jaldi wala"]}, ex=["Dart Apex", "Surface", "Priority", "Speed Post"])
v.hf("origin_pin", "Origin PIN code / city", "code", req=True, en=["origin", "from pin", "pickup pincode", "booking branch"], val="6-digit PIN regex ^[1-9]\\d{5}$")
v.hf("destination_pin", "Destination PIN code / city", "code", req=True, en=["destination", "to pin", "delivery pincode", "dest"], val="6-digit PIN; drives zone, ODA and serviceability (COD/prepaid only)")
v.hf("zone", "Rate zone", "enum", enum=["A_local_intracity", "B_regional_intrastate", "C_metro_to_metro", "D_rest_of_india", "E_special_ne_jk"], req=True,
     en=["zone", "within city", "within state", "regional", "metro", "ROI", "rest of India", "special zone", "NE & J&K"],
     val="E-commerce convention: A intra-city, B intra-state/within region, C metro–metro, D rest of India, E North-East, J&K, Ladakh, A&N, Lakshadweep (carrier definitions vary).")
v.hf("shipper", "Shipper / sender with GSTIN", "string", req=True, en=["shipper", "sender", "consignor", "from"], al={"hi_latn": ["bhejne wala"]})
v.hf("consignee", "Consignee / receiver", "string", req=True, en=["consignee", "receiver", "to", "addressee"], al={"hi_latn": ["paane wala"]})
v.hf("payment_mode", "Payment mode", "enum", enum=["prepaid_cash", "credit_account", "to_pay_freight_collect", "cod"], req=True,
     en=["paid", "prepaid", "credit", "account", "to pay", "FOD", "COD", "cash"], al={"hi_latn": ["nakad", "udhaar", "khata"]})
v.hf("cod_amount", "COD amount to collect", "money", en=["COD amount", "collectable", "cash to collect", "COD value"], val="≤ carrier COD cap per shipment (commonly ₹25k–₹50k, verify per carrier); cash receipt limits apply")
v.hf("declared_value", "Declared value of contents", "money", en=["declared value", "value", "invoice value", "DV"], val="Drives FOV/insurance and e-way bill (> ₹50,000)")
v.hf("ewaybill_no", "E-way bill number", "code", en=["EWB", "e-way bill"], val="12 digits; required when goods value > ₹50,000 (state intra limits vary); courier updates Part B")
v.hf("customer_account_code", "Customer / account code", "code", en=["customer code", "account no", "client code", "A/c code"], ex=["MUM123456"])
v.hf("branch_franchise_code", "Booking branch / franchise code", "code", en=["branch", "franchise code", "BA code", "channel partner code", "booking office"], al={"hi_latn": ["franchise", "counter"]})
v.hf("billing_period", "Billing period (corporate monthly)", "string", en=["period", "bill period", "billing cycle", "from–to"], ex=["01-11-2026 to 30-11-2026"])
v.hf("order_id", "Marketplace / seller order ID", "code", en=["order id", "order no", "reference no", "channel order id"])
v.hf("shipment_direction", "Direction", "enum", enum=["forward", "reverse", "rto", "exchange"], en=["forward", "reverse pickup", "RTO", "return", "exchange"], al={"hi_latn": ["wapsi", "vaapas"]})
v.hf("risk_type", "Risk", "enum", enum=["owners_risk", "carriers_risk"], en=["owner's risk", "carrier's risk", "OR", "CR", "insurance by"])
v.hf("delivery_status", "Delivery status", "enum", enum=["delivered", "in_transit", "ndr", "rto_initiated", "rto_delivered", "lost", "damaged"], en=["status", "delivered", "undelivered", "NDR", "RTO"])
v.hf("customer_gstin", "Customer GSTIN", "code", en=["GSTIN", "customer GST no"], val="Determines POS (registered recipient location) and IGST vs CGST/SGST")
v.hf("csb_type", "Courier shipping bill / bill of entry type (international)", "enum", enum=["CSB-I", "CSB-II", "CSB-III", "CSB-IV", "CSB-V"], en=["CSB", "courier shipping bill", "courier bill of entry"],
     val="Under Courier Imports and Exports (Electronic Declaration and Processing) Regulations 2010: CSB-IV exports without benefits/samples, CSB-V commercial exports with benefits (value cap verify).")

# ---------------- line fields
v.lf("sr_no", "Serial no", "number", en=["S.No", "#"])
v.lf("awb_line", "AWB / docket (line)", "code", req=True, en=["AWB", "docket", "CN", "waybill"])
v.lf("line_booking_date", "Booking date (line)", "date", en=["date", "booking dt"])
v.lf("origin_line", "Origin", "string", en=["origin", "from"])
v.lf("destination_line", "Destination", "string", en=["destination", "to", "dest pin"])
v.lf("zone_line", "Zone (line)", "string", en=["zone"], ex=["A", "D", "E", "Metro", "ROI"])
v.lf("content_type", "Document / non-document", "enum", enum=["document", "non_document"], en=["dox", "non-dox", "DOX/NDX", "doc", "parcel"], al={"hi_latn": ["kagaz", "lifafa", "dabba"]})
v.lf("pieces", "Pieces", "quantity", unit="unit.piece", en=["pcs", "pieces", "boxes", "NOP"], al={"hi_latn": ["nag", "dabbe"]})
v.lf("actual_weight", "Actual / dead weight", "quantity", unit="unit.kilogram", req=True, en=["actual wt", "dead weight", "act wt", "gross wt", "weight"], al={"hi_latn": ["wajan", "vajan"]})
v.lf("length_cm", "Length (cm)", "quantity", unit="unit.centimetre", en=["L", "length"])
v.lf("breadth_cm", "Breadth (cm)", "quantity", unit="unit.centimetre", en=["B", "W", "breadth", "width"])
v.lf("height_cm", "Height (cm)", "quantity", unit="unit.centimetre", en=["H", "height"])
v.lf("volumetric_weight", "Volumetric / dimensional weight", "quantity", unit="unit.kilogram", en=["vol wt", "volumetric weight", "dim weight", "dimensional weight", "VW"],
     val="L×B×H (cm)/5000 for air/express; /4000–/4500 some surface; or CFT × 6–10 kg")
v.lf("chargeable_weight", "Chargeable / billed weight", "quantity", unit="unit.kilogram", req=True, en=["chargeable wt", "charged weight", "billed weight", "chg wt", "applied weight"],
     val="max(actual, volumetric) rounded up to the slab (0.5 kg for express; 1 kg for heavy/surface)")
v.lf("slab_count", "Additional slabs", "number", en=["addl slabs", "additional 500 g", "add'l"], val="ceil((chargeable − first_slab)/slab_size)")
v.lf("rate_first_slab", "Rate – first slab", "money", en=["first 500 g", "upto 500 gm", "base rate", "first 0.5 kg"])
v.lf("rate_additional_slab", "Rate – each additional slab", "money", en=["addl 500 g", "every additional 500 gm", "add'l rate"])
v.lf("rate_per_kg", "Rate per kg (heavy/surface)", "money", en=["per kg", "rate/kg"])
v.lf("freight_amount", "Freight / basic charge", "money", req=True, en=["freight", "basic", "base charge", "shipping charge", "forward charge"], al={"hi_latn": ["bhada", "courier charge"]})
v.lf("fsc_amount", "Fuel surcharge amount", "money", en=["FSC", "fuel", "fuel surcharge"])
v.lf("cod_charge_line", "COD charge", "money", en=["COD chg", "COD fee", "collection charge"])
v.lf("oda_flag", "ODA flag / charge", "money", en=["ODA", "out of delivery area"])
v.lf("rto_flag", "RTO charge", "money", en=["RTO", "return to origin", "RTO charge"])
v.lf("other_charges_line", "Other charges", "money", en=["other", "misc", "VAS"])
v.lf("line_total", "Line total", "money", en=["total", "amount", "net"])
v.lf("claimed_weight", "Seller-declared weight (for disputes)", "quantity", unit="unit.kilogram", en=["declared weight", "entered weight", "seller weight"], val="If carrier's scanned weight > declared → weight discrepancy charge")
v.lf("delivery_date_line", "Delivery / RTO date", "date", en=["delivered on", "POD date", "RTO date"])

# ---------------- charges
v.ch("freight_first_slab", "Freight – first slab (e.g. first 500 g / 250 g document)", "base_value",
     "Base charge for the first weight slab by zone and service.",
     ["first 500 g", "upto 500 gm", "base rate", "basic freight", "first slab", "minimum slab"], ["first 500", "upto 500", "0.5 kg", "base", "first slab"],
     ["calc.slab", "calc.minimum_charge"], "rate_first_slab(zone, service)",
     al={"hi": ["कूरियर चार्ज", "भाड़ा"], "hi_latn": ["courier charge", "kooriyar charge", "bhada", "pehla 500 gram"], "ta_latn": ["kooriyar kattanam"], "bn_latn": ["courier bhara"]},
     rx=["(?i)(first|upto|up\\s*to)\\s*(250|500)\\s*g(m|ms|rams)?", "(?i)0?\\.5\\s*kg"], co=[f("chargeable_weight"), f("zone")], basis=f("chargeable_weight"),
     rng={"INR_first_500g_zoneA": [25, 60], "INR_first_500g_zoneD": [45, 110], "INR_first_500g_zoneE": [60, 140]}, gst="own_rate", rate=18, sac="996812", itc="available", tnotes=CTT, conf="statutory", roles=CR,
     ledger="Courier Income", side="cr", printed=["Basic", "Freight", "Shipping charge"])
v.ch("freight_additional_slab", "Freight – each additional slab (additional 500 g)", "base_value", "Charge per additional slab beyond the first.",
     ["additional 500 g", "every addl 500 gm", "add'l 0.5 kg", "extra weight charge"], ["additional 500", "addl", "add'l", "every additional"], ["calc.slab"],
     "ceil((chargeable_kg − first_slab_kg)/slab_kg) × rate_additional_slab", al={"hi_latn": ["har extra 500 gram", "extra vajan"]},
     rx=["(?i)(add(itiona)?l|add'l|every\\s*add)\\.?\\s*(500\\s*g|0?\\.5\\s*kg|kg)"], co=[f("slab_count")], basis=f("slab_count"),
     rng={"INR_per_addl_500g": [20, 100]}, gst="own_rate", rate=18, sac="996812", tnotes=CTT, conf="statutory", roles=CR)
v.ch("freight_per_kg_heavy", "Freight – per kg (heavy / B2B surface / above X kg)", "base_value", "Per kg rate for heavier shipments (e.g. >5 kg or >10 kg) and B2B surface express, with minimum chargeable weight.",
     ["per kg", "heavy rate", "surface per kg", "above 10 kg rate", "bulk rate"], ["per kg", "/kg", "heavy", "surface"], ["calc.per_weight", "calc.chargeable_weight", "calc.minimum_charge"],
     "max(chargeable_kg, min_chg_kg) × rate_per_kg", rx=["(?i)per\\s*kg", "(?i)rs\\.?\\s*\\d+\\s*/\\s*kg"], basis=f("chargeable_weight"),
     rng={"INR_per_kg_surface": [10, 40], "INR_per_kg_air_express": [60, 180], "min_chargeable_kg": [3, 20]}, gst="own_rate", rate=18, sac="996812", tnotes=CTT, conf="statutory", roles=CR)
v.ch("freight_document_flat", "Document envelope flat rate", "base_value", "Flat price for documents/letters up to 100–250 g in an envelope (counter rate).",
     ["document", "dox", "envelope", "letter", "doc rate"], ["document", "dox", "envelope", "letter"], ["calc.flat", "calc.slab"], "flat by zone up to doc weight limit",
     al={"hi_latn": ["lifafa", "kagaz", "chitthi"], "ta_latn": ["kaditham"], "gu_latn": ["kagal"]}, rx=["(?i)\\bdox\\b", "(?i)document"], neg=["documentation fee"],
     rng={"INR_local": [20, 50], "INR_national": [40, 120]}, gst="own_rate", rate=18, sac="996812", tnotes=CTT, conf="statutory", roles=CR)
v.ch("minimum_charge", "Minimum charge / minimum chargeable weight", "charge", "Top-up to minimum per shipment (e.g. min 10 kg on B2B surface, min ₹X per docket).",
     ["minimum charge", "min chg", "min weight", "MCW", "minimum billable"], ["minimum", "min chg", "min wt"], ["calc.minimum_charge"],
     "max(0, minimum_amount − computed_freight)", rx=["(?i)min(imum)?\\.?\\s*(chg|charges?|wt|weight)"], roles=CR)
v.ch("docket_charge", "Docket / AWB charge", "charge", "Per-shipment AWB/docket fee (common in B2B surface and counter bookings).",
     ["docket charge", "AWB charge", "waybill charge", "CN charge", "docket fee"], ["docket", "AWB chg", "waybill fee"], ["calc.flat"], "flat per docket",
     al={"hi_latn": ["docket charge", "parchi charge"]}, rx=["(?i)(docket|awb|way\\s*bill|c\\.?n\\.?)\\s*(chg|charges?|fee)"], rng={"INR_per_docket": [10, 150]}, roles=CR)
v.ch("fuel_surcharge_pct", "Fuel surcharge (% of freight)", "charge", "Monthly-revised % on freight (sometimes on freight + ODA + handling) announced by carrier.",
     ["fuel surcharge", "FSC", "fuel", "FS", "diesel surcharge", "fuel adjustment"], ["fuel surcharge", "FSC", "fuel"], ["calc.percent_of_freight"],
     "freight_after_discount × fsc_pct/100", al={"hi_latn": ["fuel charge", "petrol diesel charge"]}, rx=["(?i)\\bf\\.?s\\.?c\\b", "(?i)fuel\\s*(sur)?charge"], co=[f("freight_amount")],
     rng={"pct_of_freight": [10, 45]}, tnotes="Part of courier consideration – 18%.", conf="verify", roles=CR, edges=["Some carriers apply FSC on freight + ODA + VAS; contract defines base."])
v.ch("oda_charge", "ODA / out-of-delivery-area charge", "charge", "Surcharge for pin codes outside the carrier's regular delivery network (extended/remote area).",
     ["ODA", "out of delivery area", "extended area", "remote area surcharge", "EDL", "non-serviceable surcharge"], ["ODA", "out of delivery", "remote area", "extended delivery"],
     ["calc.flat", "calc.per_weight", "calc.minimum_charge"], "max(min_oda_per_shipment, chargeable_kg × oda_per_kg)", rx=["(?i)\\bo\\.?d\\.?a\\b", "(?i)\\bedl\\b"],
     rng={"INR_per_shipment_express": [30, 150], "INR_per_kg_B2B": [3, 10], "INR_min_B2B": [500, 1000]}, roles=CR)
v.ch("special_zone_surcharge", "Special zone surcharge (NE, J&K, Ladakh, A&N, Lakshadweep)", "charge", "Extra for zone E / special territories, sometimes airlift-only.",
     ["special zone", "NE surcharge", "J&K surcharge", "zone E", "island surcharge"], ["special zone", "north east", "NE", "J&K", "Andaman"], ["calc.flat", "calc.per_weight"],
     "flat per shipment or per kg", rng={"INR_per_shipment": [20, 150]}, roles=CR,
     states=["state.AS", "state.AR", "state.NL", "state.MN", "state.MZ", "state.TR", "state.ML", "state.SK", "state.JK", "state.LA", "state.AN", "state.LD"])
v.ch("cod_charge", "COD collection charge", "charge", "Fee for collecting cash/UPI from consignee and remitting to shipper.",
     ["COD charge", "COD fee", "cash on delivery charge", "collection charge", "COD handling"], ["COD", "cash on delivery", "collectable"], ["calc.percent_of_base", "calc.minimum_charge"],
     "max(flat_min, cod_amount × cod_pct/100)", al={"hi_latn": ["COD charge", "nakad vasooli charge"]}, rx=["(?i)\\bc\\.?o\\.?d\\b"], co=[f("cod_amount")], basis=f("cod_amount"),
     rng={"pct": [1.5, 2.5], "INR_min": [30, 50]}, tnotes="Ancillary to courier service – 18%. Not charged (or reversed) on RTO by many carriers.", roles=CR,
     edges=["COD charge on RTO shipments: reversed by most aggregators – check contract.", "Collected COD money is not the carrier's income; it is a liability to the shipper."])
v.ch("cod_early_remittance", "Early COD remittance fee", "charge", "Fee for remitting COD faster than the standard cycle (e.g. D+2 instead of D+7).",
     ["early COD", "express COD", "COD remittance fee", "daily COD"], ["early COD", "express remittance"], ["calc.percent_of_base"], "cod_remitted × pct/100", rng={"pct": [0.3, 1.5]},
     tnotes="Financial-type facilitation fee billed by logistics aggregator – usually 18% (verify classification).", conf="verify", roles=["role.aggregator"])
v.ch("rto_charge", "RTO – return to origin charge", "charge", "Charge for returning an undelivered shipment to the shipper; often equal to the forward freight (plus FSC).",
     ["RTO", "return to origin", "RTO charge", "return freight", "RTS"], ["RTO", "return to origin", "returned"], ["calc.percent_of_freight", "calc.slab"],
     "forward_freight × rto_pct/100 (commonly 100%)", al={"hi_latn": ["wapsi charge", "vapas bhejne ka charge"]}, rx=["(?i)\\bR\\.?T\\.?O\\b", "(?i)return\\s*to\\s*origin"],
     rng={"pct_of_forward": [50, 100]}, roles=CR)
v.ch("reverse_pickup", "Reverse pickup charge", "charge", "Pickup of customer returns from consignee back to seller (e-commerce).",
     ["reverse pickup", "reverse shipment", "return pickup", "RVP"], ["reverse", "RVP", "return pickup"], ["calc.slab", "calc.flat"], "slab rate × (1 + reverse_premium%)",
     rx=["(?i)\\brvp\\b", "(?i)reverse\\s*(pick\\s*up|shipment)"], rng={"premium_over_forward_pct": [10, 50]}, roles=CR)
v.ch("reverse_qc_fee", "Reverse QC / doorstep quality check fee", "charge", "Agent checks product condition at doorstep before accepting a return.",
     ["QC fee", "doorstep QC", "quality check"], ["QC", "quality check"], ["calc.flat"], "flat per reverse shipment", rng={"INR": [10, 40]}, roles=CR)
v.ch("ndr_reattempt", "NDR re-attempt / re-delivery charge", "charge", "Extra delivery attempt after a non-delivery report (customer not available/refused).",
     ["re-attempt", "reattempt", "NDR charge", "redelivery"], ["NDR", "reattempt", "re-attempt"], ["calc.flat"], "attempts_beyond_free × rate", rx=["(?i)\\bndr\\b"], roles=CR)
v.ch("weight_discrepancy", "Weight discrepancy / dead-weight dispute charge", "adjustment", "Difference billed when carrier's hub scan (weight/dimensions) exceeds seller-declared weight.",
     ["weight discrepancy", "weight dispute", "excess weight", "weight reconciliation", "applied weight difference"], ["weight discrepancy", "excess weight", "reconciliation"], ["calc.slab"],
     "freight(applied_weight) − freight(declared_weight) (+FSC, +COD-neutral)", al={"hi_latn": ["vajan farak", "weight ka jhagda"]}, co=[f("claimed_weight"), f("chargeable_weight")],
     tnotes="Additional consideration for the same courier service – 18% (debit note/supplementary invoice).", roles=["role.aggregator", "role.service_provider"],
     edges=["Sellers dispute with packed-box photos within a window (e.g. 7 days); accepted disputes reversed via credit note."])
v.ch("fov_owners_risk", "FOV / owner's-risk handling charge", "charge", "Freight-on-value charge (small %) for higher-value shipments at owner's risk.",
     ["FOV", "freight on value", "risk charge", "owner's risk", "ROV"], ["FOV", "ROV", "owner risk"], ["calc.percent_of_base", "calc.minimum_charge"],
     "max(min_fov, declared_value × pct/100)", rx=["(?i)\\b(f|r)\\.?o\\.?v\\b"], basis=f("declared_value"), rng={"pct": [0.05, 0.2], "INR_min": [50, 100]}, roles=CR)
v.ch("carriers_risk_insurance", "Carrier's risk / secure shipment / insurance surcharge", "charge", "Carrier accepts liability up to declared value for a % fee.",
     ["carrier's risk", "insurance", "secure shipment", "value protection", "shipment protection"], ["carrier's risk", "insurance", "secure", "protection"],
     ["calc.percent_of_base", "calc.minimum_charge"], "max(min, declared_value × pct/100)", rx=["(?i)carrier'?s?\\s*risk", "(?i)insur(ance|ed)"], rng={"pct": [0.2, 2.0]},
     tnotes="If the carrier itself charges (not as insurer's agent) it is part of courier consideration – 18%. Premium of a separate insurer's policy passed at actuals may be pure-agent.", conf="common_practice", roles=CR)
v.ch("priority_premium", "Priority / air express premium", "charge", "Premium for air-lifted priority service over surface rate.",
     ["priority", "air express", "express premium", "domestic priority"], ["priority", "express", "air"], ["calc.slab", "calc.percent_of_freight"], "priority slab rate (or surface × premium%)", roles=CR)
v.ch("same_day_delivery", "Same-day / on-demand delivery", "charge", "Intra-city same-day or within-hours delivery (hyperlocal).",
     ["same day", "SDD", "on demand", "express within city", "2-hour delivery"], ["same day", "SDD", "hyperlocal"], ["calc.per_distance", "calc.flat"], "base + km × rate",
     rx=["(?i)same[- ]day", "(?i)\\bsdd\\b"], tnotes="Local delivery services may be classified 996813 at 18%.", conf="common_practice", roles=CR)
v.ch("time_definite_surcharge", "Time-definite surcharge (by 10:30 / by 12:00)", "charge", "Guaranteed delivery before a set time next business day.",
     ["by 10:30", "by 12", "time definite", "TDD", "guaranteed delivery"], ["time definite", "by 10", "by 12", "TDD"], ["calc.flat", "calc.per_weight"], "flat per shipment + per kg", roles=CR)
v.ch("sunday_holiday_delivery", "Sunday / holiday delivery or pickup", "charge", "Pickup/delivery on Sundays and public holidays.", ["Sunday delivery", "holiday delivery", "holiday pickup"],
     ["Sunday", "holiday"], ["calc.flat"], "flat per shipment", rng={"INR": [100, 750]}, roles=CR)
v.ch("to_pay_fee", "To-pay / freight collect fee", "charge", "Fee for collecting freight from the consignee at delivery.", ["to pay", "freight collect", "FOD", "topay charges"],
     ["to pay", "topay", "FOD", "freight collect"], ["calc.flat", "calc.percent_of_freight"], "max(flat, freight × pct/100)", rx=["(?i)\\bto[- ]?pay\\b", "(?i)\\bf\\.?o\\.?d\\b"], roles=CR)
v.ch("address_correction", "Address correction / change of address", "charge", "Correcting incomplete address or redirecting.", ["address correction", "address change", "redirection", "change of address"],
     ["address correction", "redirect"], ["calc.flat"], "flat per shipment", roles=CR)
v.ch("heavy_piece_handling", "Heavy / non-conveyable piece handling", "charge", "Per-piece surcharge for pieces over weight/size limits (e.g. > 30 kg or > 120 cm side).",
     ["heavy piece", "non-conveyable", "NCV surcharge", "oversize", "handling surcharge"], ["heavy", "non-conveyable", "oversize", "NCV"], ["calc.per_piece"], "pieces_over_limit × rate",
     rng={"kg_limit": [25, 70], "INR_per_piece": [200, 1500]}, roles=CR)
v.ch("irregular_packaging", "Irregular / non-standard packaging surcharge", "charge", "Unboxed, cylindrical, poly-bag, sacks or fragile items needing manual handling.",
     ["non-standard packaging", "irregular shape", "poly bag surcharge", "fragile handling"], ["irregular", "non standard", "fragile"], ["calc.per_piece", "calc.flat"], "pieces × rate", roles=CR)
v.ch("dangerous_goods_surcharge", "Dangerous / restricted goods surcharge", "charge", "Lithium batteries, liquids, aerosols accepted under special handling (surface only or DG air).",
     ["DG surcharge", "dangerous goods", "battery surcharge", "liquid surcharge", "restricted items"], ["DG", "dangerous", "lithium", "battery", "liquid"], ["calc.flat", "calc.per_weight"],
     "flat per shipment or per kg", roles=CR)
v.ch("pickup_charge", "Pickup charge", "charge", "Collection from shipper premises (free above a volume threshold).", ["pickup", "pick-up charge", "collection fee"],
     ["pickup", "pick up"], ["calc.flat"], "flat per pickup if below threshold", rng={"INR": [50, 300]}, roles=CR)
v.ch("packing_material_sale", "Packing material / box / envelope sold at counter", "charge", "Cartons, bubble wrap, branded envelopes/pouches sold to the shipper.",
     ["packing", "box charges", "packing material", "envelope", "flyer", "pouch", "bubble wrap"], ["packing", "box", "flyer", "bubble wrap"], ["calc.per_piece"], "qty × price",
     al={"hi_latn": ["packing kharcha", "dabba", "gatta", "packing ka paisa"]}, gst="follows_principal",
     tnotes="Packing done as part of the courier service is composite (18%). Sale of corrugated boxes/envelopes as goods: HSN 4819/4817 at their goods rate – verify after GST 2.0.", conf="verify", roles=CR)
v.ch("ewaybill_service", "E-way bill generation charge", "charge", "Courier generates EWB/Part B for shipper.", ["e-way bill charge", "EWB fee"], ["e-way bill", "EWB"], ["calc.flat"], "flat per EWB", roles=CR)
v.ch("peak_demand_surcharge", "Peak / festive demand surcharge", "charge", "Temporary per-kg or per-shipment surcharge in festive/sale seasons.", ["peak surcharge", "demand surcharge", "festive surcharge", "peak season"],
     ["peak", "demand surcharge", "festive"], ["calc.per_weight", "calc.flat"], "chargeable_kg × rate (for shipments in notified window)", conf="verify", roles=CR)
v.ch("hold_at_location_storage", "Hold-at-hub / storage / demurrage", "charge", "Storage when consignee asks to hold or does not collect within free days.", ["hold at location", "storage", "demurrage", "self-collect storage"],
     ["storage", "demurrage", "hold"], ["calc.per_time"], "max(0, days − free_days) × rate_per_day", roles=CR)
v.ch("pod_copy_charge", "POD copy / proof retrieval / SMS-VAS charges", "charge", "Physical POD copy, signature image, SMS/WhatsApp alerts, open-box delivery.",
     ["POD copy", "POD retrieval", "SMS charges", "VAS", "open box delivery"], ["POD copy", "VAS", "SMS"], ["calc.flat"], "flat per request", roles=CR)
v.ch("volume_discount", "Volume / corporate discount", "discount", "Contracted % discount on tariff for corporate accounts (applied before FSC).",
     ["discount", "corporate discount", "volume discount", "contract discount", "rebate"], ["discount", "less", "rebate"], ["calc.percent_of_base", "calc.tiered"],
     "freight × disc_pct/100 (tiers by monthly revenue)", rng={"pct": [5, 40]}, tnotes="Discount on the invoice reduces taxable value (sec 15(3)).", conf="statutory", roles=CR)
v.ch("franchisee_commission", "Franchisee booking commission", "charge", "Commission paid by courier company to booking franchisee as % of booking revenue (franchisee invoices company).",
     ["franchise commission", "booking commission", "channel partner commission", "BA commission"], ["commission", "franchise", "booking commission"], ["calc.percent_of_base"],
     "booking_revenue_excl_gst × commission_pct/100", al={"hi_latn": ["franchise commission", "kamishan"]}, rng={"pct_of_booking": [20, 45]}, gst="own_rate", rate=18,
     tnotes="Franchisee's supply to the company – 18% if franchisee registered (SAC 996812 / 9961-9962 agency – verify). Company deducts TDS 194H 2% (it_2025: s.393 Table – commission, verify sl. no.).", conf="verify",
     roles=["role.franchisee", "role.franchisor"], ledger="Commission Income (franchisee) / Franchise Commission (company)", side="cr")
v.ch("delivery_franchise_payout", "Delivery franchise payout per shipment", "charge", "Per-delivered-shipment fee paid to delivery franchisee/last-mile partner (₹ per docket, slabbed by weight/ODA).",
     ["delivery payout", "per shipment delivery charge", "DP payout", "last mile payout", "delivery commission"], ["delivery payout", "per delivery", "last mile"], ["calc.per_piece"],
     "delivered_shipments × rate (+ ODA/heavy add-ons)", rng={"INR_per_shipment": [8, 40]}, gst="own_rate", rate=18, sac="996812",
     tnotes="Courier/local delivery service by franchisee to company – 18%; TDS 194C 1%/2% (verify 2025-Act sl. no.).", conf="verify", roles=["role.franchisee", "role.sub_contractor"])
v.ch("franchise_fee_deposit", "Franchise fee / security deposit / docket stock", "deposit", "One-time franchise fee (taxable) and refundable security deposit (not taxable until forfeited); dockets bought in advance.",
     ["franchise fee", "security deposit", "docket stock", "onboarding fee"], ["franchise fee", "deposit", "docket stock"], ["calc.flat"], "fixed",
     gst="own_rate", rate=18, inval=False, tnotes="Franchise fee 18%; refundable deposit not consideration unless applied (verify).", conf="verify", roles=["role.franchisee", "role.franchisor"])
v.ch("aggregator_platform_fee", "Logistics aggregator platform / subscription fee", "charge", "Monthly plan or per-shipment platform fee charged by shipping aggregators.",
     ["platform fee", "subscription", "plan charges", "per order fee"], ["platform fee", "subscription", "plan"], ["calc.flat", "calc.per_piece"], "plan_fee or orders × fee",
     gst="own_rate", rate=18, sac="998599", tnotes="Software/support service 18% (SAC varies, verify).", conf="verify", roles=["role.aggregator"])
v.ch("lost_damaged_credit", "Lost / damaged shipment compensation", "adjustment", "Credit to shipper for lost/damaged shipment, capped (e.g. lower of declared value or ₹X/ shipment, or freight refund).",
     ["lost shipment credit", "damage compensation", "claim settlement", "liability credit"], ["lost", "damaged", "claim", "compensation"], ["calc.formula"],
     "min(declared_value, liability_cap) (carrier's risk) | freight refund (owner's risk)", gst="not_applicable", inval=False,
     tnotes="Compensation is not consideration; freight refund portion via credit note reduces GST (verify).", conf="verify", roles=CR)
v.ch("cod_remittance", "COD remittance (net settlement)", "payment", "Collected COD paid to shipper, often netted against freight invoices.", ["COD remittance", "COD paid", "remitted amount"],
     ["remittance", "COD paid", "UTR"], ["calc.formula"], "Σ cod_collected(delivered) − freight_offset (if agreed)", gst="not_applicable", inval=False, roles=["role.aggregator", "role.service_provider"])
v.ch("international_freight", "International courier freight (export)", "base_value", "Outbound international express by zone/country slab (documents/parcels).",
     ["international courier", "intl freight", "export courier", "worldwide express"], ["international", "intl", "export", "worldwide"], ["calc.slab", "calc.chargeable_weight"],
     "slab rate(country zone, chargeable 0.5 kg slabs)", gst="own_rate", rate=18, sac="996812",
     tnotes="POS for courier: where supplier & recipient in India, POS of transport of goods to outside India = destination (sec 12(8) proviso) → IGST 18%; recipient abroad paying → may qualify as export of service (verify).", conf="verify", roles=CR)
v.ch("csb_clearance", "CSB filing / courier customs clearance charge", "charge", "Courier terminal clearance & CSB-IV/CSB-V filing for exports; CSB-II/III for imports.", ["CSB charges", "clearance charges", "customs clearance", "filing fee"],
     ["CSB", "clearance", "customs"], ["calc.flat"], "flat per shipment", rx=["(?i)\\bcsb[- ]?(i{1,3}|iv|v)\\b"], conf="common_practice", roles=CR)
v.ch("duties_taxes_paid", "Duties & taxes paid on behalf (DTP/DDP)", "reimbursement", "Customs duty/IGST paid by courier for import shipments and recovered from consignee or shipper.",
     ["duty", "duties and taxes", "DTP", "DDP charges", "customs duty recovered"], ["duty", "duties", "DTP", "DDP"], ["calc.actuals"], "actual duty per courier bill of entry",
     gst="not_applicable", inval=False, tnotes="Pure-agent reimbursement (rule 33) if conditions met.", conf="statutory", roles=CR)
v.ch("disbursement_fee", "Disbursement / duty advancement fee", "charge", "Fee charged on duties advanced (% of duty with minimum).", ["disbursement fee", "duty advance fee", "DTP fee"], ["disbursement", "advancement"],
     ["calc.percent_of_base", "calc.minimum_charge"], "max(min, duty × pct/100)", roles=CR)
v.ch("speed_post_article", "Speed Post / India Post article charge", "base_value", "India Post tariff by weight slab and distance band (local / up to 200 km / 201–1000 / 1001–2000 / above 2000 km – verify current bands and rates).",
     ["Speed Post", "SP", "postage", "speed post charges", "registered post", "business parcel"], ["speed post", "postage", "India Post", "registered"], ["calc.slab"], "tariff(weight_slab, distance_band)",
     al={"hi": ["स्पीड पोस्ट", "डाक"], "hi_latn": ["speed post", "spid post", "daak", "dak", "rajistri", "registry"], "ta_latn": ["anjal"], "bn_latn": ["daak"]},
     rx=["(?i)speed\\s*post", "\\b[A-Z]{2}\\d{9}IN\\b"], gst="own_rate", rate=18, sac="996811", tnotes="Speed Post, express parcel and business parcel are taxable at 18%; basic mail exempt.", conf="verify", roles=["role.service_provider"])
v.ch("basic_mail_exempt", "Basic mail (post card, inland letter, book post, ordinary post < 10 g)", "base_value", "India Post basic mail services – exempt from GST.",
     ["post card", "inland letter", "book post", "ordinary post"], ["post card", "inland letter", "book post"], ["calc.flat"], "postage", gst="exempt", rate=0, sac="996811",
     tnotes="Exempt under the notified services exemption for Department of Posts basic mail.", conf="statutory", roles=["role.service_provider"])
v.ch("vpp_cod_postal", "VPP / COD by India Post", "charge", "Value Payable Post / India Post COD commission on amount collected.", ["VPP", "value payable", "postal COD", "money order commission"],
     ["VPP", "value payable", "money order"], ["calc.percent_of_base"], "collected × commission%", conf="verify", roles=["role.service_provider"])
v.ch("gst_courier", "GST on courier services (18%)", "tax", "CGST 9% + SGST 9% intra-state or IGST 18% inter-state on taxable courier value.",
     ["CGST", "SGST", "IGST", "GST 18%"], ["CGST", "SGST", "IGST", "GST"], ["calc.percent_of_subtotal"], "taxable_value × 18/100",
     gst="own_rate", rate=18, inval=False, sac="996812",
     tnotes="POS (sec 12(8)): registered recipient → recipient location; unregistered → where goods handed over for transport. No RCM, no 5% option for courier.", conf="statutory", roles=CR)
v.ch("tds_194c", "TDS on courier charges (194C / 2025 Act s.393)", "tax_withholding", "Payer deducts 1%/2% on courier bills above thresholds.", ["TDS", "TDS 194C"], ["TDS", "194C"],
     ["calc.percent_of_subtotal"], "taxable_value × (1|2)/100 (₹30k single / ₹1 L aggregate)", gst="not_applicable", inval=False,
     tnotes="it_1961: 194C; it_2025: s.393(1) Table – contractor payments (verify sl. no.). GST-TCS u/s 52 does not apply to logistics charges (TCS is on supplies made by sellers through an ECO).", conf="verify", roles=CR)

# ---------------- assemble
data = {
 "id": "vert.courier_express_parcel",
 "name": "Courier, express parcel, e-commerce logistics and postal services",
 "sector": "services",
 "summary": "Billing for documents and parcels moved door-to-door: franchise courier counters, national express carriers (Blue Dart/DTDC/Delhivery-type), e-commerce logistics and shipping aggregators, B2B surface express and India Post (Speed Post). Pricing is slab-based on chargeable weight = max(actual, volumetric L×B×H/5000) by zone (A intra-city … E NE/J&K), with fuel surcharge %, docket/AWB, ODA, COD (% with minimum), RTO, reverse pickup, weight-discrepancy adjustments and VAS. GST is a flat 18% (SAC 996812) with no GTA options; India Post basic mail is exempt. Franchise economics (booking commission, delivery payouts) and COD remittance flows sit alongside customer invoices.",
 "subsegments": [
  {"id": "vert.courier_express_parcel.franchise_counter", "name": "Franchise courier counter / booking point", "notes": "Neighbourhood counter booking on a national/regional brand's dockets.",
   "billing_specifics": ["Walk-in cash/UPI at counter rate card; docket is the brand's, receipt sometimes handwritten", "Franchisee earns 20–45% booking commission and per-delivery payouts; invoices the company monthly (18% if registered)", "Often unregistered (below ₹20 L) – the company bills/collects GST on the docket value", "Packing materials sold at counter"]},
  {"id": "vert.courier_express_parcel.national_express", "name": "National express carrier (air & surface)", "notes": "Priority/air express, surface express, time-definite, international.",
   "billing_specifics": ["Corporate monthly invoices with AWB-wise annexure", "Tariff by zone & slab; contractual discount then FSC % (monthly revised)", "ODA, Sunday, FOV/carrier's risk, heavy-piece, DG", "E-invoice (IRN) required – courier is not in the GTA exclusion"]},
  {"id": "vert.courier_express_parcel.ecom_logistics", "name": "E-commerce logistics / 3PL last mile", "notes": "Forward, reverse, RTO, NDR, COD for D2C and marketplace sellers.",
   "billing_specifics": ["Zone A–E slab rates per 500 g", "COD charge max(₹30–50, 1.5–2.5%)", "RTO = forward freight; reverse pickup premium; QC fee", "Weight discrepancy reconciliation with photo-based disputes", "COD remittance cycle D+2/D+7 netted against invoices"]},
  {"id": "vert.courier_express_parcel.shipping_aggregator", "name": "Shipping aggregator (multi-courier platform)", "notes": "Sells multiple carriers' capacity under its own invoice.",
   "billing_specifics": ["Prepaid wallet debits per shipment; monthly tax invoice of wallet usage", "Platform/subscription fee; early COD fee", "Acts as principal (bills 18% on full freight) – not a pure agent"]},
  {"id": "vert.courier_express_parcel.b2b_surface_express", "name": "B2B surface express / heavy parcel", "notes": "Per-kg with min chargeable weight; overlaps PTL.",
   "billing_specifics": ["Per kg with min 10–20 kg; divisor /4500 or CFT×6–10 kg", "Docket, FOV, ODA per kg with min, appointment delivery", "If the operator issues consignment notes as a GTA, GTA rules apply instead (see vert.road_transport_gta)"]},
  {"id": "vert.courier_express_parcel.hyperlocal", "name": "Hyperlocal / same-day intra-city delivery", "notes": "App-based bike/van delivery.", "billing_specifics": ["Base + per km + waiting; 18%", "Platform fee to sellers; rider payouts per order"]},
  {"id": "vert.courier_express_parcel.international_express", "name": "International express (export/import courier)", "notes": "Courier terminals at major airports; CSB filings.",
   "billing_specifics": ["Country-zone slab tariff; FSC; remote area; duties & taxes paid (DTP) and disbursement fee", "CSB-IV/CSB-V for exports; CSB-II/III for imports", "Export benefits only via CSB-V"]},
  {"id": "vert.courier_express_parcel.india_post", "name": "India Post (Speed Post, registered, business parcel, VPP/COD)", "notes": "Department of Posts under Post Office Act 2023.",
   "billing_specifics": ["Weight × distance-band tariff; bulk/contractual customers get discounts and BNPL credit", "18% on Speed Post/parcels; basic mail exempt", "Article numbers in UPU S10 format (EE123456789IN)"]},
  {"id": "vert.courier_express_parcel.angadia", "name": "Angadia (traditional Gujarat/Mumbai courier for parcels, diamonds, documents)", "notes": "Person-to-person carriage by trusted carriers between Gujarat towns and Mumbai.",
   "billing_specifics": ["Per-parcel or % of declared value; handwritten chits", "Courier service at 18% if registered; cash-carrying activity regulated separately (verify)"]}
 ],
 "typical_roles": ["role.service_provider", "role.franchisee", "role.franchisor", "role.aggregator", "role.sub_contractor", "role.ecommerce_seller", "role.ecommerce_operator", "role.transporter"],
 "typical_channels": ["chan.walk_in_counter", "chan.b2b_credit", "chan.b2c_retail", "chan.marketplace", "chan.d2c_website", "chan.export"],
 "hsn_sac": [
  {"code": "9968", "description": "Postal and courier services", "gst_rate_pct": 18, "notes": "", "confidence": "statutory"},
  {"code": "996811", "description": "Postal services incl. post office counter, mail box rental", "gst_rate_pct": 18, "notes": "Basic mail (post card, inland letter, book post, ordinary post < 10 g) exempt.", "confidence": "statutory"},
  {"code": "996812", "description": "Courier services", "gst_rate_pct": 18, "notes": "No GTA option, no RCM.", "confidence": "statutory"},
  {"code": "996813", "description": "Local delivery services", "gst_rate_pct": 18, "notes": "Hyperlocal/same-day.", "confidence": "common_practice"},
  {"code": "996819", "description": "Other delivery services n.e.c.", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
  {"code": "996712", "description": "Customs house agency services (courier clearance)", "gst_rate_pct": 18, "notes": "When billed separately for import/export courier clearance.", "confidence": "common_practice"},
  {"code": "4819", "description": "Cartons, boxes of paper/paperboard (packing material sold)", "gst_rate_pct": 18, "notes": "Rate after GST 2.0 – verify.", "confidence": "verify"}
 ],
 "billing_models": ["bm.chargeable_weight", "bm.tariff_slab", "bm.weight_based", "bm.per_piece", "bm.contract_rate", "bm.commission", "bm.prepaid_recharge", "bm.subscription", "bm.percentage_of_value", "bm.running_account"],
 "header_fields": v.hfields,
 "line_item_fields": v.lfields,
 "charge_elements": v.charges,
 "uses_universal_charges": ["chg.fuel_surcharge", "chg.cod_fee", "chg.insurance_transit", "chg.packing_material", "chg.handling", "chg.delivery_charge", "chg.platform_fee", "chg.convenience_fee", "chg.surcharge", "chg.trade_discount", "chg.quantity_discount", "chg.damage_deduction", "chg.reimbursement_pure_agent", "chg.documentation_fee", "chg.credit_note_adjusted", "chg.advance_adjusted", "chg.round_off", "chg.cgst", "chg.sgst", "chg.utgst", "chg.igst", "chg.tds_income_tax", "chg.gst_tds", "chg.brokerage_commission"],
 "computation_order": steps(
  ("Volumetric weight", "vol_kg = L_cm × B_cm × H_cm / divisor (5000 air/express; 4000–4500 some surface) | CFT × kg_per_cft (6–10)", "volumetric_weight"),
  ("Chargeable weight", "ceil_to_slab(max(actual_kg, vol_kg, min_chargeable_kg), slab_kg) — slab 0.5 kg express, 1 kg heavy/surface", "chargeable_weight"),
  ("Zone", "zone = f(origin_pin, destination_pin): A intra-city, B intra-state/regional, C metro–metro, D rest of India, E special", "zone"),
  ("Slab freight", "first_slab_rate(zone) + ceil((chargeable − first_slab)/slab) × addl_rate(zone)  | heavy: max(kg, min_kg) × per_kg(zone)", "freight_gross"),
  ("Contract discount", "freight_gross × disc% (tier by monthly revenue)", "discount"),
  ("Net freight", "freight_gross − discount", "freight"),
  ("Fuel surcharge", "freight × fsc%/100 (base as per contract)", "fsc"),
  ("Shipment surcharges", "docket + ODA (max(min, kg × rate)) + special zone + Sunday + time-definite + heavy piece + DG + address correction + NDR reattempts", "surcharges"),
  ("Value-based", "FOV/insurance = max(min, declared_value × pct)", "fov"),
  ("COD", "max(flat_min, cod_amount × cod_pct) on delivered COD shipments (reversed on RTO if contract says)", "cod_charge"),
  ("Returns", "RTO = forward_freight × rto% (+FSC); reverse = reverse slab rate + QC fee", "returns"),
  ("Adjustments", "weight discrepancy = freight(applied wt) − freight(declared wt) (+FSC)", "adjustments"),
  ("Taxable value", "freight + fsc + surcharges + fov + cod_charge + returns + adjustments", "taxable_value"),
  ("GST", "taxable_value × 18%: CGST+SGST if supplier state = POS else IGST", "gst"),
  ("Pure-agent items", "duties & taxes paid on behalf at actuals (outside taxable value)", "reimb"),
  ("Invoice total", "taxable_value + gst + reimb ± round_off", "invoice_total"),
  ("Settlement", "net_payable = invoice_total − TDS(194C on taxable) ; COD remittance = Σ COD collected − agreed offsets", "net_payable")
 ),
 "documents": [
  {"doc": "doc.courier_docket", "when": "Every shipment: AWB/docket with shipper, consignee, pieces, weight, payment mode, COD amount", "mandatory": True},
  {"doc": "doc.tax_invoice", "when": "Courier's invoice: per docket at counter (receipt-cum-invoice) or monthly consolidated for accounts; shipper's goods invoice travels with parcel", "mandatory": True},
  {"doc": "doc.e_invoice_irn", "when": "Courier companies with AATO > ₹5 cr must e-invoice B2B bills (no GTA-style exclusion)", "mandatory": False},
  {"doc": "doc.e_way_bill", "when": "Goods value > ₹50,000 (state intra limits vary); courier updates Part B; e-commerce consignments included", "mandatory": False},
  {"doc": "doc.pod", "when": "Delivery scan/signature/OTP; e-POD; drives COD remittance", "mandatory": True},
  {"doc": "doc.statement_of_account", "when": "Monthly AWB-wise annexure, wallet ledger, COD remittance statement", "mandatory": False},
  {"doc": "doc.credit_note", "when": "Weight-dispute reversal, lost shipment freight refund, rate correction", "mandatory": False},
  {"doc": "doc.debit_note", "when": "Weight discrepancy supplementary charges", "mandatory": False},
  {"doc": "doc.marketplace_settlement", "when": "Marketplace-fulfilled shipping fees deducted from seller payout", "mandatory": False},
  {"doc": "doc.shipping_bill", "when": "Courier exports filed as CSB-IV/CSB-V at courier terminal", "mandatory": False},
  {"doc": "doc.bill_of_entry", "when": "Courier imports filed as CSB-I/II/III (courier bill of entry)", "mandatory": False},
  {"doc": "doc.cash_receipt", "when": "Counter cash collection; COD collected by delivery boy", "mandatory": False},
  {"doc": "doc.tds_certificate", "when": "Corporate customers deducting 194C; company deducting 194H/194C from franchisees", "mandatory": False},
  {"doc": "doc.receipt_voucher", "when": "Wallet recharge / advance by e-commerce seller", "mandatory": False}
 ],
 "document_flows": [
  {"name": "Corporate account shipment", "flow": ["doc.courier_docket", "doc.e_way_bill", "doc.pod", "doc.tax_invoice", "doc.e_invoice_irn", "doc.statement_of_account", "doc.tds_certificate"]},
  {"name": "E-commerce COD forward + RTO", "flow": ["doc.receipt_voucher", "doc.courier_docket", "doc.pod", "doc.statement_of_account", "doc.tax_invoice", "doc.debit_note", "doc.credit_note"], "notes": "Wallet recharge → label → delivery/RTO → COD remittance statement → monthly invoice → weight-discrepancy debit / dispute credit."},
  {"name": "Counter walk-in", "flow": ["doc.courier_docket", "doc.cash_receipt", "doc.pod"]},
  {"name": "Export courier", "flow": ["doc.commercial_invoice", "doc.courier_docket", "doc.shipping_bill", "doc.pod", "doc.tax_invoice"]}
 ],
 "taxes": [
  {"tax": "tax.gst.cgst", "when": "Intra-state courier supply", "notes": "9%"},
  {"tax": "tax.gst.sgst", "when": "Intra-state courier supply", "notes": "9%"},
  {"tax": "tax.gst.utgst", "when": "Intra-UT", "notes": "9%"},
  {"tax": "tax.gst.igst", "when": "Inter-state (POS = registered recipient location; unregistered → where goods handed over)", "notes": "18%"},
  {"tax": "tax.gst.tds_sec51", "when": "Govt/PSU customers, contract > ₹2.5 L", "notes": "2%"},
  {"tax": "tax.it.tds", "when": "Payers of courier bills / company paying franchisees", "notes": "it_1961: 194C (courier charges, delivery payouts), 194H (franchise commission); it_2025: s.393(1) Table (verify sl. nos.)"},
  {"tax": "tax.customs.igst_import", "when": "Courier imports – duties & taxes paid on behalf", "notes": "Pure-agent recovery"},
  {"tax": "tax.customs.bcd", "when": "Courier imports (CSB-III dutiable)", "notes": "Merit/flat rate per courier regulations – verify"}
 ],
 "compliance": v.comps,
 "scale_variations": {
  "scale.nano": "Neighbourhood franchise counter or angadia: rate card on the wall, brand docket filled by hand, cash/UPI; counter often unregistered and the brand's docket shows GST-inclusive price; weight on a small spring/digital scale with no volumetric check; packing box ₹20–50 extra; monthly commission statement from the franchisor; khata for regular local shops.",
  "scale.micro": "Registered franchisee or small regional courier (e.g. single-state network): Tally/Busy invoices for corporate locals, docket books, monthly AWB annexure in Excel; D2C sellers on aggregators with prepaid wallets.",
  "scale.small": "Regional courier with own hubs; software-generated dockets; corporate rate contracts with FSC; e-way bill integration; delivery franchise payouts.",
  "scale.medium": "Multi-state express/e-com logistics player: API label generation, zone engines, automated weight capture (DWS machines) → discrepancy billing, COD reconciliation, e-invoicing.",
  "scale.large": "National express carrier: ERP billing, monthly FSC notifications, customer portals, multi-GSTIN, e-invoice IRN for all B2B, SLA credits.",
  "scale.enterprise_listed": "Listed express/e-commerce logistics companies and India Post: segment billing (express, PTL, supply chain), Ind-AS revenue on delivery, COD float management, aggregator/marketplace contracts with rate cards per lane and weight dispute automation."
 },
 "role_variations": {
  "role.service_provider": "Courier company billing customers 18%; pays franchisee commissions/payouts with TDS.",
  "role.franchisee": "Books on brand dockets, collects cash, deposits to company; invoices commission (18% if registered); TDS 194H/194C deducted by company.",
  "role.franchisor": "Courier brand owning dockets/network; bills franchise fee; settles commissions.",
  "role.aggregator": "Shipping aggregator acting as principal: buys capacity from carriers, bills sellers 18% on full shipping value plus platform fees; remits COD.",
  "role.ecommerce_seller": "Pays forward/RTO/reverse freight; claims ITC; disputes weight discrepancies; receives COD remittances.",
  "role.ecommerce_operator": "Marketplace-run logistics deducts shipping fees from seller settlements (18%); TCS u/s 52 is on the seller's sales value, not on logistics fees.",
  "role.sub_contractor": "Last-mile delivery partner paid per shipment.",
  "role.transporter": "Line-haul trucker/airline carrying courier bags – B2B input to courier (GTA 5%/18% or air freight 18%)."
 },
 "state_variations": [
  sv("state.AS", "Zone E special: higher slabs, ODA in many PINs; Guwahati is the NE hub for courier bags.", ["zone E", "NE surcharge"]),
  sv("state.AR", "Zone E; many PINs ODA/airlift-only; prepaid-only lanes common.", ["zone E"]),
  sv("state.NL", "Zone E; limited COD serviceability.", ["zone E"]),
  sv("state.MN", "Zone E; frequent service suspensions during disturbances → NDR/RTO spikes.", ["zone E"]),
  sv("state.MZ", "Zone E; air via Lengpui or road via Silchar.", ["zone E"]),
  sv("state.TR", "Zone E; Agartala air hub.", ["zone E"]),
  sv("state.ML", "Zone E; Shillong via Guwahati.", ["zone E"]),
  sv("state.SK", "Zone E/special; via Siliguri; landslide disruptions.", ["zone E"]),
  sv("state.JK", "Zone E special; some carriers restrict COD/high-value; winter disruptions (verify current carrier policies).", ["zone E", "J&K surcharge"], "verify"),
  sv("state.LA", "Special zone; air-lift via Leh; very limited serviceability.", ["special zone"]),
  sv("state.AN", "Air/sea only; island surcharge; heavy parcels via ship (long transit).", ["island surcharge"]),
  sv("state.LD", "Extremely limited courier serviceability; India Post primary.", []),
  sv("state.GJ", "Angadia networks (Surat–Mumbai–Ahmedabad) for diamonds, documents, parcels; strong regional couriers; textile parcel volume from Surat.", ["angadia", "aangadiya"]),
  sv("state.MH", "Mumbai metro hub (Bhiwandi e-com sortation); angadia links to Gujarat; 'kurier' slang.", ["angadia"]),
  sv("state.DL", "Metro zone; NCR mega hubs (Gurugram/Bilaspur in HR) – e-com sortation.", []),
  sv("state.HR", "Large e-commerce sortation centres in Gurugram/Bilaspur; intra-NCR counted as zone A/B by some carriers.", []),
  sv("state.KA", "Bengaluru metro; strong regional couriers in south.", ["kooriyar"]),
  sv("state.TN", "Strong regional couriers across TN towns; Tamil 'anjal' for post.", ["anjal", "kooriyar"]),
  sv("state.KL", "High Gulf-diaspora international courier volume; Kerala regional networks.", []),
  sv("state.WB", "Kolkata metro; gateway to NE (zone E) for surface lanes.", ["daak", "courier"]),
  sv("state.TS", "Hyderabad metro; e-com hubs.", []),
  sv("state.UP", "Large rest-of-India volume; Noida/Lucknow hubs.", ["dak"]),
  sv("state.RJ", "Jaipur handicraft/jewellery D2C shippers (high declared values → FOV/insurance).", []),
  sv("state.PB", "Ludhiana B2B surface express (hosiery, parts).", []),
  sv("state.HP", "Hilly ODA PINs; seasonal road closures in Lahaul-Spiti/Kinnaur.", []),
  sv("state.UK", "Hilly ODA PINs; char-dham season disruptions.", []),
  sv("state.GA", "Mostly regional zone; tourism-season same-day demand.", []),
  sv("state.PY", "Puducherry has a legislature → SGST (not UTGST) on intra-UT bills; lanes priced with the TN region.", [], "common_practice"),
  sv("state.CH", "UT without legislature → CGST + UTGST for intra-UT courier bills.", ["UTGST"], "statutory"),
  sv("state.DH", "UT (DNH & DD) → CGST + UTGST intra-UT.", ["UTGST"], "statutory")
 ],
 "regional_terms": [
  rt("courier / kooriyar / kuriyar", "hi_latn", c("freight_first_slab")), rt("dak / daak", "hi_latn", c("speed_post_article")), rt("speed post / spid post", "hi_latn", c("speed_post_article")),
  rt("rajistri / registry", "hi_latn", c("speed_post_article"), "registered post"), rt("lifafa", "hi_latn", c("freight_document_flat"), "envelope"), rt("chitthi", "hi_latn", c("freight_document_flat")),
  rt("wapsi / vapas", "hi_latn", c("rto_charge")), rt("vajan farak", "hi_latn", c("weight_discrepancy")), rt("nakad vasooli", "hi_latn", c("cod_charge")),
  rt("angadia / aangadiya", "gu_latn", "vert.courier_express_parcel.angadia"), rt("anjal", "ta_latn", c("speed_post_article"), "post"), rt("VPP", "en", c("vpp_cod_postal")),
  rt("dox / non-dox", "en", f("content_type")), rt("ROI", "en", f("zone"), "rest of India"), rt("NDR", "en", c("ndr_reattempt"), "non-delivery report"),
  rt("RVP", "en", c("reverse_pickup")), rt("dead weight", "en", f("actual_weight")), rt("dim weight", "en", f("volumetric_weight")), rt("FSC", "en", c("fuel_surcharge_pct")),
  rt("packing ka paisa / dabba", "hi_latn", c("packing_material_sale"))
 ],
 "detection_signals": {
  "strong": ["AWB / docket no + chargeable weight + zone", "volumetric weight", "COD charges", "RTO", "fuel surcharge %", "ODA", "first 500 g / additional 500 g", "SAC 996812", "reverse pickup", "weight discrepancy", "Speed Post article no (S10)"],
  "medium": ["dox / non-dox", "zone A/B/C/D/E", "metro / ROI / special zone", "NDR", "consignee", "FOV"],
  "weak": ["courier", "parcel", "delivery", "pickup"],
  "hsn_prefixes": ["9968", "996811", "996812", "996813", "996819"],
  "units": ["unit.kilogram", "unit.gram", "unit.piece", "unit.centimetre", "unit.cubic_foot"],
  "regex": {
   "bluedart_awb": "\\b\\d{11}\\b",
   "delhivery_waybill": "\\b\\d{13,14}\\b",
   "dtdc_cn": "\\b[A-Z]{1,2}\\d{8,10}\\b",
   "upu_s10": "\\b[A-Z]{2}\\d{8}\\d[A-Z]{2}\\b",
   "upu_s10_check": "weights 8,6,4,2,3,5,9,7 on the 8 serial digits; c = 11 − (Σ mod 11); c=10→0, c=11→5",
   "pin": "\\b[1-9]\\d{5}\\b",
   "slab": "(?i)(first|addl?\\.?|additional|every)\\s*(250|500)\\s*g",
   "vol_formula": "(?i)\\d+(\\.\\d+)?\\s*[x×*]\\s*\\d+(\\.\\d+)?\\s*[x×*]\\s*\\d+(\\.\\d+)?\\s*/\\s*(4000|4500|5000|6000)"
  },
  "negative": ["consignment note GTA", "per MT", "lorry", "bill of lading", "MAWB", "container"]
 },
 "validation_rules": v.rules,
 "example_invoices": [],
 "edge_cases": [
  "Volumetric weight exceeds actual for light bulky items (pillows, shoe boxes) – chargeable is volumetric; sellers often declare dead weight only → discrepancy charges later.",
  "Rounding: 1.01 kg chargeable on 500 g slabs = 1.5 kg (two additional slabs).",
  "COD charge on RTO shipment – many contracts reverse it; RTO freight still charged (often 100% of forward).",
  "Courier is not a GTA even if it carries goods by road – 18% always; but a B2B 'surface express' operator issuing GTA consignment notes may legitimately charge GTA 5% RCM – read the document title and SAC.",
  "Franchise counter collects GST-inclusive price on brand docket while itself unregistered – the brand is the supplier; counter must not issue its own tax invoice.",
  "Aggregator acting as principal bills full shipping value with 18% GST; if it claims to be a pure agent, rule 33 conditions (contract, separate disclosure, recipient's liability) must all be met.",
  "Marketplace shipping fee deducted in settlement carries GST invoice from marketplace; TCS 0.5% (sec 52) applies on seller's net taxable sales, not on these fees.",
  "Export via courier for exporters wanting incentives must use CSB-V (value cap per consignment – verify); CSB-IV gives no export benefits.",
  "International courier billed by an Indian carrier to an Indian shipper: POS = destination outside India (sec 12(8) proviso) → IGST 18% even if both in same state (verify).",
  "Weight-discrepancy credit notes after 30 Nov of next FY cannot reduce output GST.",
  "India Post Speed Post bills have 18% GST but post cards/inland letters/book post are exempt – a mixed postal bill has taxable and exempt lines.",
  "COD cash collected > ₹2 lakh from one consignee in a day would breach 269ST-type limits – carriers cap COD per shipment.",
  "Zone definitions differ by carrier (some count Chandigarh–Mohali–Panchkula as one city, NCR as zone A) – do not hard-code.",
  "Chandigarh, DNH&DD, Ladakh, A&N, Lakshadweep are UTs without legislature → CGST + UTGST intra-UT; Delhi, Puducherry, J&K use SGST."
 ],
 "related_verticals": ["vert.road_transport_gta", "vert.air_freight_cargo", "vert.ecommerce_marketplace_seller", "vert.warehousing_cold_storage_3pl", "vert.import_export_trade"],
 "sources_to_verify": [
  "CBIC Notification 11/2017-CTR as amended (courier 18%) and GST 2.0 rate notifications (Sep 2025)",
  "CBIC Notification 12/2017-CTR – exemption for road transport excludes courier agency; Department of Posts basic mail exemption",
  "Courier Imports and Exports (Electronic Declaration and Processing) Regulations 2010 – CSB forms and CSB-V value cap",
  "Post Office Act 2023 and India Post Speed Post tariff (current weight/distance bands)",
  "E-invoice applicability for courier companies (not in GTA exclusion)",
  "IGST Act sec 12(8) proviso and sec 13 (POS for courier/transport of goods to outside India)",
  "Income-tax Act 2025 s.393 table – contractor and commission entries",
  "Carrier FSC notifications (monthly) and zone/ODA PIN lists",
  "UPU S10 standard for article identifiers"
 ]
}

v.comp("courier_registration_gst", "GST registration of courier / franchisee", "Turnover > ₹20 L (₹10 L Manipur, Mizoram, Nagaland, Tripura); inter-state services do not force registration below threshold",
       "Franchisee below threshold may stay unregistered; brand remains supplier on its dockets.", "statutory")
v.comp("e_invoice", "E-invoicing for courier companies", "AATO > ₹5 cr; B2B invoices", "IRN/QR on B2B invoices; report within 30 days if AATO ≥ ₹10 cr; courier not excluded like GTA.", "statutory")
v.comp("eway_bill", "E-way bill for courier consignments", "Goods value > ₹50,000 (inter-state)", "Consignor/e-commerce operator/courier may generate; courier updates Part B; validity 200 km/day.", "statutory")
v.comp("courier_customs", "Courier customs (CSB) filings", "International courier import/export at notified courier terminals",
       "Authorised courier registered under Courier Imports and Exports (Electronic Declaration and Processing) Regulations 2010 files CSB-I..V; KYC of exporters/importers; CSB-V for commercial exports with benefits (value cap – verify).", "verify")
v.comp("prohibited_items", "Prohibited / restricted items", "Every booking", "Carrier lists (cash, bullion, narcotics, arms); DG under IATA for air express; liquids/batteries surface-only per carrier.", "common_practice")
v.comp("tds", "TDS on courier & franchise payments", "Payments above thresholds", "194C 1%/2% on courier/delivery payouts; 194H 2% on franchise commission (it_2025 s.393 Table – verify sl. nos.).", "verify")
v.comp("cod_cash_limits", "COD cash handling", "COD collections", "Per-shipment COD caps; cash receipt ≥ ₹2 L from one person prohibited (269ST, 1961 Act – verify 2025 equivalent).", "verify")
v.comp("post_office_act", "Post Office Act 2023", "Department of Posts services", "Replaced Indian Post Office Act 1898; governs postal services and tariffs.", "statutory")

v.rule("vol_weight", "volumetric_weight = L×B×H/divisor (±0.01 kg); divisor ∈ {4000, 4500, 5000} or CFT method", "error")
v.rule("chargeable_max", "chargeable_weight = ceil_to_slab(max(actual, volumetric)) ; never < actual", "error")
v.rule("slab_freight", "freight = first_slab_rate + ceil((chargeable − first_slab)/slab) × addl_rate (±₹1)", "error")
v.rule("fsc_pct", "FSC = (freight − discount) × fsc% (±₹1); FSC not applied on GST/COD unless contract", "warn")
v.rule("cod_min", "COD charge = max(flat_min, cod_amount × pct) only on COD shipments", "error")
v.rule("rto_eq_forward", "RTO charge ≤ forward freight × contract rto% (typically 100%)", "warn")
v.rule("gst_18", "Courier tax = 18% of taxable value; no 5% and no RCM legend on courier invoices", "error")
v.rule("igst_cgst", "IGST if supplier state ≠ POS; CGST+SGST/UTGST otherwise", "error")
v.rule("zone_consistency", "zone matches origin/destination PIN mapping (zone E only for NE/J&K/LA/AN/LD PINs)", "warn")
v.rule("awb_unique", "AWB unique across invoices; each AWB billed once for forward (RTO/reverse separate lines)", "warn")
v.rule("s10_check", "India Post article no. passes UPU S10 check digit", "warn")
v.rule("ewb_threshold", "declared_value > 50000 → ewaybill_no present", "warn")
v.rule("discrepancy_positive", "weight discrepancy charge > 0 only if applied weight slab > declared weight slab", "warn")
v.rule("tds_base", "TDS on taxable value excluding GST and excluding pure-agent duties", "info")

data["validation_rules"] = v.rules
data["compliance"] = v.comps

data["example_invoices"] = [
 {"title": "Franchise counter walk-in parcel – Indore → Pune (handwritten docket, GST-inclusive)", "scale": "scale.nano", "state": "state.MP",
  "header": {"awb_no": "Z51234567", "service_type": "surface_express", "origin_pin": "452001", "destination_pin": "411001", "zone": "D_rest_of_india", "payment_mode": "prepaid_cash", "counter": "unregistered franchise counter booking on brand docket", "supplier_of_record": "courier brand (registered, GSTIN 23…)"},
  "lines": [
   {"field": f("actual_weight"), "value": 1.2}, {"field": f("chargeable_weight"), "desc": "1.2 kg → next 0.5 kg slab", "value": 1.5},
   {"charge": c("freight_first_slab"), "desc": "first 500 g", "amount": 90},
   {"charge": c("freight_additional_slab"), "desc": "2 × additional 500 g @ ₹70", "qty": 2, "rate": 70, "amount": 140}],
  "totals": {"taxable_value": 230, "gst_18_pct": 41.40, "cgst_9": 20.70, "sgst_9": 20.70, "round_off": -0.40, "collected_cash": 271},
  "notes": "Counter wrote '₹271 incl GST' on the docket customer copy. Unregistered customer → POS = MP (where goods handed over) → CGST+SGST. Counter later earns 30% booking commission (₹69) from the brand. Box sold for ₹30 extra was not written on the docket – missing revenue in informal counters."},
 {"title": "D2C seller monthly aggregator invoice extract – Jaipur → Guwahati COD + RTO", "scale": "scale.micro", "state": "state.RJ",
  "header": {"invoice_no": "SR/HR/26-27/118842", "supplier": "shipping aggregator (GSTIN 06…, Haryana)", "recipient": "Jaipur D2C seller (GSTIN 08…)", "pos": "state.RJ", "period": "Nov 2026"},
  "lines": [
   {"awb": "1490811234567", "desc": "Forward COD, zone E; 30×25×10 cm → vol 1.5 kg vs actual 0.8 kg → chg 1.5 kg; ₹70 + 2 × ₹65", "charge": c("freight_first_slab"), "amount": 200},
   {"awb": "1490811234567", "charge": c("cod_charge"), "desc": "max(₹40, 2% × ₹1,499 = ₹29.98)", "amount": 40},
   {"awb": "1490811239981", "charge": c("freight_first_slab"), "desc": "Forward, zone E, 1.0 kg: ₹70 + ₹65", "amount": 135},
   {"awb": "1490811239981", "charge": c("rto_charge"), "desc": "RTO = 100% of forward; COD charge reversed", "amount": 135}],
  "totals": {"taxable_value": 510, "igst_18": 91.80, "invoice_total": 601.80, "cod_collected_and_remitted": 1499},
  "notes": "Supplier HR, registered recipient RJ → IGST. Rates are aggregator wallet rates (all-inclusive of FSC). A later weight-discrepancy debit (applied 2 kg vs declared 1.5 kg) would add ₹65 + GST unless disputed with photos."},
 {"title": "Corporate monthly express invoice – Mumbai, contract discount + FSC + ODA + FOV", "scale": "scale.large", "state": "state.MH",
  "header": {"invoice_no": "BOM/26-27/E/045512", "irn": "present (e-invoice)", "customer_account_code": "MUM204417", "billing_period": "01-11-2026 to 30-11-2026", "customer": "Mumbai pharma distributor (GSTIN 27…)", "shipments": 420},
  "lines": [
   {"charge": c("freight_first_slab"), "desc": "Tariff freight for 420 AWBs (annexure)", "amount": 128400},
   {"charge": c("volume_discount"), "desc": "10% contract discount", "amount": -12840},
   {"charge": c("fuel_surcharge_pct"), "desc": "32% × ₹1,15,560", "amount": 36979.20},
   {"charge": c("oda_charge"), "desc": "6 ODA shipments × ₹250", "amount": 1500},
   {"charge": c("carriers_risk_insurance"), "desc": "0.2% × declared ₹12,50,000", "amount": 2500},
   {"charge": c("sunday_holiday_delivery"), "desc": "3 × ₹500", "amount": 1500}],
  "totals": {"taxable_value": 158039.20, "cgst_9": 14223.53, "sgst_9": 14223.53, "round_off": -0.26, "invoice_total": 186486, "tds_194c_2pct": 3161, "net_payable": 183325},
  "notes": "FSC applied after discount. TDS on taxable value excluding GST (₹1,58,039.20 × 2% = ₹3,160.78 → ₹3,161)."},
 {"title": "B2B surface express – Ludhiana → Chennai, 3 cartons, divisor 4500", "scale": "scale.small", "state": "state.PB",
  "header": {"awb_no": "LDH70045123", "service_type": "b2b_heavy_surface", "declared_value": 60000, "ewaybill_no": "031234567890", "payment_mode": "credit_account", "customer": "Ludhiana hosiery exporter (GSTIN 03…)", "consignee": "Chennai buyer"},
  "lines": [
   {"field": f("volumetric_weight"), "desc": "3 × 60×50×40/4500 = 3 × 26.67", "value": 80.0},
   {"field": f("chargeable_weight"), "desc": "max(actual 60, vol 80, min 10)", "value": 80},
   {"charge": c("freight_per_kg_heavy"), "desc": "80 kg × ₹18", "amount": 1440},
   {"charge": c("docket_charge"), "amount": 100},
   {"charge": c("fuel_surcharge_pct"), "desc": "15% × ₹1,440", "amount": 216},
   {"charge": c("fov_owners_risk"), "desc": "0.1% × ₹60,000 = ₹60 → min ₹100", "amount": 100}],
  "totals": {"taxable_value": 1856, "cgst_9": 167.04, "sgst_9": 167.04, "round_off": -0.08, "invoice_total": 2190},
  "notes": "Billed by the carrier's Punjab GSTIN to the registered Punjab account holder → POS PB → CGST+SGST although goods go to TN (POS follows the registered recipient, not the destination). If billed from a central billing GSTIN in another state, IGST applies – always check the supplier GSTIN state."},
 {"title": "Franchisee monthly commission invoice to courier brand – Lucknow", "scale": "scale.micro", "state": "state.UP",
  "header": {"invoice_no": "FR/LKO/26-27/011", "franchisee": "registered franchisee (GSTIN 09…)", "franchisor": "courier brand UP GSTIN (09…)", "period": "Nov 2026"},
  "lines": [
   {"charge": c("franchisee_commission"), "desc": "30% × booking revenue ₹2,40,000", "amount": 72000},
   {"charge": c("delivery_franchise_payout"), "desc": "1,850 delivered × ₹12", "qty": 1850, "rate": 12, "amount": 22200}],
  "totals": {"taxable_value": 94200, "cgst_9": 8478, "sgst_9": 8478, "invoice_total": 111156, "tds_194h_2pct_on_commission": 1440, "tds_194c_1pct_on_payout": 222, "net_received": 109494},
  "notes": "Franchisee is a proprietor (individual) → 194C at 1%. Docket stock purchased and cash deposits are settled through a separate running account."}
]

ver = write("courier_express_parcel", data)
print("\n".join(ver))
