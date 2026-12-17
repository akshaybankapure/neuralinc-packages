import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/generators/bed"))
from lib import *

v = V("warehousing_cold_storage_3pl")
c, f = v.c, v.f
W = ["role.service_provider", "role.landlord"]
P3 = ["role.service_provider", "role.contractor"]
AGRI = "Storage/warehousing, loading, unloading and packing of agricultural produce are exempt (Notification 12/2017-CTR, agri-produce entries); other goods 18% (SAC 996729; refrigerated 996721)."
STO_TT = "18% (SAC 996729 general, 996721 refrigerated, 996722 bulk liquid/gas). Exempt where the goods are agricultural produce (and the later-added list incl. rice, pulses, cereals, tea, coffee, jaggery, copra, spices, raw cotton/jute – verify exact list)."

# ---------------- header fields
v.hf("invoice_no", "Warehouse invoice / bill no", "code", req=True, en=["invoice no", "bill no", "storage bill no"], val="≤16 chars unique per FY")
v.hf("billing_period", "Billing period", "string", req=True, en=["period", "billing month", "storage period", "from-to"], al={"hi_latn": ["mahina", "avadhi"]}, ex=["01-11-2026 to 30-11-2026", "Season 2026 (Mar–Nov)"])
v.hf("depositor", "Depositor / client", "string", req=True, en=["depositor", "client", "customer", "party", "bailor"], al={"hi_latn": ["jamakarta", "kisan", "party", "maal wala"], "bn_latn": ["majutdar"]})
v.hf("depositor_type", "Depositor type", "enum", enum=["farmer", "trader", "fpo", "manufacturer", "ecommerce_seller", "importer", "foreign_principal", "govt_agency"],
     en=["farmer", "trader", "FPO", "client type"], val="Farmer/agri-produce deposits drive the GST exemption and cold-store rent caps.")
v.hf("warehouse_code", "Warehouse / cold store name & location", "string", req=True, en=["warehouse", "WH code", "godown", "cold store", "DC", "FC"],
     al={"hi": ["गोदाम", "शीतगृह"], "hi_latn": ["godown", "godam", "cold store", "cold storage", "sheet grih"], "bn_latn": ["himghar", "cold storage"], "pa_latn": ["godaam"]})
v.hf("contract_ref", "Warehousing agreement / SOW ref", "string", en=["agreement", "SOW", "rate card", "contract no", "LOI"])
v.hf("storage_basis", "Storage pricing basis", "enum", enum=["per_sqft_month", "per_pallet_day", "per_pallet_month", "per_cbm_month", "per_bag_season", "per_quintal_month", "per_quintal_season", "per_kg_day", "fixed_monthly", "per_unit_day"],
     req=True, en=["per sq ft", "per pallet", "per CBM", "per bag", "per packet", "per quintal", "per season", "fixed"], al={"hi_latn": ["fi bori", "fi packet", "fi quintal", "sezan"]})
v.hf("committed_area", "Committed / minimum area or pallets", "quantity", en=["committed area", "minimum guarantee", "MG", "min area", "reserved pallets"], val="Shortfall billed if usage < commitment")
v.hf("chamber_no", "Chamber / rack / floor / location", "string", en=["chamber", "rack", "bay", "floor", "location", "zone"], al={"hi_latn": ["chamber", "kothri", "khana", "manzil"], "bn_latn": ["ghar", "chamber"]})
v.hf("temperature_range", "Temperature regime", "enum", enum=["ambient", "air_conditioned_15_25", "chiller_2_8", "chiller_0_4", "frozen_minus18", "deep_frozen_minus25", "controlled_atmosphere", "potato_2_4"],
     en=["temperature", "temp", "°C", "frozen", "chilled", "CA store"], ex=["2-8°C", "-18°C", "CA"])
v.hf("season", "Storage season", "string", en=["season", "sezan", "crop year"], al={"hi_latn": ["sezan", "season", "fasal"]}, val="Potato season typically Feb/Mar loading to Oct/Nov lifting; rent charged for full season irrespective of early lifting (verify state rules).")
v.hf("commodity", "Commodity / goods stored", "string", req=True, en=["commodity", "goods", "item", "produce"], al={"hi_latn": ["maal", "jins", "aloo", "fasal"]})
v.hf("agri_produce_flag", "Agricultural-produce (GST-exempt) flag", "boolean", en=["agri produce", "exempt storage"], val="True only for produce with no processing beyond what a cultivator usually does.")
v.hf("wdra_reg_no", "WDRA registration number", "code", en=["WDRA reg no", "warehouse registration", "accreditation no"], val="Needed to issue negotiable warehouse receipts (NWR/e-NWR).")
v.hf("receipt_no", "Warehouse receipt / cold store receipt (bond) number", "code", en=["WR no", "NWR", "e-NWR", "receipt no", "bond no", "cold store receipt"], al={"hi_latn": ["rasid", "raseed", "amad parchi", "bond"], "bn_latn": ["bond", "rasid"]},
     val="e-NWR id issued via repository (NERL/CCRL); physical cold-store 'bond' in WB/UP.")
v.hf("bond_licence", "Customs bonded warehouse licence / MOOWR permission", "code", en=["bond licence", "section 58 licence", "MOOWR", "section 65 permission", "private bonded warehouse"])
v.hf("ftwz_unit", "FTWZ / SEZ unit details (LoA)", "string", en=["FTWZ", "SEZ unit", "LOA no", "free trade warehousing zone"])
v.hf("into_bond_be", "Into-bond bill of entry no / date", "code", en=["into bond BE", "warehousing bill of entry", "BE for warehousing", "ex-bond BE"], val="Bill of entry for warehousing (into-bond) and ex-bond BE on clearance.")
v.hf("insurance_ref", "Stock insurance policy ref / who insures", "string", en=["insurance", "fire policy", "stock insurance", "SFSP", "burglary"], val="client-insured | warehouse-insured (recovered)")
v.hf("meter_reading", "Electricity sub-meter opening/closing (kWh)", "quantity", unit="unit.kwh", en=["meter reading", "kWh", "units consumed", "sub meter"])
v.hf("client_gstin", "Client GSTIN / place of supply", "code", en=["GSTIN", "place of supply", "POS"], val="Immovable-property-linked storage: POS = location of warehouse (IGST sec 12(3)) – verify for 3PL bundles.")
v.hf("payment_terms", "Payment terms / credit days", "string", en=["payment terms", "credit days", "due date"])

# ---------------- line item fields
v.lf("sku", "SKU / item code", "code", en=["SKU", "item code", "material code", "article"])
v.lf("item_desc", "Item / commodity description", "string", req=True, en=["description", "item", "commodity"], al={"hi_latn": ["maal ka naam", "jins"]})
v.lf("goods_hsn", "HSN of goods stored", "code", en=["HSN"], val="Used to decide agri-produce exemption (e.g. 0701 potato, 0808 apple, 1001 wheat) vs taxable storage.")
v.lf("lot_no", "Lot / batch / marka", "code", en=["lot no", "batch", "marka", "mark", "lot"], al={"hi_latn": ["marka", "lot", "nishan"]})
v.lf("expiry", "Expiry / best before", "date", en=["expiry", "BBD", "exp"])
v.lf("inward_date", "Inward / deposit date", "date", en=["inward date", "GRN date", "date of deposit", "amad"], al={"hi_latn": ["amad", "jama tarikh", "bharai"]})
v.lf("outward_date", "Outward / withdrawal date", "date", en=["outward date", "dispatch date", "withdrawal", "nikasi"], al={"hi_latn": ["nikasi", "nikaasi", "uthaan"]})
v.lf("days_stored", "Days stored", "quantity", unit="unit.day", en=["days", "storage days", "no of days"])
v.lf("qty_units", "Quantity (units/cases)", "quantity", unit="unit.unit_generic", en=["qty", "cases", "units", "cartons", "nos"])
v.lf("bags", "Bags / packets", "quantity", unit="unit.bag", en=["bags", "packets", "sacks"], al={"hi": ["बोरी", "कट्टा"], "hi_latn": ["bori", "katta", "packet", "paket", "gaddi"], "bn_latn": ["bosta", "packet"], "pa_latn": ["bori"]}, ex=["400 packets of 50 kg"])
v.lf("bag_weight", "Standard bag weight", "quantity", unit="unit.kilogram", en=["bag wt", "packing size"], val="Potato bags commonly 50 kg (older 85–100 kg sacks) – verify per state")
v.lf("weight_qtl", "Weight in quintals", "quantity", unit="unit.quintal", en=["quintal", "qtl", "weight"], al={"hi_latn": ["kuntal", "quintal", "qntl"]}, val="qtl = bags × bag_wt / 100")
v.lf("pallets", "Pallet positions", "quantity", unit="unit.pallet", en=["pallets", "pallet positions", "PP"])
v.lf("pallet_days", "Pallet-days", "quantity", en=["pallet days", "PD"], val="Σ daily closing pallet count over period")
v.lf("cbm", "Volume (CBM)", "quantity", unit="unit.cubic_metre", en=["CBM", "cubic metre", "m3"])
v.lf("sqft", "Area (sq ft)", "quantity", unit="unit.sq_foot", en=["sq ft", "sft", "area"], al={"hi_latn": ["fut", "varg fut"]})
v.lf("opening_stock", "Opening stock", "quantity", en=["opening", "OB"])
v.lf("inward_qty", "Inward quantity", "quantity", en=["inward", "receipt", "GRN qty"])
v.lf("outward_qty", "Outward quantity", "quantity", en=["outward", "dispatch", "issue"])
v.lf("closing_stock", "Closing stock", "quantity", en=["closing", "CB", "balance"], val="opening + inward − outward − damages = closing")
v.lf("orders_lines_units", "Orders / lines / units processed", "quantity", en=["orders", "order lines", "units picked", "shipments"])
v.lf("man_days", "Manpower (heads × days)", "quantity", unit="unit.person", en=["manpower", "headcount", "man days", "FTE"])
v.lf("rate", "Rate", "money", req=True, en=["rate", "tariff"], al={"hi_latn": ["bhav", "bhada dar", "rate"]})
v.lf("rate_basis", "Rate basis (line)", "enum", enum=["per_sqft_month", "per_pallet_day", "per_cbm_month", "per_bag_season", "per_quintal_month", "per_kg_day", "per_case", "per_order", "per_unit", "per_head_month", "per_kwh", "lump_sum"], req=True, en=["per", "basis", "UOM"])
v.lf("amount", "Amount", "money", req=True, en=["amount", "value"])
v.lf("gst_rate_line", "GST rate (line)", "percent", en=["GST %", "tax rate"], val="0 (exempt agri storage) or 18")
v.lf("chamber_temp", "Chamber temperature log", "string", en=["temp log", "°C"])

# ---------------- charges
v.ch("storage_sqft_month", "Storage rent – per sq ft per month", "base_value", "Space-based warehouse charge (dedicated/shared), often with minimum area commitment.",
     ["storage charges", "warehouse rent", "per sq ft", "space charges", "godown rent", "area charges"], ["per sq ft", "sqft", "sft", "storage", "godown rent"], ["calc.per_area", "calc.per_time", "calc.minimum_charge"],
     "max(used_sqft, committed_sqft) * rate_per_sqft_month * months",
     al={"hi": ["गोदाम भाड़ा", "किराया"], "hi_latn": ["godown bhada", "godam bhada", "godown kiraya", "kiraya"], "mr_latn": ["godown bhade"], "gu_latn": ["godown bhadu"], "ta_latn": ["kidangu vaadagai"], "te_latn": ["godown kiraya"], "kn_latn": ["godown baadige"], "bn_latn": ["godown bhara"]},
     rx=["(?i)per\\s*sq\\.?\\s*(ft|feet)", "(?i)godown\\s*(rent|bhada|kiraya)"], basis=f("sqft"), rng={"INR_per_sqft_month_grade_A_Bhiwandi": [20, 32], "INR_per_sqft_month_tier2": [10, 20]},
     gst="own_rate", rate=18, sac="996729", tnotes=STO_TT + " Bare space let without services = renting of immovable property (SAC 997212, 18%).", conf="common_practice", roles=W, ledger="Warehousing Income", side="cr")
v.ch("storage_pallet", "Storage – per pallet per day/week/month", "base_value", "Pallet-position based storage, usually on pallet-days (daily closing count) or peak pallets.",
     ["per pallet", "pallet storage", "pallet position", "PP charges", "pallet days"], ["pallet", "per pallet", "pallet day", "PP"], ["calc.per_unit", "calc.per_time"],
     "pallet_days * rate_per_pallet_day | peak_pallets * rate_per_pallet_month", rx=["(?i)pallet\\s*(day|position|storage|/\\s*day)"], basis=f("pallet_days"),
     rng={"INR_per_pallet_day_ambient": [8, 20], "INR_per_pallet_day_frozen": [35, 80]}, gst="own_rate", rate=18, sac="996729", tnotes=STO_TT, conf="common_practice", roles=P3)
v.ch("storage_cbm", "Storage – per CBM", "base_value", "Volume-based storage for bulky/LCL cargo (CFS/3PL/FTWZ).", ["per CBM", "cubic metre storage", "volume storage"], ["CBM", "per cbm", "m3"],
     ["calc.per_volume", "calc.per_time"], "cbm * days * rate_per_cbm_day | avg_cbm * rate_per_cbm_month", rx=["(?i)per\\s*c\\.?b\\.?m"], basis=f("cbm"), rng={"INR_per_cbm_month": [250, 700]},
     gst="own_rate", rate=18, sac="996729", tnotes=STO_TT, roles=P3)
v.ch("cold_rent_per_bag_season", "Cold store rent – per bag/packet per season", "base_value", "Seasonal rent for potato and other produce charged per packet (50 kg bag) or per sack for the whole season regardless of early lifting.",
     ["cold store rent", "rent per packet", "rent per bag", "seasonal rent", "storage rent"], ["per packet", "per bag", "season", "cold store", "bhada"], ["calc.per_piece", "calc.flat"],
     "bags * rate_per_bag_season (state-notified ceiling may apply)",
     al={"hi": ["भाड़ा", "किराया"], "hi_latn": ["bhada", "bhadha", "bhaada per packet", "kiraya", "packet bhada", "bori bhada", "cold ka bhada"], "bn": ["ভাড়া"], "bn_latn": ["bhara", "bosta bhara", "packet bhara"], "pa_latn": ["bhaada"]},
     rx=["(?i)(rent|bha+d+h?a|bhara)\\s*(per|/)\\s*(packet|bag|bori|bosta)"], basis=f("bags"), rng={"INR_per_50kg_packet_season_UP_illustrative": [100, 170]},
     gst="exempt", sac="996721", tnotes="Potato and other fresh produce are agricultural produce → cold storage exempt. State governments (UP, WB, Punjab etc.) notify maximum rent per quintal/packet for potato each season – figures here are illustrative only (verify).", conf="verify", roles=W, scales=["scale.nano", "scale.micro", "scale.small"], states=["state.UP", "state.WB", "state.PB", "state.BR", "state.GJ", "state.MP", "state.HR", "state.AS", "state.OD"])
v.ch("cold_rent_per_quintal", "Cold store rent – per quintal per month/season", "base_value", "Weight-based cold storage rent (WB notified per-quintal rate; multi-commodity stores per quintal per month).",
     ["rent per quintal", "per qtl per month", "storage per quintal"], ["per quintal", "per qtl", "quintal"], ["calc.per_weight", "calc.per_time"], "quintals * rate_per_qtl (* months)",
     al={"hi_latn": ["fi quintal bhada", "kuntal bhada"], "bn_latn": ["quintal prati bhara"]}, rx=["(?i)per\\s*(qtl|quintal)"], basis=f("weight_qtl"), rng={"INR_per_qtl_season_potato_illustrative": [150, 300]},
     gst="exempt", sac="996721", tnotes="Exempt for agricultural produce; 18% for processed goods (dry fruits processed, frozen foods, dairy, chocolates, pharma) – verify item-wise.", conf="verify", roles=W)
v.ch("cold_rent_per_kg_day", "Cold/frozen storage – per kg per day/month", "base_value", "Per-kg storage for frozen/processed foods, meat, seafood, dairy, pharma.",
     ["per kg per day", "frozen storage", "per kg storage", "chilled storage"], ["per kg", "frozen", "chilled", "-18"], ["calc.per_weight", "calc.per_time"], "kg * days * rate_per_kg_day",
     rx=["(?i)per\\s*kg\\s*per\\s*(day|month)"], rng={"INR_per_kg_month_frozen": [2.5, 6]}, gst="own_rate", rate=18, sac="996721", tnotes="Processed/frozen goods are not agricultural produce → 18% (verify for frozen fruits & vegetables, fresh fish/meat – fish is rearing produce, but chilled/frozen may be processed).", conf="verify", roles=W)
v.ch("ca_store_charge", "Controlled-atmosphere (CA) store charge", "base_value", "Apple/kiwi/pear storage in CA chambers (HP, J&K, Punjab, Maharashtra), per crate/kg per month or season.",
     ["CA store", "controlled atmosphere", "CA storage", "per crate"], ["CA store", "controlled atmosphere", "crate"], ["calc.per_piece", "calc.per_weight", "calc.per_time"], "crates * rate_per_crate_month | kg * rate",
     rng={"INR_per_kg_month": [0.8, 1.5]}, gst="exempt", sac="996721", tnotes="Fresh fruit = agricultural produce → exempt.", conf="common_practice", roles=W, states=["state.HP", "state.JK", "state.PB", "state.MH", "state.UK"])
v.ch("open_yard_storage", "Open yard / ground rent storage", "base_value", "Open area storage for steel, machinery, vehicles, containers (per sq m/sq ft/day).",
     ["open yard", "ground rent", "open storage", "yard charges"], ["open yard", "ground rent", "yard"], ["calc.per_area", "calc.per_time", "calc.per_unit"], "sqm * days * rate | units * days * rate",
     gst="own_rate", rate=18, sac="996729", tnotes=STO_TT, roles=W)
v.ch("bare_shed_lease", "Bare warehouse lease rent (no services)", "base_value", "Leasing of the building/shed only; client operates. Treated as rent of immovable property.",
     ["lease rent", "warehouse lease", "shed rent", "built-to-suit rent"], ["lease rent", "lease", "shed rent", "BTS"], ["calc.per_area", "calc.flat"], "leased_sqft * rate * months (+ escalation 4–5% p.a. or 15% every 3 years)",
     al={"hi_latn": ["kiraya", "godown ka kiraya"]}, gst="own_rate", rate=18, sac="997212",
     tnotes="Renting of commercial immovable property 18%; RCM by registered tenant if landlord unregistered. TDS 194I 10% (land/building) – it_2025 s.393 Table rent entry (verify sl. no.).", conf="verify", roles=["role.landlord"], ledger="Rent Income", side="cr")
v.ch("minimum_commitment_shortfall", "Minimum area / pallet commitment shortfall", "charge", "Top-up when actual usage is below the committed minimum (MG) in the agreement.",
     ["minimum guarantee", "MG shortfall", "shortfall charges", "minimum billing", "committed area top-up"], ["minimum guarantee", "shortfall", "MG", "minimum"], ["calc.minimum_charge"],
     "max(0, committed_units - used_units) * rate", rx=["(?i)\\bM\\.?G\\.?\\b", "(?i)shortfall"], tnotes="Part of storage consideration → same rate (18% or exempt for agri).", roles=P3)
v.ch("inward_handling", "Inward handling / receiving", "charge", "Unloading, counting, GRN, put-away per case/unit/kg/pallet/vehicle.",
     ["inward handling", "receiving", "inbound handling", "unloading & putaway", "GRN charges"], ["inward", "inbound", "receiving", "putaway"], ["calc.per_unit", "calc.per_weight", "calc.per_piece"],
     "units_in * rate_in | kg_in * rate_per_kg", al={"hi_latn": ["utrai", "utarai", "amad hamali", "chadhai-utrai"]}, rx=["(?i)in(ward|bound)\\s*handling"], rng={"INR_per_case": [2, 8], "INR_per_pallet": [100, 300]},
     gst="own_rate", rate=18, sac="996719", tnotes="Agricultural produce handling (loading/unloading) exempt; otherwise 18%.", roles=P3)
v.ch("outward_handling", "Outward handling / dispatch", "charge", "Picking from bin, staging, loading, dispatch documentation.", ["outward handling", "dispatch", "outbound handling", "loading"],
     ["outward", "outbound", "dispatch"], ["calc.per_unit", "calc.per_weight", "calc.per_piece"], "units_out * rate_out", al={"hi_latn": ["nikasi hamali", "ladai", "laadai"]}, rx=["(?i)out(ward|bound)\\s*handling"],
     rng={"INR_per_case": [2, 8]}, gst="own_rate", rate=18, sac="996719", tnotes="Exempt for agricultural produce.", roles=P3)
v.ch("hamali_per_bag", "Hamali / palledari per bag (cold store & godown)", "charge", "Bag-wise loading into chamber (stacking) and lifting out; often billed per packet in & out.",
     ["hamali", "loading unloading", "stacking", "palledari", "labour charges"], ["hamali", "palledari", "per bag", "chhalai"], ["calc.per_piece"], "bags * (rate_in + rate_out)",
     al={"hi": ["हमाली", "पल्लेदारी"], "hi_latn": ["hamali", "hammali", "palledari", "palledaari", "majdoori", "chhatai"], "mr_latn": ["hamali"], "bn_latn": ["kuli khoroch", "mute"], "pa_latn": ["palledari"]},
     rx=["(?i)\\bham+ali\\b", "(?i)pal+edari"], basis=f("bags"), rng={"INR_per_bag": [3, 12]}, gst="exempt", tnotes="Exempt for agricultural produce; 18% otherwise.", conf="common_practice", roles=W)
v.ch("pick_pack", "Pick & pack (per order / line / unit)", "charge", "E-commerce/B2C fulfilment: pick per line/unit, pack per order incl. invoice print.",
     ["pick and pack", "pick & pack", "fulfilment fee", "order processing", "per order"], ["pick", "pack", "per order", "fulfilment"], ["calc.per_unit", "calc.per_piece"],
     "orders * rate_order + units * rate_unit (+ lines * rate_line)", rx=["(?i)pick\\s*(&|and|n)\\s*pack"], basis=f("orders_lines_units"), rng={"INR_per_order": [8, 25], "INR_per_extra_unit": [1, 4]},
     gst="own_rate", rate=18, sac="996729", tnotes="18% (warehousing/fulfilment bundle).", roles=P3)
v.ch("kitting", "Kitting / bundling / combo making", "charge", "Assembling multiple SKUs into a kit/combo pack.", ["kitting", "bundling", "combo pack", "assembly"], ["kitting", "bundling", "combo"],
     ["calc.per_piece"], "kits * rate_per_kit", rng={"INR_per_kit": [2, 15]}, gst="own_rate", rate=18, roles=P3,
     edges=["If kitting changes the goods into a new product, it may be job work/manufacture – check classification."])
v.ch("labelling", "Labelling / stickering / MRP & barcode tagging", "charge", "Applying MRP, barcode, Legal Metrology or importer stickers.", ["labelling", "stickering", "barcode labelling", "MRP sticker", "tagging"],
     ["label", "sticker", "barcode", "tagging"], ["calc.per_piece"], "units * rate_per_label", rng={"INR_per_unit": [0.5, 2]}, gst="own_rate", rate=18, roles=P3)
v.ch("repacking", "Re-packing / re-palletisation / cartonisation", "charge", "Changing packaging or pallet builds; re-bagging grains.", ["repacking", "repalletisation", "re-bagging", "cartonization"],
     ["repack", "repallet", "rebag"], ["calc.per_piece", "calc.per_unit"], "units * rate", al={"hi_latn": ["dobara packing", "palti", "bori badli"]}, gst="own_rate", rate=18, tnotes="Packing of agricultural produce exempt.", roles=P3)
v.ch("shrink_wrap", "Stretch / shrink wrapping", "charge", "Pallet wrapping incl. film.", ["stretch wrap", "shrink wrap", "pallet wrapping", "wrapping"], ["stretch", "shrink", "wrap"], ["calc.per_unit"], "pallets * rate", rng={"INR_per_pallet": [40, 120]}, roles=P3)
v.ch("bardana_crates", "Bardana / gunny bags / crates / pallets supplied", "charge", "Packing material supplied by warehouse (gunny bags for potato/grain, plastic crates, pallets).",
     ["bardana", "gunny bags", "jute bags", "crates", "pallet hire", "packing material"], ["bardana", "gunny", "crate", "pallet hire"], ["calc.per_piece"], "units * rate",
     al={"hi": ["बारदाना"], "hi_latn": ["bardana", "baardana", "bori", "tat", "khali bori"], "bn_latn": ["bosta", "chot"], "pa_latn": ["bardana"]}, rx=["(?i)\\bbar+dana\\b"],
     gst="own_rate", rate=5, tnotes="Sale of goods: jute/gunny bags 5% (verify HSN 6305), plastic crates 18%; pallet hire 18%. Not part of exempt storage unless incidental.", conf="verify", roles=W)
v.ch("cross_dock", "Cross-docking", "charge", "Receipt and immediate dispatch without storage, per pallet/case/vehicle.", ["cross dock", "cross-docking", "flow through", "transshipment"], ["cross dock", "crossdock"],
     ["calc.per_unit", "calc.per_trip"], "units * rate | vehicles * rate", gst="own_rate", rate=18, sac="996719", roles=P3)
v.ch("vas_qc_inspection", "Quality check / inspection VAS", "charge", "Inward QC, sampling, photo-documentation, serial capture.", ["QC", "quality check", "inspection", "sampling", "serial capture"], ["QC", "inspection", "sampling"],
     ["calc.per_piece", "calc.percent_of_base"], "units * rate", gst="own_rate", rate=18, roles=P3)
v.ch("returns_processing", "Returns / reverse logistics processing", "charge", "Receiving customer returns, grading (A/B/C), restocking or liquidation staging.",
     ["returns processing", "RTO processing", "reverse handling", "refurb staging"], ["returns", "RTO", "reverse"], ["calc.per_piece"], "returns * rate", rng={"INR_per_return": [10, 40]}, gst="own_rate", rate=18, roles=P3)
v.ch("wms_fee", "WMS / system / technology fee", "charge", "Monthly WMS licence or per-transaction tech fee; client portal and integration.",
     ["WMS fee", "system charges", "technology fee", "software fee", "IT charges", "portal fee"], ["WMS", "system fee", "technology"], ["calc.flat", "calc.per_unit"], "fixed_monthly | orders * rate",
     rx=["(?i)\\bW\\.?M\\.?S\\b"], rng={"INR_per_month": [5000, 50000]}, gst="own_rate", rate=18, sac="997331", tnotes="18% (bundled with warehousing or standalone IT service).", roles=P3)
v.ch("edi_integration", "EDI / API integration setup fee", "charge", "One-time integration with client ERP/marketplace.", ["EDI", "integration", "API setup", "onboarding fee"], ["EDI", "integration", "API"],
     ["calc.flat"], "one-time", gst="own_rate", rate=18, roles=P3)
v.ch("manpower_dedicated", "Dedicated manpower (per head per month)", "charge", "Supervisors, pickers, data-entry staff dedicated to client; cost-plus or per-head rate.",
     ["manpower", "dedicated staff", "headcount charges", "labour supply", "FTE"], ["manpower", "per head", "FTE", "staff"], ["calc.per_unit", "calc.per_time"], "heads * rate_per_head_month (or cost * (1 + markup%))",
     al={"hi_latn": ["aadmi", "majdoor", "staff kharcha"]}, basis=f("man_days"), rng={"INR_per_head_month": [16000, 35000], "markup_pct": [8, 15]}, gst="own_rate", rate=18, sac="998519",
     tnotes="If supplied as manpower service: 18% (SAC 9985). Reimbursement of salaries is not pure agent – full value taxable.", conf="common_practice", roles=P3)
v.ch("security_charges", "Security charges", "charge", "Security guards for dedicated warehouse.", ["security", "guard charges", "watch and ward"], ["security", "guard", "watchman"], ["calc.per_unit", "calc.flat"],
     "guards * rate_per_month", al={"hi_latn": ["chowkidar", "chaukidari"]}, gst="own_rate", rate=18, tnotes="Recovered by 3PL as part of bundle → 18%. Security service by non-body-corporate to body corporate is RCM in the 3PL's own purchase.", roles=P3)
v.ch("housekeeping", "Housekeeping / facility management", "charge", "Cleaning, waste disposal.", ["housekeeping", "cleaning", "facility charges"], ["housekeeping", "cleaning"], ["calc.flat"], "monthly fixed", gst="own_rate", rate=18, roles=P3)
v.ch("stock_insurance", "Stock insurance (recovered from client)", "reimbursement", "Fire/burglary (SFSP) insurance of stock arranged by warehouse and recovered pro-rata on value.",
     ["insurance", "stock insurance", "fire insurance", "SFSP", "insurance recovery"], ["insurance", "SFSP", "fire policy"], ["calc.percent_of_base", "calc.actuals"], "avg_stock_value * annual_rate/12 | actual premium share",
     al={"hi_latn": ["bima", "insurance"]}, rng={"pct_of_stock_value_pa": [0.03, 0.15]}, gst="follows_principal",
     tnotes="Pure-agent (rule 33) only if policy is in client's name, client authorises, and amount is separately shown at actuals; otherwise part of storage value (18% or exempt for agri). WDRA/NWR warehouses must insure stock.", conf="verify", roles=P3)
v.ch("electricity_passthrough", "Electricity charges (sub-metered)", "reimbursement", "Electricity recovered on sub-meter units or share of connected load; cold stores often bundle in rent.",
     ["electricity", "power charges", "EB charges", "units consumed", "light bill"], ["electricity", "power", "kWh", "units", "EB"], ["calc.metered", "calc.actuals"], "(closing_kwh - opening_kwh) * tariff_per_kwh",
     al={"hi_latn": ["bijli", "bijli kharcha", "light bill"], "ta_latn": ["current charges", "EB"], "bn_latn": ["current bill"]}, rx=["(?i)(electricity|power|e\\.?b\\.?)\\s*(chg|charges?)", "(?i)\\bkwh\\b"], basis=f("meter_reading"),
     gst="follows_principal", tnotes="Electricity itself is exempt, but when recovered by a warehouse/landlord as part of a composite supply it takes the rate of the principal supply (CBIC clarification – verify); pure-agent only if rule 33 conditions met (separate meter in client's name, actuals).", conf="verify", roles=W)
v.ch("dg_backup", "DG / power backup charges", "charge", "Diesel generator running hours recovered (critical for cold stores).", ["DG charges", "generator", "power backup", "DG set"], ["DG", "generator", "backup"],
     ["calc.per_time", "calc.metered"], "dg_hours * rate_per_hour | dg_kwh * rate", al={"hi_latn": ["generator kharcha", "jenset"]}, gst="follows_principal", roles=W)
v.ch("pest_control_fumigation", "Pest control / fumigation", "charge", "Periodic fumigation (aluminium phosphide/methyl bromide) of grain stocks; pest control.",
     ["fumigation", "pest control", "spraying", "prophylactic treatment"], ["fumigation", "pest control", "spray"], ["calc.per_weight", "calc.per_unit", "calc.flat"], "MT * rate | stacks * rate",
     al={"hi_latn": ["dawai", "dawa chhidkav", "fumigation"]}, gst="exempt", tnotes="Fumigation in a warehouse of agricultural produce exempt (verify); otherwise 18% (SAC 998531).", conf="verify", roles=W)
v.ch("temperature_premium", "Temperature / chamber premium", "charge", "Premium for frozen/deep-frozen/pharma 2–8°C chambers over base rate.", ["frozen premium", "chiller premium", "temperature surcharge"], ["frozen", "chiller", "2-8", "-18"],
     ["calc.percent_of_base", "calc.per_unit"], "base_storage * pct/100", gst="follows_principal", roles=W)
v.ch("pre_cooling_ripening", "Pre-cooling / ripening chamber charges", "charge", "Pre-cooling of fresh produce, ethylene ripening (banana/mango) per kg/crate/cycle.",
     ["pre-cooling", "ripening", "ripening chamber", "banana ripening"], ["pre-cool", "ripening", "ethylene"], ["calc.per_weight", "calc.per_piece"], "kg * rate_per_cycle",
     al={"hi_latn": ["pakai", "pakana", "ripening"]}, gst="exempt", tnotes="Pre-conditioning, pre-cooling, ripening of agricultural produce exempt (verify).", conf="verify", roles=W)
v.ch("blast_freezing", "Blast freezing charges", "charge", "Freezing of meat/fish/vegetables to −18°C before storage.", ["blast freezing", "IQF", "freezing charges"], ["blast", "IQF", "freezing"],
     ["calc.per_weight"], "kg * rate", gst="own_rate", rate=18, tnotes="Freezing is processing → generally 18% (job-work on food products may be 5% – verify).", conf="verify", roles=W)
v.ch("sorting_grading", "Sorting / grading (chhantai)", "charge", "Sorting potato/onion/fruits by size before storage or sale.", ["sorting", "grading", "chhantai", "sorting labour"], ["sorting", "grading", "chhantai"],
     ["calc.per_piece", "calc.per_weight"], "bags * rate", al={"hi": ["छंटाई"], "hi_latn": ["chhantai", "chhatai", "chantai", "grading"], "bn_latn": ["bachai", "chhatai"]},
     gst="exempt", tnotes="Cleaning, sorting, grading of agricultural produce exempt (verify).", conf="verify", roles=W)
v.ch("cycle_count_audit", "Cycle count / physical stock audit", "charge", "Client-requested counts beyond the agreed free counts.", ["cycle count", "stock audit", "physical verification", "PI"], ["cycle count", "stock audit", "PI"],
     ["calc.flat", "calc.per_unit"], "per count | locations * rate", gst="own_rate", rate=18, roles=P3)
v.ch("overtime_ops", "Overtime / after-hours / holiday operations", "charge", "Operations outside agreed shift hours.", ["overtime", "OT", "after hours", "holiday working", "night shift"], ["overtime", "OT", "after hours"],
     ["calc.per_time"], "hours * rate_per_hour", gst="own_rate", rate=18, roles=P3)
v.ch("mhe_charges", "MHE charges (forklift, reach truck, BOPT)", "charge", "Material handling equipment hire or per-move charge.", ["forklift", "reach truck", "MHE", "BOPT", "stacker"], ["forklift", "MHE", "reach truck"],
     ["calc.per_time", "calc.per_unit"], "hours * rate | months * rate", gst="own_rate", rate=18, roles=P3)
v.ch("vehicle_detention_dock", "Vehicle detention / dock waiting at warehouse", "charge", "Charged by warehouse to client when client's transporter occupies dock beyond slot (or claimed by transporter against warehouse).",
     ["dock detention", "vehicle detention", "yard parking"], ["detention", "dock", "parking"], ["calc.per_time"], "hours_over * rate", gst="own_rate", rate=18, roles=P3)
v.ch("overstay_late_lifting", "Late lifting / overstay after season", "charge", "Cold store charge for stock not lifted by season end (per bag per month) or disposal cost of abandoned stock.",
     ["late lifting", "overstay", "after season rent", "extra month rent", "abandoned stock disposal"], ["late lifting", "overstay", "extra month"], ["calc.per_piece", "calc.per_time"], "bags * months_over * rate",
     al={"hi_latn": ["upar ka bhada", "extra mahina", "der se uthaan"]}, gst="exempt", tnotes="Same treatment as storage (exempt for agri produce).", conf="regional_practice", roles=W)
v.ch("receipt_issue_fee", "Warehouse receipt / bond / parchi issue fee", "charge", "Fee for issuing the receipt (cold-store 'bond', NWR) or duplicate receipt.",
     ["receipt fee", "bond fee", "parchi charge", "duplicate receipt"], ["receipt fee", "bond", "parchi", "rasid"], ["calc.flat"], "per receipt", al={"hi_latn": ["parchi kharcha", "rasid charge"], "bn_latn": ["bond fee"]},
     gst="follows_principal", roles=W)
v.ch("bond_transfer_fee", "Cold-store bond / receipt transfer fee", "charge", "Fee for transferring a cold-store receipt (bond) from farmer/trader to buyer, common in WB/UP potato trade.",
     ["bond transfer", "receipt transfer", "naam badli", "transfer fee"], ["bond transfer", "transfer fee", "naam badli"], ["calc.per_piece", "calc.flat"], "bags * rate | per receipt",
     al={"bn_latn": ["bond transfer", "bond bikri"], "hi_latn": ["naam badli", "bond transfer"]}, gst="exempt", tnotes="Ancillary to exempt storage of agri produce (verify).", conf="verify", roles=W, states=["state.WB", "state.UP"])
v.ch("enwr_repository_fee", "e-NWR repository / registration fee", "charge", "Repository (NERL/CCRL) charges for issuing, pledging, transferring e-NWRs, recovered by warehouse.",
     ["e-NWR fee", "repository charges", "NWR fee", "pledge marking fee"], ["e-NWR", "NWR", "repository", "NERL", "CCRL"], ["calc.flat", "calc.per_unit"], "per e-NWR + per transaction",
     rx=["(?i)e-?NWR"], gst="own_rate", rate=18, tnotes="Repository service 18%; may be pure agent if passed at actuals per rule 33 (verify).", conf="verify", roles=W)
v.ch("collateral_management_fee", "Collateral management / pledge monitoring fee", "charge", "Fee charged (to bank or borrower) by collateral manager for monitoring pledged stock against warehouse receipts.",
     ["collateral management", "CMA fee", "pledge fee", "stock monitoring"], ["collateral", "CMA", "pledge", "lien"], ["calc.percent_of_base", "calc.flat"], "stock_value * pct_pa/12",
     rng={"pct_of_stock_value_pa": [0.3, 1.0]}, gst="own_rate", rate=18, tnotes="Not storage – separate service 18%.", conf="common_practice", roles=W)
v.ch("advance_against_stock", "Advance / loan to depositor against stock", "advance", "Cold store or warehouse gives cash advance to farmer/trader against stored produce, recovered at lifting.",
     ["advance", "loan against stock", "advance on bond", "rin"], ["advance", "loan", "pesgi", "dadan"], ["calc.flat"], "per_bag_advance * bags",
     al={"hi_latn": ["advance", "pesgi", "karz", "rin", "udhaar"], "bn_latn": ["dadan", "loan"]}, gst="not_applicable", inval=False, tnotes="Money; not a supply. Lending by unlicensed persons subject to state money-lending laws (verify).", conf="verify", roles=W, ledger="Advances to Depositors", side="dr")
v.ch("interest_on_advance", "Interest on advance to depositor", "charge", "Interest recovered on advances against stock.", ["interest", "byaj", "interest on loan"], ["interest", "byaj", "sood"], ["calc.percent_of_base", "calc.per_time"],
     "advance * rate_pm * months", al={"hi_latn": ["byaj", "sood", "biyaj"], "bn_latn": ["sud"]}, gst="exempt", tnotes="Interest on loans/advances exempt from GST; TDS 194A may apply for business payers (verify).", conf="statutory", roles=W)
v.ch("customs_cost_recovery", "Customs cost-recovery / supervision charges (bonded warehouse)", "reimbursement", "Charges for customs officers posted at a private bonded warehouse or overtime merchant charges (MOT).",
     ["cost recovery", "customs supervision", "MOT charges", "merchant overtime"], ["cost recovery", "MOT", "customs supervision"], ["calc.actuals"], "actual amounts paid to customs",
     gst="non_gst", inval=False, tnotes="Paid to government; can be passed as pure-agent reimbursement if rule 33 met. Many bonded warehouses moved to self-sealing/no cost recovery (verify).", conf="verify", roles=W)
v.ch("bond_documentation", "Bonded/FTWZ documentation & filing charges", "charge", "Filing into-bond and ex-bond bills of entry, SEZ online forms, bond register maintenance.",
     ["documentation", "BE filing", "ex-bond filing", "SEZ online filing", "bond register"], ["documentation", "BE filing", "ex-bond", "SEZ online"], ["calc.flat"], "per BE / per transaction",
     gst="own_rate", rate=18, sac="996712", tnotes="18%; zero-rated if supplied to an SEZ/FTWZ unit for authorised operations under LUT.", conf="common_practice", roles=W)
v.ch("damage_shortage_credit", "Warehouse liability credit for loss/damage", "deduction", "Credit or claim settlement for stock lost/damaged in warehouse custody beyond norms (e.g. 0.1–0.5% storage loss for grains).",
     ["damage credit", "shortage credit", "loss claim", "storage loss"], ["shortage", "damage", "loss", "claim"], ["calc.actuals"], "max(0, loss_qty - allowed_loss) * agreed_rate",
     al={"hi_latn": ["ghati", "sukhat", "nuksan"]}, gst="not_applicable", inval=False, tnotes="Compensation, not consideration for supply (verify for contractual LD). Grain 'sukhat' (moisture loss) allowance per WDRA/state warehousing norms.", conf="verify", roles=W)
v.ch("security_deposit", "Security deposit (refundable)", "deposit", "Interest-free deposit (1–6 months' rent) under lease/warehousing agreement.", ["security deposit", "SD", "IFRSD", "advance rent"], ["security deposit", "IFRSD", "deposit"],
     ["calc.flat"], "months * monthly_rent", gst="not_applicable", inval=False, tnotes="Refundable deposit is not consideration until adjusted against supply.", roles=W)
v.ch("gst_exempt_legend", "Exempt agri-produce storage legend / bill of supply", "informational", "Bill of supply or invoice-cum-bill of supply line showing storage of agricultural produce as exempt.",
     ["exempt", "nil rated", "bill of supply", "agricultural produce exempt"], ["exempt", "bill of supply", "agricultural produce"], ["calc.manual"], "tax = 0 on exempt lines",
     gst="exempt", inval=True, tnotes=AGRI + " Common-input ITC must be reversed proportionally (rule 42/43) by mixed cold stores.", conf="statutory", roles=W)
v.ch("tds_warehousing", "TDS on warehousing / rent (194C vs 194I)", "tax_withholding", "Payer deducts 1%/2% (194C – warehousing/cold-storage service) or 2%/10% (194I – rent of P&M / land-building) depending on contract nature.",
     ["TDS", "TDS 194C", "TDS 194I", "TDS on rent"], ["TDS", "194C", "194I", "393"], ["calc.percent_of_subtotal"], "value_excl_gst * (1|2|10)/100",
     rx=["(?i)194\\s*(c|i)\\b", "(?i)t\\.?d\\.?s"], gst="not_applicable", inval=False,
     tnotes="it_1961: 194C for warehousing/cold storage services (CBDT Circular 1/2008 – cold storage = 194C, verify); 194I 10% for space rent; it_2025: s.393(1) Table contractor/rent entries (verify sl. nos.). TDS on value excluding GST (Circular 23/2017).", conf="verify", roles=W)

# ---------------- compliance
v.comp("agri_exemption", "Agricultural-produce storage exemption", "Storage, warehousing, loading/unloading, packing of agricultural produce", AGRI + " Produce must be unprocessed/primary-processed only; mixed stores issue invoice-cum-bill of supply and reverse ITC.", "statutory")
v.comp("wdra_registration", "WDRA registration & e-NWR", "Warehouse issuing negotiable warehouse receipts", "Registration under the Warehousing (Development and Regulation) Act 2007; insurance of stock, net-worth, security deposit norms; e-NWR via repositories (NERL, CCRL) enabling pledge finance and transfer.", "statutory")
v.comp("cold_storage_licence", "State cold-storage licensing & rent control", "Cold stores in UP, WB, Punjab, Bihar etc.", "State cold storage regulation acts/orders – licence, season dates, notified maximum rent for potato (verify each state and season).", "verify")
v.comp("bonded_warehouse", "Customs bonded warehouse (sec 57/58/58A/65, MOOWR 2019)", "Storage of imported goods without paying duty", "Licence under Customs Act; into-bond BE, warehousing bond, ex-bond BE on clearance; MOOWR allows manufacture in bond; supply of warehoused goods before home clearance is not a supply under GST (Schedule III para 8(a)).", "statutory")
v.comp("ftwz", "FTWZ under SEZ Act 2005", "Free trade warehousing zone units", "Supplies to FTWZ units zero-rated (LUT); FTWZ → DTA clearances via bill of entry with duty; FTWZ unit's services to DTA clients taxable IGST.", "statutory")
v.comp("fssai", "FSSAI licence for food storage", "Cold/ambient storage of food articles", "Storage facilities require FSSAI registration/licence (warehouse category).", "statutory")
v.comp("drug_licence", "Drug licence / GDP for pharma storage", "Storage of drugs (2–8°C etc.)", "Wholesale drug licence / premises approval, temperature mapping, GDP compliance (verify state FDA).", "verify")
v.comp("fire_noc", "Fire NOC & building approvals", "All warehouses", "Fire NOC, factory licence for cold stores with ammonia plants, PESO for hazardous storage.", "common_practice")
v.comp("ammonia_safety", "Ammonia refrigeration safety", "Cold stores using ammonia", "Pressure vessel/boiler and factory inspector compliance; mathadi/labour licences where applicable.", "common_practice")
v.comp("e_invoice", "E-invoice for warehousing", "Warehouse with AATO > ₹5 cr (B2B)", "IRN required for B2B taxable invoices; exempt agri lines still reported.", "statutory")
v.comp("itc_reversal", "ITC reversal for exempt storage", "Stores with both exempt (agri) and taxable storage", "Rule 42/43 proportional reversal of common ITC (electricity is non-GST but plant/maintenance ITC affected).", "statutory")
v.comp("msme_45_days", "MSME 45-day payment", "Udyam-registered micro/small warehouse providers", "Buyer must pay within 45 days; interest & 43B(h) disallowance (verify 2025-Act equivalent).", "statutory")

# ---------------- rules
v.rule("pallet_days_sum", "pallet_days = Σ daily closing pallets over billing days; storage = pallet_days × rate (± ₹1)", "error")
v.rule("mg_topup", "if used < committed: shortfall = (committed − used) × rate; total storage ≥ committed × rate", "error")
v.rule("stock_reconcile", "opening + inward − outward − damage = closing (per SKU)", "error")
v.rule("bag_qtl", "weight_qtl = bags × bag_weight_kg / 100 (± 0.5%)", "warn")
v.rule("season_rent", "season rent = bags × rate_per_bag (full season even if lifted early, unless contract says pro-rata)", "warn")
v.rule("agri_exempt_tax_zero", "Lines for agricultural produce (HSN ch. 07/08/10 unprocessed, raw cotton, jute etc.) carry 0 GST; processed goods 18%", "error")
v.rule("rate_cap", "Potato rent ≤ state-notified maximum for the season (if a cap table is loaded)", "warn")
v.rule("electricity_metered", "electricity = (closing − opening kWh) × tariff; if bundled in taxable invoice it carries principal rate", "warn")
v.rule("insurance_pure_agent", "Insurance shown outside taxable value only if policy in client's name and billed at actuals", "warn")
v.rule("ftwz_igst", "FTWZ/SEZ supplier billing DTA client → IGST (never CGST/SGST)", "error")
v.rule("bonded_no_gst_on_sale", "Sale of goods lying in customs bonded warehouse before ex-bond → no GST on that sale (Schedule III para 8(a)); IGST at ex-bond BE", "warn")
v.rule("interest_exempt", "Interest on advances to depositors shown as exempt, not 18%", "warn")
v.rule("tds_section", "TDS 194C for warehousing service; 194I only for bare space rent; base excludes GST", "warn")
v.rule("pick_pack_arith", "pick_pack = orders × rate_order + extra_units × rate_unit", "error")

data = {
 "id": "vert.warehousing_cold_storage_3pl",
 "name": "Warehousing, cold storage and third-party logistics (3PL / fulfilment)",
 "sector": "services",
 "summary": "Billing for storing and handling goods: farmer-facing potato cold stores in UP/WB/Punjab (seasonal per-packet/quintal rent, hamali, advances against bonds, GST-exempt agri storage), state/central warehousing corporations and WDRA warehouses (negotiable warehouse receipts, pledge finance), grade-A 3PL and e-commerce fulfilment centres (per sq ft/pallet/CBM storage with minimum commitments, inward/outward handling, pick & pack, kitting, labelling, WMS fees, manpower, pass-through insurance and electricity), temperature-controlled pharma/frozen stores, and customs bonded warehouses / FTWZ. Key decisions: agricultural produce (exempt) vs other goods (18%), service (194C) vs rent (194I), pure-agent pass-throughs, composite vs mixed supply on bundled 3PL invoices, and customs status of goods.",
 "subsegments": [
  {"id": "vert.warehousing_cold_storage_3pl.potato_cold_store", "name": "Potato / produce cold store (farmer-facing)", "notes": "UP (Agra, Farrukhabad, Kannauj, Firozabad), WB (Hooghly, Bardhaman, Paschim Medinipur), Punjab (Jalandhar), Bihar, Gujarat (Deesa).",
   "billing_specifics": ["Seasonal rent per packet/quintal (state may cap rates)", "Receipt/bond (amad parchi) per lot with marka", "Hamali in/out per bag, bardana supply, sorting (chhantai)", "Advance (pesgi/dadan) to farmers recovered with interest at lifting", "GST exempt (agri produce); many below threshold or issuing bills of supply", "Bond transfer when farmer sells stored potato"]},
  {"id": "vert.warehousing_cold_storage_3pl.multi_commodity_cold", "name": "Multi-commodity cold store / CA store", "notes": "Fruits, dry fruits, spices, frozen foods, dairy.",
   "billing_specifics": ["Per kg/crate/pallet per month", "Mixed exempt (fresh fruit) and 18% (frozen/processed) lines → invoice-cum-bill of supply", "CA store per crate for apples"]},
  {"id": "vert.warehousing_cold_storage_3pl.pharma_cold_chain", "name": "Pharma / vaccine temperature-controlled warehousing", "notes": "2–8°C, 15–25°C; GDP.", "billing_specifics": ["Per pallet per day with temperature premium", "Data logger and validation charges", "18% GST"]},
  {"id": "vert.warehousing_cold_storage_3pl.agri_warehouse_wdra", "name": "Agri warehouse / WDRA / warehousing corporation", "notes": "CWC, state WCs, private agri warehouses (grain, cotton, pulses).",
   "billing_specifics": ["Per bag/quintal/MT per month; fumigation; sukhat (moisture loss) norms", "e-NWR issuance and pledge marking; collateral management fee", "Exempt for agri produce; 18% for fertiliser/sugar/other goods (verify sugar, processed pulses)"]},
  {"id": "vert.warehousing_cold_storage_3pl.contract_3pl", "name": "Contract logistics / 3PL (B2B)", "notes": "Dedicated or shared DCs for FMCG, auto, retail.",
   "billing_specifics": ["Storage per sq ft/pallet with minimum guarantee", "Handling per case/pallet; VAS rate card", "Manpower cost-plus; WMS fee; pass-through insurance & electricity", "Monthly e-invoice; TDS 194C"]},
  {"id": "vert.warehousing_cold_storage_3pl.ecommerce_fulfilment", "name": "E-commerce fulfilment centre", "notes": "Marketplace-run FCs and independent fulfilment providers.",
   "billing_specifics": ["Storage per cubic foot/unit per day", "Pick & pack per order + per extra unit; returns processing", "Long-term storage fee for aged inventory", "Fee netted from marketplace settlement for marketplace FCs"]},
  {"id": "vert.warehousing_cold_storage_3pl.bonded_warehouse", "name": "Customs bonded warehouse (public/private, MOOWR)", "notes": "Imported goods stored without duty payment.",
   "billing_specifics": ["Storage + handling + bond documentation per BE", "Customs cost recovery (where applicable)", "Duty paid at ex-bond; in-bond sales not a GST supply"]},
  {"id": "vert.warehousing_cold_storage_3pl.ftwz", "name": "Free trade warehousing zone (FTWZ)", "notes": "Panvel/Mumbai, Sri City, Chennai, Haryana FTWZs.",
   "billing_specifics": ["Storage per pallet/CBM in INR or USD", "IGST on services to DTA clients; zero-rated inputs", "SEZ online filing charges"]},
  {"id": "vert.warehousing_cold_storage_3pl.bare_lease", "name": "Warehouse leasing / industrial parks", "notes": "Grade-A parks and local godown owners renting sheds.",
   "billing_specifics": ["Monthly rent per sq ft with escalation; CAM charges", "18% GST; RCM if landlord unregistered and tenant registered", "TDS 194I 10%"]},
  {"id": "vert.warehousing_cold_storage_3pl.local_godown", "name": "Local godown / mandi godown owner", "notes": "Small godowns rented to traders by bag/month.",
   "billing_specifics": ["Per bori per month 'godown bhada' on kacha slip", "Hamali/palledari paid separately", "Often unregistered; exempt for grain"]}
 ],
 "typical_roles": ["role.service_provider", "role.landlord", "role.contractor", "role.pure_agent", "role.c_and_f_agent", "role.farmer_producer", "role.trader_stockist", "role.ecommerce_operator"],
 "typical_channels": ["chan.b2b_credit", "chan.b2b_cash", "chan.b2g_tender", "chan.institutional", "chan.marketplace"],
 "hsn_sac": [
  {"code": "9967", "description": "Supporting services in transport (incl. storage & warehousing)", "gst_rate_pct": 18, "notes": "", "confidence": "statutory"},
  {"code": "996721", "description": "Refrigerated storage services", "gst_rate_pct": 18, "notes": "Exempt for agricultural produce (potato, fruits, vegetables).", "confidence": "common_practice"},
  {"code": "996722", "description": "Bulk liquid or gas storage services", "gst_rate_pct": 18, "notes": "Tank farms.", "confidence": "common_practice"},
  {"code": "996729", "description": "Other storage and warehousing services", "gst_rate_pct": 18, "notes": "Exempt for agricultural produce and listed items (verify list).", "confidence": "common_practice"},
  {"code": "996719", "description": "Other cargo and baggage handling services", "gst_rate_pct": 18, "notes": "Loading/unloading of agri produce exempt.", "confidence": "common_practice"},
  {"code": "996712", "description": "Customs house agency services", "gst_rate_pct": 18, "notes": "Bond/FTWZ documentation.", "confidence": "common_practice"},
  {"code": "997212", "description": "Rental or leasing services involving own or leased non-residential property", "gst_rate_pct": 18, "notes": "Bare warehouse lease.", "confidence": "common_practice"},
  {"code": "998519", "description": "Other employment & labour supply services", "gst_rate_pct": 18, "notes": "Dedicated manpower.", "confidence": "verify"},
  {"code": "998531", "description": "Disinfecting and exterminating services", "gst_rate_pct": 18, "notes": "Fumigation of agri produce in warehouse exempt (verify).", "confidence": "verify"},
  {"code": "9986", "description": "Support services to agriculture (incl. storage/warehousing of agri produce, cold storage, fumigation)", "gst_rate_pct": 0, "notes": "Some cold stores classify agri storage under 998619/9986 – exempt (verify code choice).", "confidence": "verify"},
  {"code": "6305", "description": "Sacks and bags (jute/gunny) – bardana sold", "gst_rate_pct": 5, "notes": "Goods sale; verify current rate.", "confidence": "verify"}
 ],
 "billing_models": ["bm.area_based", "bm.volume_based", "bm.weight_based", "bm.time_based", "bm.per_piece", "bm.contract_rate", "bm.cost_plus", "bm.lease_rental", "bm.subscription", "bm.metered_usage", "bm.tariff_slab", "bm.running_account"],
 "header_fields": v.hfields,
 "line_item_fields": v.lfields,
 "charge_elements": v.charges,
 "uses_universal_charges": ["chg.loading", "chg.unloading", "chg.hamali_labour", "chg.handling", "chg.packing_material", "chg.weighment", "chg.insurance_transit", "chg.service_charge", "chg.reimbursement_pure_agent", "chg.deposit_refundable", "chg.security_deposit_deduction", "chg.late_payment_interest", "chg.damage_deduction", "chg.shortage_deduction", "chg.testing_inspection", "chg.advance_adjusted", "chg.previous_balance", "chg.round_off", "chg.cgst", "chg.sgst", "chg.utgst", "chg.igst", "chg.tds_income_tax", "chg.gst_tds", "chg.demurrage"],
 "computation_order": steps(
  ("Classify goods", "agri_produce(HSN, processing) ? exempt_line : taxable_line (18%)", "gst_class", "Potato, fresh fruit/veg, paddy, wheat, raw cotton = agri; frozen/processed foods, pharma, FMCG = taxable"),
  ("Quantity basis", "qtl = bags × bag_wt/100 ; pallet_days = Σ daily closing pallets ; cbm_days = Σ daily cbm", "storage_qty"),
  ("Storage", "season: bags × rate_per_bag | monthly: qtl × rate × months | pallet: pallet_days × rate | area: max(used, committed) × rate", "storage"),
  ("Minimum commitment", "shortfall = max(0, committed − used) × rate", "mg_topup"),
  ("Handling", "inward_units × rate_in + outward_units × rate_out (or bags × hamali)", "handling"),
  ("VAS", "pick&pack (orders × r + units × r) + kitting + labelling + repack + wrap + QC + returns + cross-dock", "vas"),
  ("Fixed/monthly", "WMS fee + manpower (heads × rate or cost × (1+markup)) + security + housekeeping + MHE", "fixed"),
  ("Pass-throughs", "electricity (kWh × tariff), DG, insurance (value × rate/12) – inside taxable value unless rule-33 pure agent", "pass_through"),
  ("Exempt subtotal", "Σ exempt lines (agri storage, hamali of agri, interest on advances)", "exempt_value"),
  ("Taxable subtotal", "Σ taxable lines", "taxable_value"),
  ("GST", "taxable_value × 18%; CGST+SGST if warehouse state = POS else IGST; SEZ/FTWZ supplier → IGST", "gst"),
  ("Invoice total", "exempt_value + taxable_value + gst + pure_agent_reimb ± round_off", "invoice_total"),
  ("Recoveries (cold store)", "amount_due_from_farmer = rent + hamali + bardana + advance + interest − amount paid", "farmer_due"),
  ("TDS by payer", "taxable_value(excl GST) × 1/2% (194C) or 10% (194I rent)", "tds"),
  ("Net receivable", "invoice_total − tds − damage credits", "net")
 ),
 "documents": [
  {"doc": "doc.tax_invoice", "when": "Taxable storage/3PL services (monthly)", "mandatory": True},
  {"doc": "doc.bill_of_supply", "when": "Only exempt agri storage, or composition/unregistered context", "mandatory": False},
  {"doc": "doc.invoice_cum_bill_of_supply", "when": "Mixed exempt (agri) + taxable lines to unregistered/registered client", "mandatory": False},
  {"doc": "doc.e_invoice_irn", "when": "AATO > ₹5 cr, B2B", "mandatory": False},
  {"doc": "doc.goods_receipt_note", "when": "Every inward – qty, condition, lot; basis for billing", "mandatory": True},
  {"doc": "doc.gate_pass", "when": "Vehicle in/out and goods release", "mandatory": True},
  {"doc": "doc.delivery_order", "when": "Release instruction by depositor/bank (pledged stock)", "mandatory": False},
  {"doc": "doc.weighbridge_slip", "when": "Agri warehouses and cold stores weigh lots", "mandatory": False},
  {"doc": "doc.stock_transfer_challan", "when": "Client's branch transfers into 3PL DC", "mandatory": False},
  {"doc": "doc.delivery_challan", "when": "Goods sent to warehouse without sale; e-way bill with it", "mandatory": False},
  {"doc": "doc.e_way_bill", "when": "Movements in/out above threshold (additional place of business must be declared in client's GST registration)", "mandatory": False},
  {"doc": "doc.bill_of_entry", "when": "Into-bond and ex-bond BEs for bonded warehouse/FTWZ", "mandatory": False},
  {"doc": "doc.insurance_policy", "when": "Stock insurance (fire/burglary)", "mandatory": False},
  {"doc": "doc.utility_bill", "when": "Electricity bill backing pass-through", "mandatory": False},
  {"doc": "doc.rent_invoice", "when": "Bare lease rent", "mandatory": False},
  {"doc": "doc.statement_of_account", "when": "Stock statement + billing reconciliation monthly", "mandatory": True},
  {"doc": "doc.receipt_voucher", "when": "Advance rent / advance from client", "mandatory": False},
  {"doc": "doc.cash_receipt", "when": "Farmer pays rent at lifting", "mandatory": False},
  {"doc": "doc.credit_note", "when": "Damage/shortage credits, rate revisions", "mandatory": False},
  {"doc": "doc.tds_certificate", "when": "Client issues TDS certificate", "mandatory": False},
  {"doc": "doc.ledger_khata", "when": "Cold-store khata per farmer (advances, rent, interest)", "mandatory": False}
 ],
 "document_flows": [
  {"name": "3PL monthly cycle", "flow": ["doc.stock_transfer_challan", "doc.e_way_bill", "doc.goods_receipt_note", "doc.gate_pass", "doc.statement_of_account", "doc.tax_invoice", "doc.e_invoice_irn", "doc.tds_certificate"]},
  {"name": "Potato cold store season", "flow": ["doc.weighbridge_slip", "doc.goods_receipt_note", "doc.ledger_khata", "doc.delivery_order", "doc.gate_pass", "doc.bill_of_supply", "doc.cash_receipt"], "notes": "Receipt ('bond'/amad parchi) at loading; advances during season; rent + advance + interest settled at lifting."},
  {"name": "WDRA warehouse with pledge", "flow": ["doc.goods_receipt_note", "doc.weighbridge_slip", "doc.delivery_order", "doc.bill_of_supply"], "notes": "e-NWR issued via repository → pledged to bank → bank's release order → delivery."},
  {"name": "Bonded warehouse", "flow": ["doc.bill_of_entry", "doc.goods_receipt_note", "doc.bill_of_entry", "doc.gate_pass", "doc.tax_invoice"], "notes": "Into-bond BE → storage → (optional in-bond sale) → ex-bond BE with duty → release; warehouse bills storage."}
 ],
 "taxes": [
  {"tax": "tax.gst.cgst", "when": "Taxable storage, client & POS in warehouse state", "notes": "9%"},
  {"tax": "tax.gst.sgst", "when": "Same", "notes": "9%"},
  {"tax": "tax.gst.igst", "when": "Inter-state POS or SEZ/FTWZ supplier to DTA", "notes": "18%"},
  {"tax": "tax.gst.rcm", "when": "Registered tenant renting from unregistered landlord (commercial property RCM from 10 Oct 2024); 3PL's own purchases of security from non-body-corporate", "notes": ""},
  {"tax": "tax.gst.tds_sec51", "when": "Govt/PSU clients (e.g. FCI-type storage contracts) > ₹2.5 L", "notes": "2%"},
  {"tax": "tax.it.tds", "when": "Client payments", "notes": "it_1961: 194C (service) / 194I (rent 2% P&M, 10% building) / 194A (interest); it_2025: s.393 Table (verify sl. nos.)"},
  {"tax": "tax.customs.bcd", "when": "Ex-bond clearance of imported goods (paid by importer, not the warehouse)", "notes": ""},
  {"tax": "tax.customs.igst_import", "when": "At ex-bond BE", "notes": ""},
  {"tax": "tax.local.property_tax", "when": "Landlord's cost, sometimes recovered", "notes": ""},
  {"tax": "tax.state.electricity_duty", "when": "Embedded in electricity pass-through", "notes": ""}
 ],
 "compliance": v.comps,
 "scale_variations": {
  "scale.nano": "Village godown owner or small mandi godown renting per bori per month on a kacha slip; small potato cold store (often family-owned, below/at threshold) issuing handwritten amad parchi and keeping farmer khata of rent, hamali, advances and byaj; no GST since agri storage exempt; cash/UPI at lifting.",
  "scale.micro": "Single cold store (5,000–15,000 MT) or private agri warehouse: printed receipts/bonds, Tally/basic software, seasonal rent per packet/qtl at or below state cap, bill of supply; WDRA registration for pledge finance; some taxable lines (frozen goods, bardana sales).",
  "scale.small": "Multi-commodity cold chain or regional 3PL (1–5 lakh sq ft): rate cards per pallet/sq ft, handling per case, manpower, monthly GST invoice, mixed exempt/taxable, TDS 194C reconciliation.",
  "scale.medium": "Multi-city 3PL/fulfilment operator: WMS-driven billing (pallet-days, order lines), API with marketplaces, minimum guarantees, pass-through insurance & electricity, e-invoice, multi-GSTIN, client-wise SOWs.",
  "scale.large": "National contract logistics & cold-chain players: billing engines tied to WMS events, SLA credits, cost-plus manpower with markup, Ind-AS revenue, bonded/FTWZ facilities, multi-state registrations.",
  "scale.enterprise_listed": "Listed warehousing/3PL and park developers (e.g. listed logistics & warehousing REIT-type players, CWC as PSU): lease vs service segregation, CAM, REIT disclosures, centralised billing, auditable stock statements; government contracts with GST-TDS."
 },
 "role_variations": {
  "role.service_provider": "Warehouse/3PL/cold store bills storage + handling + VAS; decides exempt vs taxable per commodity.",
  "role.landlord": "Bare lease: rent invoice 18%, TDS 194I 10%, CAM and electricity recoveries.",
  "role.farmer_producer": "Depositor of potato/grain: pays seasonal rent at lifting; may take advance against receipt; GST-exempt service.",
  "role.trader_stockist": "Stores produce speculatively, trades bonds/receipts; registered traders receive exempt bills for agri storage.",
  "role.c_and_f_agent": "C&F agents run depots for manufacturers; bill commission/handling (18%) rather than storage rent.",
  "role.pure_agent": "Warehouse paying electricity/insurance/customs costs on client's behalf, recovering at actuals under rule 33.",
  "role.ecommerce_operator": "Marketplace-run FC fees are deducted in settlement; seller gets tax invoice for fulfilment fees (18%) and TCS separately.",
  "role.contractor": "Govt storage contracts (e.g. state agencies' grain) – tendered rates per MT per month, GST-TDS, security deposit."
 },
 "state_variations": [
  sv("state.UP", "Largest potato cold-store cluster (Agra, Firozabad, Farrukhabad, Kannauj, Etawah, Mainpuri, Hathras). State fixes maximum seasonal cold-storage rent per quintal/packet and season dates (verify current notified amount); 'bhada per packet' quoted to farmers; advances to farmers against stock common.", ["bhada per packet", "amad parchi", "chhantai", "pesgi"], "verify"),
  sv("state.WB", "Hooghly, Bardhaman, Paschim Medinipur, Bankura potato cold stores; state Cold Storage Act/orders fix per-quintal rent and loading period (verify); cold-store receipts called 'bond' are traded (bond transfer); 'dadan' advances; WB Cold Storage Association negotiations with govt. Kolkata Dankuni/Sankrail is the eastern 3PL hub; Kolkata port bonded warehouses.", ["bond", "bosta", "himghar", "dadan", "bhara"], "verify"),
  sv("state.PB", "Jalandhar/Hoshiarpur seed potato cold stores; Punjab sets rent guidance (verify); also CA stores for kinnow/apple; grain storage by Punjab warehousing corporation & FCI hired godowns (CAP storage).", ["bhaada", "bori", "CAP storage"], "verify"),
  sv("state.BR", "Nalanda/Patna potato cold stores; state subsidy-linked rents (verify).", [], "verify"),
  sv("state.GJ", "Deesa (Banaskantha) potato cold stores; Unjha spice warehouses (spices storage exempt list – verify); Mundra/Kandla FTWZ and bonded warehouses.", ["bhadu"]),
  sv("state.MH", "Bhiwandi – India's largest warehousing hub (3PL/e-commerce); Mathadi Board labour mandatory in notified areas raises handling rates; Panvel/JNPT CFS & FTWZ; Nashik onion storage (chawl) and grape cold stores; Vashi APMC.", ["mathadi", "hamali", "godown bhade"]),
  sv("state.HR", "Gurugram/Manesar/Farukhnagar/Jhajjar NCR warehousing parks; Kundli; state warehousing corp grain storage.", []),
  sv("state.DL", "Narela, Okhla, Mundka urban godowns; Azadpur mandi cold stores (fruit).", []),
  sv("state.KA", "Hoskote/Nelamangala (Bengaluru) 3PL and FC clusters; Kolar mango ripening; hamali.", ["hamali", "godown baadige"]),
  sv("state.TN", "Sriperumbudur/Oragadam, Red Hills (Chennai) warehousing; Koyambedu cold stores; FTWZ near Chennai port.", ["kidangu vaadagai"]),
  sv("state.TS", "Medchal/Shamshabad warehousing; pharma cold chain near Hyderabad (Genome Valley).", []),
  sv("state.AP", "Sri City FTWZ/SEZ; Guntur chilli cold stores (dry red chilli storage – exemption depends on processing; verify).", ["mirchi cold storage"], "verify"),
  sv("state.HP", "Apple CA stores (Shimla, Kinnaur, Rohru) – exempt fresh fruit storage.", []),
  sv("state.JK", "Apple CA stores (Pulwama/Lassipora, Shopian); special-category state.", []),
  sv("state.UK", "Haridwar/Rudrapur warehousing; fruit storage.", []),
  sv("state.MP", "Indore/Dewas 3PL; potato (Indore/Ujjain) and soybean/wheat warehousing via MP Warehousing & Logistics Corp; e-NWR pledge popular (verify).", ["palledari"], "verify"),
  sv("state.RJ", "Jodhpur/Kota agri warehouses (cumin, mustard); state warehousing corp; 'palledari'.", ["palledari"]),
  sv("state.CG", "Paddy/rice storage for PDS – storage of rice exemption (verify list).", [], "verify"),
  sv("state.OD", "Paddy storage, potato cold stores (state promoting new stores).", []),
  sv("state.AS", "Guwahati warehouses serving NE; tea storage (tea in exemption list – verify).", [], "verify"),
  sv("state.KL", "Headload workers' board rules apply to warehouse loading; Kochi FTWZ/bonded warehouses near port; spices (pepper, cardamom) warehouses.", ["chumattu kooli"]),
  sv("state.JH", "Ranchi/Jamshedpur industrial warehousing.", []),
  sv("state.GA", "Bonded warehouses near Mormugao port; cashew storage.", []),
  sv("state.PY", "Few warehouses; lower rental.", []),
  sv("state.AN", "Port Blair warehousing limited; ship-dependent stock holding.", []),
  sv("state.LD", "No commercial warehousing market.", []),
  sv("state.OT", "Not applicable.", [])
 ],
 "regional_terms": [
  rt("godown bhada / godam kiraya", "hi_latn", c("storage_sqft_month")), rt("bhada per packet / bhadha", "hi_latn", c("cold_rent_per_bag_season")),
  rt("bosta bhara", "bn_latn", c("cold_rent_per_bag_season")), rt("himghar", "bn_latn", f("warehouse_code"), "cold storage"), rt("bond (cold store receipt)", "bn_latn", f("receipt_no")),
  rt("amad parchi / rasid", "hi_latn", f("receipt_no")), rt("hamali", "hi_latn", c("hamali_per_bag")), rt("palledari", "hi_latn", c("hamali_per_bag"), "Rajasthan/MP/UP/Punjab"),
  rt("bardana", "hi_latn", c("bardana_crates")), rt("bori / katta / gaddi", "hi_latn", f("bags")), rt("chhantai", "hi_latn", c("sorting_grading")),
  rt("pesgi / dadan", "hi_latn", c("advance_against_stock"), "dadan = Bengali advance"), rt("byaj / sood", "hi_latn", c("interest_on_advance")), rt("nikasi / uthaan", "hi_latn", f("outward_date")),
  rt("amad / bharai", "hi_latn", f("inward_date")), rt("marka", "hi_latn", f("lot_no")), rt("kuntal", "hi_latn", f("weight_qtl")), rt("sezan", "hi_latn", f("season")),
  rt("sukhat", "hi_latn", c("damage_shortage_credit"), "moisture/storage loss allowance"), rt("dawai / fumigation", "hi_latn", c("pest_control_fumigation")), rt("bijli kharcha", "hi_latn", c("electricity_passthrough")),
  rt("naam badli", "hi_latn", c("bond_transfer_fee")), rt("mathadi", "mr_latn", c("hamali_per_bag")), rt("MG", "en", c("minimum_commitment_shortfall")), rt("PP / pallet position", "en", f("pallets"))
 ],
 "detection_signals": {
  "strong": ["storage charges per pallet / per sq ft", "cold storage rent per packet/quintal", "inward/outward handling", "pick & pack", "WMS fee", "pallet days", "e-NWR / warehouse receipt", "into-bond / ex-bond", "FTWZ", "season rent", "SAC 996729 / 996721"],
  "medium": ["minimum guarantee", "manpower", "electricity sub-meter", "hamali per bag", "bardana", "chamber", "temperature", "kitting", "labelling", "fumigation"],
  "weak": ["godown", "rent", "storage", "warehouse"],
  "hsn_prefixes": ["9967", "996721", "996722", "996729", "996719", "997212", "9986"],
  "units": ["unit.pallet", "unit.sq_foot", "unit.cubic_metre", "unit.cubic_foot", "unit.bag", "unit.quintal", "unit.kilogram", "unit.metric_ton", "unit.month", "unit.day", "unit.kwh"],
  "regex": {
   "pallet_day": "(?i)pallet\\s*[- ]?days?",
   "per_packet_rent": "(?i)(rs\\.?|₹)?\\s*\\d+(\\.\\d+)?\\s*(/|per)\\s*(packet|bag|bori|bosta|qtl|quintal)",
   "per_sqft": "(?i)(rs\\.?|₹)?\\s*\\d+(\\.\\d+)?\\s*(/|per)\\s*sq\\.?\\s*(ft|feet|m)",
   "enwr": "(?i)\\be-?NWR\\b",
   "temperature": "(?i)[-–]?\\d{1,2}\\s*°?\\s*C\\b",
   "bill_of_entry": "(?i)\\b(into|ex)[- ]?bond\\b"
  },
  "negative": ["freight per MT", "LR no", "airway bill", "room rent per night", "PG rent"]
 },
 "validation_rules": v.rules,
 "example_invoices": [
  {"title": "Farmer settlement at potato cold store – Farrukhabad, season 2026 (exempt, informal)", "scale": "scale.nano", "state": "state.UP",
   "header": {"document": "amad parchi + khata settlement slip", "depositor": "farmer (unregistered)", "commodity": "potato (HSN 0701)", "bags": 400, "bag_weight_kg": 50, "weight_qtl": 200, "season": "Mar–Nov 2026", "gst": "exempt – storage & handling of agricultural produce"},
   "lines": [
    {"charge": c("cold_rent_per_bag_season"), "desc": "Season rent 400 packets × ₹130 (illustrative; ≤ state cap – verify)", "qty": 400, "rate": 130, "amount": 52000},
    {"charge": c("hamali_per_bag"), "desc": "Nikasi hamali 400 × ₹4", "qty": 400, "rate": 4, "amount": 1600},
    {"charge": c("advance_against_stock"), "desc": "Pesgi given in April", "amount": 60000},
    {"charge": c("interest_on_advance"), "desc": "Byaj 1% p.m. × 6 months on ₹60,000", "amount": 3600}],
   "totals": {"storage_and_handling": 53600, "advance_plus_interest": 63600, "total_due_from_farmer": 117200, "gst": 0},
   "notes": "Farmer sold the stock (bond) to a trader; trader's payment routed via cold store, which deducted ₹1,17,200 and paid the balance. Inward hamali was included in rent. Interest exempt from GST."},
  {"title": "Hooghly cold store – trader account, per-quintal season rent with bond transfer", "scale": "scale.micro", "state": "state.WB",
   "header": {"document": "bill of supply", "depositor": "potato trader (registered)", "commodity": "potato", "bags": 2400, "bag_weight_kg": 50, "weight_qtl": 1200, "rate_basis": "per_quintal_season"},
   "lines": [
    {"charge": c("cold_rent_per_quintal"), "desc": "1,200 qtl × ₹160 (illustrative; state-notified rate – verify)", "qty": 1200, "rate": 160, "amount": 192000},
    {"charge": c("bond_transfer_fee"), "desc": "Transfer of 600 bags' bonds to buyer × ₹2/bag", "qty": 600, "rate": 2, "amount": 1200},
    {"charge": c("overstay_late_lifting"), "desc": "200 bags lifted after season end, 1 month × ₹10/bag", "qty": 200, "rate": 10, "amount": 2000}],
   "totals": {"exempt_value": 195200, "gst": 0, "invoice_total": 195200, "tds_194c_by_trader_if_applicable_1pct": 1952},
   "notes": "All lines ancillary to storage of agricultural produce → exempt; bill of supply. TDS 1% only if the trader is liable to deduct (company/audited proprietor) and the ₹30k/₹1 L thresholds are crossed; store owned by an individual → 1%."},
  {"title": "Ludhiana multi-commodity cold store – apples (exempt) + frozen peas (18%)", "scale": "scale.small", "state": "state.PB",
   "header": {"document": "invoice-cum-bill of supply", "client": "fruit & frozen-food trader (GSTIN 03…)", "period": "Sep–Nov 2026 (3 months)"},
   "lines": [
    {"charge": c("ca_store_charge"), "desc": "Apples 20,000 kg × ₹0.90/kg/month × 3", "amount": 54000, "gst_rate": 0},
    {"charge": c("hamali_per_bag"), "desc": "Apple crates 1,000 × (₹5 in + ₹5 out)", "amount": 10000, "gst_rate": 0},
    {"charge": c("storage_pallet"), "desc": "Frozen peas 8 pallets × ₹1,200/pallet/month × 3", "amount": 28800, "gst_rate": 18},
    {"charge": c("inward_handling"), "desc": "Frozen peas 8 pallets × 2 moves × ₹250", "amount": 4000, "gst_rate": 18}],
   "totals": {"exempt_value": 64000, "taxable_value": 32800, "cgst_9": 2952, "sgst_9": 2952, "invoice_total": 102704},
   "notes": "Fresh apples = agricultural produce → exempt; frozen peas are processed (blanched/frozen) → 18% (verify). Store reverses common ITC proportionately (rule 42)."},
  {"title": "Bhiwandi 3PL monthly invoice – FMCG client, pallet-days with minimum guarantee", "scale": "scale.medium", "state": "state.MH",
   "header": {"invoice_no": "BHW/3PL/26-27/1123", "period": "Nov 2026 (30 days)", "client": "FMCG company (GSTIN 27…)", "committed_pallets": 700, "rate_per_pallet_day": 14, "e_invoice": "IRN generated"},
   "lines": [
    {"charge": c("storage_pallet"), "desc": "18,600 pallet-days × ₹14", "amount": 260400},
    {"charge": c("minimum_commitment_shortfall"), "desc": "(700×30 = 21,000 − 18,600) × ₹14", "amount": 33600},
    {"charge": c("inward_handling"), "desc": "5,200 cases × ₹4", "amount": 20800},
    {"charge": c("outward_handling"), "desc": "6,100 cases × ₹4", "amount": 24400},
    {"charge": c("pick_pack"), "desc": "1,850 orders × ₹12 + 9,400 units × ₹1.50", "amount": 36300},
    {"charge": c("labelling"), "desc": "4,000 units × ₹0.80", "amount": 3200},
    {"charge": c("wms_fee"), "desc": "Monthly WMS", "amount": 15000},
    {"charge": c("manpower_dedicated"), "desc": "3 dedicated staff × ₹22,000", "amount": 66000},
    {"charge": c("stock_insurance"), "desc": "Share of 3PL's own stock policy (not pure agent)", "amount": 4500}],
   "totals": {"taxable_value": 464200, "cgst_9": 41778, "sgst_9": 41778, "invoice_total": 547756, "tds_194c_2pct": 9284, "net_receivable": 538472},
   "notes": "Mathadi-registered labour used for unloading (cost built into handling rate). Electricity included in pallet rate. Insurance is in the 3PL's name, so it is part of taxable value."},
  {"title": "FTWZ (Panvel) storage invoice to DTA importer – IGST", "scale": "scale.large", "state": "state.MH",
   "header": {"supplier": "FTWZ unit (SEZ, MH)", "client": "Mumbai importer (DTA, GSTIN 27…)", "period": "Nov 2026", "goods": "imported machine spares (warehoused, duty not yet paid)"},
   "lines": [
    {"charge": c("storage_pallet"), "desc": "120 pallets × 30 days × ₹40", "amount": 144000},
    {"charge": c("inward_handling"), "desc": "120 pallets × ₹500", "amount": 60000},
    {"charge": c("bond_documentation"), "desc": "3 SEZ/BE filings × ₹2,500", "amount": 7500}],
   "totals": {"taxable_value": 211500, "igst_18": 38070, "invoice_total": 249570},
   "notes": "Supply by SEZ/FTWZ unit to DTA is inter-state → IGST even though both in Maharashtra. If the importer sells the goods while still in FTWZ, that sale is not a GST supply (Schedule III para 8(a)); buyer pays customs duty + IGST on the DTA bill of entry. Storage for a foreign principal: POS for services on goods physically present is India (sec 13(3)(a) IGST) – export status doubtful (verify)."}
 ],
 "edge_cases": [
  "Cold store holding both potato (exempt) and frozen foods/ice cream (18%) must split lines and reverse common ITC; a single 'storage' line at 0% for a mixed store is wrong.",
  "Rice, pulses, sugar, jaggery, tea, coffee, spices: whether 'agricultural produce' storage is exempt depends on the later-added exemption list – verify item by item (de-husked pulses, polished rice historically disputed).",
  "Seasonal rent charged in full even if farmer lifts early; some states cap rent and prohibit extra charges – a 'service charge' line above the cap may be non-compliant.",
  "Cold-store 'bond' sold multiple times during the season – rent remains due from current holder; bond transfer fees and who pays the advance must be tracked.",
  "Advances to farmers with interest – interest exempt, money-lending law issues; never add GST on interest.",
  "Electricity recovered from a client: if the warehouse service is composite, electricity becomes part of taxable value (18%) despite electricity being exempt per se (verify CBIC clarification); separate meter in client's name + actuals can make it pure agent.",
  "Bare space rent vs warehousing service: if client operates the space with its own staff and the owner only lets it, it is rent (194I 10%, SAC 997212) not storage (194C).",
  "Goods in customs bonded warehouse sold before ex-bond: no GST on the sale; storage charges after the sale billed to the new owner; ex-bond BE in buyer's name.",
  "FTWZ/SEZ supplier billing a DTA client in the same state must charge IGST, not CGST/SGST.",
  "Client's goods in a 3PL warehouse require the 3PL address as an additional place of business in the client's GST registration; otherwise e-way bills and ITC may be questioned.",
  "Minimum guarantee shortfall billed even in months of zero stock – taxable as part of storage consideration.",
  "Damage in storage: credit note reducing storage value vs separate compensation without GST – depends on whether it adjusts consideration.",
  "Marketplace fulfilment fees appear in settlement reports not as a separate invoice line – reconcile with the marketplace's monthly tax invoice.",
  "Potato bag weight differs (50 kg standard; older 85–100 kg sacks) – per-packet vs per-quintal comparisons must normalise weight."
 ],
 "related_verticals": ["vert.agri_mandi_apmc", "vert.road_transport_gta", "vert.rail_freight_multimodal", "vert.ocean_shipping_freight_forwarding", "vert.import_export_trade", "vert.ecommerce_marketplace_seller", "vert.pharma_medical_distribution", "vert.dairy_poultry_fisheries_meat", "vert.agro_processing", "vert.rent_leasing_property", "vert.manpower_security_facility", "vert.financial_services_nbfc"],
 "sources_to_verify": [
  "CBIC Notification 12/2017-CTR – exemption for loading, unloading, packing, storage or warehousing of agricultural produce; later amendment adding rice/pulses/tea/coffee/etc. (exact list)",
  "CBIC Notification 11/2017-CTR – rates for storage & warehousing (SAC 9967) and support services to agriculture (9986)",
  "CBIC clarification on electricity charges recovered by landlords/warehouses as part of composite supply",
  "Rule 33 CGST Rules – pure agent conditions",
  "Warehousing (Development and Regulation) Act 2007 & WDRA regulations; e-NWR repository (NERL, CCRL) fee schedules",
  "UP and West Bengal cold-storage acts/orders – notified seasonal potato rent per quintal/packet for current season",
  "Customs Act 1962 sections 57–59, 65 & Manufacture and Other Operations in Warehouse Regulations 2019",
  "SEZ Act 2005 & SEZ Rules – FTWZ provisions; IGST Act sec 7(5)(b), 16 (zero-rating) and 13(3)(a)",
  "CGST Act Schedule III para 8(a) – supply of warehoused goods before home clearance",
  "CBDT Circular 1/2008 (cold storage TDS 194C) and Income-tax Act 2025 section 393 table entries for contractor/rent",
  "FSSAI licensing for storage; state drug licence norms for pharma warehousing"
 ]
}

ver = write("warehousing_cold_storage_3pl", data)
print("\n".join(ver))
