import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2] / "tools/generators"))
from lib import V, r2, r0, gst_split, back_calc

v = V("repair_maintenance_amc")
R18 = "Maintenance & repair services (SAC 9987) 18% with ITC; unchanged by GST 2.0 (verify)."

# header
v.hf("job_card_no", "Job card / service request no.", "code", ["job no", "JC no", "SR no", "complaint no", "ticket no", "docket"], req=True, ex=["JC-2611-0045", "SR1234567"])
v.hf("complaint_date", "Complaint / booking date", "date", ["call date", "booking date", "received on"])
v.hf("delivery_date", "Delivery / closure date", "date", ["closed on", "delivered on", "ready date"])
v.hf("customer_address_pin", "Site address / PIN", "string", ["site", "address", "location", "PIN"], val="drives visit charge zone and place of supply (location of goods/immovable property)")
v.hf("contract_no", "AMC / CMC contract number", "code", ["AMC no", "contract no", "agreement no", "PO no"], ex=["AMC/LIFT/2026/117"])
v.hf("contract_type", "Contract type", "enum", ["AMC type", "coverage"], enum=["non_comprehensive_amc", "comprehensive_cmc", "labour_only", "on_call", "warranty", "extended_warranty"], al={"en": ["NCAMC", "CAMC", "CMC"]})
v.hf("contract_period_from", "Contract period from", "date", ["period from", "start date"])
v.hf("contract_period_to", "Contract period to", "date", ["period to", "end date", "valid till"], val="typically 12 months; billing quarterly/half-yearly/annual in advance")
v.hf("warranty_status", "Warranty status", "enum", ["warranty", "in warranty", "OOW"], enum=["in_warranty", "out_of_warranty", "extended_warranty", "amc_covered", "goodwill"], al={"en": ["IW", "OOW", "EW"]})
v.hf("oem_claim_no", "OEM warranty claim no.", "code", ["claim no", "warranty claim", "ASC claim"])
v.hf("technician", "Technician / engineer name or ID", "string", ["engineer", "technician", "mechanic", "service man", "attended by"], al={"hi_latn": ["mistri", "karigar"]})
v.hf("estimate_approved", "Estimate approved by customer", "boolean", ["approved", "estimate OK", "customer consent"], val="required before chargeable repair beyond diagnosis")

# line fields
v.fld("item_type", "Equipment / item type", "enum", ["product", "appliance", "equipment", "unit"], req=True, enum=["mobile", "laptop", "desktop", "printer", "tv", "refrigerator", "washing_machine", "ac_split", "ac_window", "vrf_chiller", "ro_purifier", "geyser", "microwave", "lift", "dg_set", "ups_inverter", "cctv", "watch", "bicycle", "footwear", "garment", "other"])
v.fld("brand_model", "Brand & model", "string", ["make", "model", "brand", "model no"], ex=["Samsung Galaxy A35", "Daikin FTKF50", "Kirloskar 62.5 kVA"])
v.fld("serial_imei", "Serial no. / IMEI", "code", ["serial no", "IMEI", "S/N", "ESN"], val="IMEI 15 digits with Luhn check digit")
v.fld("fault_reported", "Fault / complaint reported", "string", ["complaint", "problem", "fault", "issue", "symptom"], ex=["dead", "display broken", "not cooling", "water leakage"], al={"hi_latn": ["kharab", "band", "thanda nahi"]})
v.fld("diagnosis", "Diagnosis / root cause", "string", ["observation", "finding", "fault found"], ex=["PCB failure", "gas leak at flare joint", "membrane choked"])
v.fld("part_no", "Part number / spare code", "code", ["part no", "spare code", "SKU", "P/N"])
v.fld("part_description", "Part / spare description", "string", ["spare", "part", "material", "component"], ex=["Display combo", "Compressor 1.5T", "RO membrane 80 GPD", "Battery"], al={"hi_latn": ["saman", "parts"]})
v.fld("part_hsn", "Part HSN", "code", ["HSN"], ex=["8517", "8415", "8421", "8507", "8714"])
v.fld("part_qty", "Part quantity", "quantity", ["qty", "nos"], unit="unit.piece")
v.fld("part_rate", "Part rate / MRP", "money", ["rate", "MRP", "price"])
v.fld("old_part_returned", "Old/defective part returned", "boolean", ["old part", "defective returned", "DOA"], val="warranty claims require defective part return to OEM")
v.fld("labour_hours", "Labour hours", "quantity", ["hours", "man-hours", "labour time"], unit="unit.hour")
v.fld("labour_rate", "Labour rate / flat repair rate", "money", ["labour", "service charge", "repair charge"])
v.fld("visit_count", "Number of visits", "quantity", ["visits", "calls"], unit="unit.trip")
v.fld("refrigerant_type", "Refrigerant gas type", "enum", ["gas", "refrigerant"], enum=["R22", "R32", "R410A", "R134a", "R290", "R600a"])
v.fld("refrigerant_kg", "Gas quantity (kg)", "quantity", ["kg", "gas qty"], unit="unit.kilogram", val="1-1.5T split typically 0.8-1.3 kg full charge")
v.fld("capacity", "Capacity (ton / kVA / passengers / LPH)", "quantity", ["capacity", "tonnage", "kVA", "TR", "LPH"], ex=["1.5 TR", "62.5 kVA", "8 passenger"])
v.fld("units_covered", "Units / machines covered under AMC", "quantity", ["no. of units", "machines", "assets"], unit="unit.piece")
v.fld("visits_per_year", "Preventive visits per year", "quantity", ["PM visits", "preventive maintenance", "services per year"], unit="unit.trip", ex=[4, 12])
v.fld("billing_frequency", "AMC billing frequency", "enum", ["billing cycle", "payment terms"], enum=["monthly", "quarterly", "half_yearly", "annual_advance", "per_visit"])
v.fld("running_hours", "Running hours (DG / compressor)", "quantity", ["RH", "HMR", "hour meter"], unit="unit.hour")
v.fld("tds_reading", "Water TDS reading (RO)", "quantity", ["TDS", "ppm"], unit="unit.unit_generic", ex=[85, 450])
v.fld("warranty_on_repair_days", "Warranty on repair (days)", "quantity", ["repair warranty", "service warranty"], unit="unit.day", ex=[30, 90, 180])
v.fld("sac_hsn", "SAC / HSN of line", "code", ["SAC", "HSN/SAC"], req=True, ex=["998713", "998715", "998718", "8415"])
v.fld("gst_rate", "GST rate %", "percent", ["GST %"], enum=["0", "5", "18"])
v.fld("line_amount", "Line amount", "money", ["amount", "total"], req=True, val="qty*rate - discount (±₹0.5)")

# charges
v.chg("inspection_diagnosis_charge", "Inspection / diagnosis / estimation charge", "charge", "Fee to open and diagnose the unit; usually 'adjustable against repair' if the customer approves the estimate, else retained.", ["inspection charge", "diagnosis charge", "checking charge", "estimation fee", "service check"], ["inspection", "diagnosis", "checking", "estimation", "estimate charge"], ["flat"], "flat; if repair approved: adjust (net 0) else bill", "own_rate", 18, sac="998715", itc="available", notes=R18, conf="common_practice", al={"hi_latn": ["checking charge", "jaanch", "dikhai"]}, rng={"INR_mobile_shop": [0, 300], "INR_brand_service": [250, 600]}, edge="Shown as 'adjusted' negative line when repair proceeds.")
v.chg("visit_charge", "Visit / call / service-call charge", "charge", "Technician visit to home/site; minimum charge regardless of work. Platforms call it 'visitation fee'.", ["visit charge", "call charge", "service call", "visiting charge", "callout fee", "minimum charge"], ["visit charge", "visiting charge", "call charge", "service call", "minimum visit"], ["flat", "minimum_charge", "per_trip"], "flat per visit (zone-based); waived/adjusted if repair done", "own_rate", 18, sac="998715", itc="available", notes=R18, al={"hi_latn": ["visit charge", "aane ka charge"]}, basis="f:visit_count", rng={"INR": [99, 500]})
v.chg("labour_charge", "Labour / repair / service charge", "base_value", "Labour for repair, fixed per job type (flat-rate menu) or per hour.", ["labour", "labor", "repair charge", "service charge", "workmanship", "fitting charge"], ["labour", "labor", "repair charge", "service charge", "fitting"], ["flat", "per_time"], "flat_rate(job) | hours * labour_rate", "own_rate", 18, sac="998715", itc="available", notes="SAC by equipment: 998712 office machines, 998713 computers, 998715 household appliances, 998716 telecom (mobiles), 998717 commercial/industrial machinery, 998718 lifts, 998719 other. Verify 6-digit codes.", conf="common_practice", al={"hi_latn": ["mazdoori", "majduri", "banwai", "repairing"], "mr_latn": ["majuri"], "ta_latn": ["kooli"], "te_latn": ["kooli"]}, regex=["(?i)lab(ou)?r\\s*(chg|charges?)?", "(?i)service\\s*chg"], basis="f:labour_hours", co=["f:part_description"])
v.chg("spare_parts", "Spare parts / material", "base_value", "Parts fitted during repair, billed at MRP/rate with own HSN; most parts 18% under GST 2.0 (bicycle parts 5%).", ["spare", "parts", "material", "component", "replacement part"], ["spare", "part", "material", "replaced"], ["per_piece"], "qty * part_rate", "own_rate", 18, sac="8473", itc="available", notes="When separately itemised, parts are commonly taxed at their own HSN rate and labour at 18%; if a single lump-sum repair price, it's a composite supply (principal = repair service 18%).", conf="common_practice", basis="f:part_qty", co=["f:part_no", "f:part_hsn"])
v.chg("consumables", "Consumables / sundries (solder, paste, gas, cleaning)", "charge", "Small consumables billed lump-sum.", ["consumables", "sundries", "misc material", "cleaning chemical", "thermal paste"], ["consumable", "sundry", "misc material"], ["flat", "percent_of_line"], "flat | labour * pct", "follows_principal", 18, sac="998715", itc="available")
v.chg("pcb_repair", "PCB / board-level repair", "base_value", "Chip-level repair of PCB/motherboard instead of replacement (AC, washing machine, TV, mobile).", ["PCB repair", "board repair", "chip level", "motherboard repair", "IC change"], ["pcb", "board repair", "chip level", "motherboard"], ["flat"], "flat by board type", "own_rate", 18, sac="998715", itc="available", notes=R18)
v.chg("gas_charging", "AC / fridge gas filling (per kg / top-up)", "base_value", "Refrigerant charging after leak repair; billed per kg or flat top-up by gas type.", ["gas filling", "gas charging", "gas refill", "refrigerant top up", "gas top-up"], ["gas filling", "gas charging", "gas refill", "r32", "r410", "r22"], ["per_weight", "flat"], "kg * rate[gas_type]  |  flat full charge", "own_rate", 18, sac="998715", itc="available", notes="Composite with repair service (18%); refrigerant itself 2903 at 18%.", conf="common_practice", basis="f:refrigerant_kg", al={"hi_latn": ["gas bharai", "gas dalwana"]}, rng={"INR_per_kg_R32": [1200, 3000], "INR_full_charge_split": [2000, 4500]})
v.chg("leak_brazing", "Leak test & brazing / flare work", "charge", "Nitrogen pressure test, brazing, flare joint repair.", ["leak test", "brazing", "welding", "nitrogen test", "flaring"], ["leak", "brazing", "nitrogen", "flare"], ["flat"], "flat", "own_rate", 18, sac="998715", itc="available")
v.chg("ac_service_wet", "AC wet / jet service", "base_value", "Periodic AC cleaning (jet pump wash) per unit; 'foam jet' premium.", ["AC service", "jet service", "wet service", "foam wash", "dry service"], ["ac service", "jet service", "wet service", "foam"], ["per_unit"], "units * rate[split/window]", "own_rate", 18, sac="998715", itc="available", rng={"INR_split": [400, 900]})
v.chg("installation_uninstallation", "Installation / uninstallation / shifting", "charge", "AC install with copper pipe per foot, stand, drain pipe; uninstall/reinstall on shifting.", ["installation", "uninstallation", "shifting", "dismantling", "copper pipe", "stand"], ["installation", "uninstall", "dismantle", "copper pipe", "outdoor stand"], ["flat", "per_length"], "flat + extra_pipe_ft * rate_per_ft", "own_rate", 18, sac="998734", itc="available", notes="Installation SAC 99873x 18%; copper pipe as goods 7411 18% if itemised (verify).", conf="common_practice", co=["chg.installation"])
v.chg("ro_service", "RO / water purifier service", "base_value", "Periodic RO service: filter change, sanitisation, TDS adjust.", ["RO service", "purifier service", "filter change", "membrane change", "candle change"], ["ro service", "purifier", "filter change", "membrane", "candle"], ["flat", "per_piece"], "service_fee + filters", "own_rate", 18, sac="998715", itc="available", al={"hi_latn": ["filter badalna", "candle"]}, basis="f:tds_reading")
v.chg("ro_filter_kit", "RO filter kit / membrane / UV lamp", "base_value", "Sediment, pre-carbon, post-carbon, membrane, UV lamp — goods 8421 18%.", ["filter kit", "sediment filter", "carbon filter", "RO membrane", "UV lamp", "spun"], ["sediment", "carbon", "membrane", "uv lamp", "spun filter"], ["per_piece"], "qty * mrp", "own_rate", 18, sac="842121", itc="available", notes="Water filter parts 8421 at 18% (verify GST 2.0).", conf="verify")
v.chg("amc_fee_non_comprehensive", "AMC fee — non-comprehensive (labour only)", "base_value", "Annual maintenance contract covering preventive visits and breakdown labour; parts charged extra.", ["AMC", "NCAMC", "non-comprehensive AMC", "labour AMC", "service contract"], ["amc", "annual maintenance", "non comprehensive", "ncamc", "labour amc"], ["per_time", "per_unit"], "units * annual_rate (billed per billing_frequency in advance)", "own_rate", 18, sac="998719", itc="available", notes=R18 + " Time of supply: invoice issued for each period in advance (continuous supply of services, sec 31(5)).", conf="common_practice", basis="f:units_covered", co=["f:visits_per_year", "chg.amc"])
v.chg("cmc_fee_comprehensive", "CMC / comprehensive AMC fee (labour + parts)", "base_value", "Comprehensive contract including parts (except listed exclusions — consumables, plastic parts, gas, ropes). Priced as % of equipment value (8-15%).", ["CMC", "CAMC", "comprehensive AMC", "comprehensive maintenance", "full service contract"], ["cmc", "camc", "comprehensive"], ["percent_of_base", "per_unit"], "equipment_value * cmc_pct/100 per year", "own_rate", 18, sac="998719", itc="available", notes="Composite supply — principal is maintenance service; parts replaced under CMC are not separately taxed (no further consideration). ITC on parts available.", conf="common_practice", rng={"pct_equipment_value": [6, 15]})
v.chg("amc_exclusion_parts", "Parts excluded from AMC / CMC", "base_value", "Parts outside AMC cover (e.g., ropes & sheaves in lift CMC, PCB in RO NCAMC) billed separately.", ["excluded parts", "non-covered parts", "chargeable parts"], ["excluded", "not covered", "chargeable"], ["per_piece"], "qty * rate", "own_rate", 18, sac="8431", itc="available", notes="HSN of the part (lift parts 8431 18%).", conf="common_practice")
v.chg("lift_amc", "Lift / elevator maintenance (AMC/CMC)", "base_value", "Monthly/quarterly maintenance of lifts/escalators with breakdown call-outs; 24x7 rescue; priced per lift per year by stops and capacity.", ["lift AMC", "elevator maintenance", "lift CMC", "escalator AMC"], ["lift", "elevator", "escalator"], ["per_unit", "per_time"], "lifts * annual_rate(stops, capacity, type)", "own_rate", 18, sac="998718", itc="available", notes=R18, conf="common_practice", rng={"INR_per_lift_year_ncamc": [15000, 40000], "INR_per_lift_year_cmc": [40000, 120000]})
v.chg("lift_statutory_inspection", "Lift licence / annual inspection fee (state)", "reimbursement", "Annual inspection/licence renewal fee payable to state Electrical Inspectorate / Lift Inspector under state Lifts Act; AMC firm may pay and recover.", ["lift licence", "inspection fee", "lift renewal", "electrical inspector fee"], ["lift licence", "inspector fee", "renewal fee"], ["actuals"], "actual govt fee", "not_applicable", inv=False, notes="Recoverable as pure agent (Rule 33) if paid in client's name and shown at actuals.", conf="verify")
v.chg("dg_amc", "Generator (DG set) AMC", "base_value", "DG AMC per kVA or per set with services by running hours (every 250/500 hrs); oil/filters extra in NCAMC.", ["DG AMC", "genset AMC", "generator maintenance", "DG service"], ["dg", "genset", "generator", "kva"], ["per_unit", "per_time"], "kVA * rate_per_kVA | per set per year", "own_rate", 18, sac="998717", itc="available", basis="f:running_hours")
v.chg("dg_oil_filters", "Lube oil / filters (DG, compressor)", "base_value", "Engine oil, coolant, oil/fuel/air filters supplied in service.", ["engine oil", "lube oil", "oil filter", "fuel filter", "air filter", "coolant"], ["engine oil", "lube", "oil filter", "air filter", "coolant"], ["per_volume", "per_piece"], "litres * rate + filters", "own_rate", 18, sac="2710", itc="available", notes="Lubricating oil 2710 18% (GST, unlike fuels). Verify.", conf="verify")
v.chg("dg_diesel_actuals", "Diesel for DG at actuals", "reimbursement", "Diesel bought by O&M operator and recovered at actuals.", ["diesel", "HSD", "fuel at actuals"], ["diesel", "hsd"], ["actuals"], "litres * pump price (actual bills)", "non_gst", inv=False, notes="Diesel is outside GST. If operator buys in own name and recovers, it's part of their consideration (sec 15) and may attract GST on the O&M service value — pure-agent conditions decide. Verify.", conf="verify")
v.chg("it_amc_per_device", "Computer / IT AMC per device", "base_value", "Desktops, laptops, printers, network AMC per device per year; resident engineer optional.", ["IT AMC", "computer AMC", "desktop AMC", "printer AMC", "network AMC"], ["computer amc", "it amc", "desktop", "printer amc"], ["per_unit", "per_time"], "devices * rate_per_device_year", "own_rate", 18, sac="998713", itc="available", basis="f:units_covered")
v.chg("resident_engineer", "Resident / onsite engineer", "base_value", "Dedicated engineer stationed at client per month.", ["resident engineer", "onsite engineer", "FMS", "facility management"], ["resident engineer", "onsite engineer", "fms"], ["per_time"], "months * monthly_rate", "own_rate", 18, sac="998713", itc="available", notes="If supply of manpower, SAC 9985; TDS 194C/194J by client (verify).", conf="verify")
v.chg("data_recovery", "Data recovery / backup / OS install", "charge", "Software/data services on repair job.", ["data recovery", "backup", "OS installation", "formatting", "software installation"], ["data recovery", "backup", "formatting", "os install"], ["flat"], "flat", "own_rate", 18, sac="998713", itc="available")
v.chg("screen_replacement", "Mobile screen / battery replacement (part + labour)", "base_value", "Typical mobile repair: display combo + fitting; often quoted as one price.", ["screen replacement", "display change", "battery replacement", "combo", "folder"], ["display", "screen", "combo", "folder", "battery"], ["flat"], "part_price + fitting_labour", "own_rate", 18, sac="8517", itc="available", notes="Mobile parts 18%. Single combined price = composite; principal often the part → 18% either way.", conf="common_practice", al={"hi_latn": ["display badalna", "touch lagana", "folder"]})
v.chg("warranty_repair_nil", "Warranty repair (nil charge to customer)", "informational", "In-warranty repair: customer pays nothing; job card shows parts and labour at ₹0; OEM pays ASC via claim.", ["warranty", "in warranty", "free of cost", "FOC", "IW"], ["warranty", "in warranty", "free of cost", "foc"], ["manual"], "customer_amount = 0", "not_applicable", inv=False, notes="CBIC circular on warranty replacement (Jul 2023, 195/07/2023-GST — verify): no GST on replacement parts/repair supplied free by manufacturer under warranty; no ITC reversal.", conf="verify")
v.chg("oem_warranty_claim", "OEM warranty labour claim (ASC → OEM)", "base_value", "Authorised service centre bills OEM for warranty labour/handling per claim at flat rates.", ["warranty claim", "ASC claim", "labour claim", "service claim"], ["warranty claim", "claim", "asc"], ["per_unit"], "claims * flat_rate[job_type]", "own_rate", 18, sac="998715", itc="available", notes="B2B invoice to OEM 18%; if ASC replaces parts from own stock and OEM pays, ASC bills parts to OEM (verify per circular).", conf="common_practice", roles=["role.repairer"])
v.chg("extended_warranty_sale", "Extended warranty sale", "base_value", "EW plan sold by service centre/retailer for 1-3 extra years.", ["extended warranty", "EW", "protection plan", "care plan"], ["extended warranty", "ew plan", "protection plan"], ["flat", "percent_of_base"], "pct of product value", "own_rate", 18, sac="998719", itc="available", conf="common_practice", co=["chg.extended_warranty"])
v.chg("estimate_revision", "Estimate revision / additional work", "charge", "Additional work found after opening, billed after fresh approval.", ["additional work", "extra work", "revised estimate"], ["additional", "extra work", "revised"], ["flat"], "approved_amount", "follows_principal", 18, sac="998715", itc="available")
v.chg("pickup_drop", "Pick-up & drop charge", "charge", "Collect and return device/appliance.", ["pickup", "pick up and drop", "collection charge", "transportation"], ["pickup", "pick-up", "drop", "collection"], ["flat", "per_trip"], "flat per trip", "follows_principal", 18, sac="998715", itc="available")
v.chg("express_charge", "Express / same-day / emergency surcharge", "charge", "Premium for same-day, night or holiday service; 24x7 breakdown.", ["express", "urgent", "same day", "emergency", "night call", "holiday charge"], ["express", "urgent", "same day", "emergency", "night"], ["flat", "percent_of_base"], "flat | labour * pct", "follows_principal", 18, sac="998715", itc="available")
v.chg("storage_unclaimed", "Storage / unclaimed item charge", "charge", "Per-day storage after ready date; disposal after notice period (30-90 days).", ["storage charge", "unclaimed", "demurrage", "late collection"], ["storage", "unclaimed", "not collected"], ["per_time"], "days_after_grace * per_day", "follows_principal", 18, sac="998715", itc="available", edge="Job-card terms usually say items not collected in 90 days will be disposed; disposal sale is a supply of goods.")
v.chg("old_part_exchange", "Old part / unit exchange credit", "discount", "Credit for old battery, compressor, motor returned (scrap value).", ["exchange", "old battery", "buyback", "scrap value", "old unit"], ["exchange", "old battery", "buyback", "scrap"], ["flat"], "credit = scrap/exchange value", "not_applicable", inv=False, notes="Exchange is a barter: two supplies; the old part bought from unregistered customer has no GST; the new part taxed on full transaction value (exchange value is consideration) — sec 15. Verify practice.", conf="verify", co=["chg.exchange_buyback"])
v.chg("tailoring_alteration", "Tailoring / alteration charge", "base_value", "Alterations (hem, fitting, zip change), stitching.", ["alteration", "stitching", "tailoring", "fitting", "hemming", "fall pico"], ["alteration", "stitching", "fall", "pico", "hemming", "zip"], ["per_piece"], "pieces * rate", "own_rate", 5, sac="998821", itc="available", notes="Tailoring services 5% (verify GST 2.0 entry); usually nano and unregistered.", conf="verify", al={"hi_latn": ["silai", "alteration", "fall pico", "kachcha"], "bn_latn": ["selai"], "ta_latn": ["thayyal"], "gu_latn": ["silai"]}, scales=["scale.nano", "scale.micro"])
v.chg("cobbler_repair", "Footwear / bag repair (cobbler)", "base_value", "Stitching, sole, heel tip, polish, zip, bag repair.", ["cobbler", "shoe repair", "sole", "heel", "polish", "stitching"], ["sole", "heel", "polish", "shoe repair", "chappal"], ["per_piece"], "pieces * rate", "own_rate", 18, sac="998721", itc="available", notes="Footwear & leather goods repair 998721 (18% if registered — nano cobblers are unregistered).", conf="verify", al={"hi_latn": ["mochi", "joota silai", "chappal repair", "polish"], "ta_latn": ["cheruppu thaippu"], "mr_latn": ["chambhar"]}, scales=["scale.nano"])
v.chg("watch_repair", "Watch / clock repair", "base_value", "Battery change, strap, glass, servicing, overhaul.", ["watch repair", "battery change", "cell change", "strap", "glass change", "overhaul"], ["watch", "cell change", "battery change", "strap", "glass"], ["flat", "per_piece"], "service fee + parts", "own_rate", 18, sac="998722", itc="available", notes="Watch repair 998722 18%; watch battery (cell 8506) 18%.", conf="verify", al={"hi_latn": ["ghadi repair", "cell dalna"]})
v.chg("bicycle_repair", "Bicycle repair / puncture", "base_value", "Puncture, tube change, brake, chain, overhaul.", ["puncture", "tube change", "cycle repair", "overhaul", "chain", "brake"], ["puncture", "tube", "cycle repair", "chain", "overhaul"], ["per_piece", "flat"], "fee + parts", "own_rate", 18, sac="998714", itc="available", notes="Bicycle parts (8714) 5% under GST 2.0; repair labour 18% (verify). Mostly nano, unregistered.", conf="verify", al={"hi_latn": ["puncture", "panchar", "cycle ki dukaan"]}, scales=["scale.nano", "scale.micro"])
v.chg("plumbing_electrical_call", "Plumber / electrician service call", "base_value", "Per-job or per-visit rate (tap fix, switchboard, fan install), with minimum visit charge.", ["plumber", "electrician", "tap repair", "fan installation", "switch board", "wiring", "leakage"], ["plumber", "electrician", "tap", "fan install", "switch", "wiring", "leak"], ["flat", "minimum_charge"], "max(min_charge, sum(job_rate))", "own_rate", 18, sac="995461", itc="available", notes="Electrical/plumbing installation services (9954) or repair of household appliances (9987) — both 18%. Via ECO: sec 9(5) housekeeping (plumbing, carpentry) → ECO pays GST unless provider is registered (verify).", conf="verify", al={"hi_latn": ["mistri", "plumber", "bijli wala", "fitting"], "ta_latn": ["kuzhai velai"]})
v.chg("carpentry_painting_call", "Carpentry / painting / pest control service call", "base_value", "Home handyman services.", ["carpenter", "carpentry", "painting", "pest control", "termite"], ["carpenter", "painting", "pest control", "termite"], ["flat", "per_area"], "per job | sq ft * rate", "own_rate", 18, sac="998533", itc="available", notes="Pest control 998531/998533 — verify; carpentry repair 18%.", conf="verify")
v.chg("platform_visitation_fee", "Platform visitation / convenience fee (home-services app)", "charge", "App charges customer a visitation/convenience/safety fee besides service price.", ["visitation fee", "convenience fee", "platform fee", "safety fee"], ["visitation fee", "convenience fee", "platform fee"], ["flat"], "flat per booking", "own_rate", 18, sac="998599", itc="available", notes="Platform's own supply, 18%. Verify SAC.", conf="verify", roles=["role.ecommerce_operator"], co=["chg.platform_fee"])
v.chg("eco_9_5_gst", "GST paid by ECO under sec 9(5) on housekeeping services", "tax", "For plumbing, carpentry etc. booked through an ECO where the provider is unregistered, the ECO is liable to pay GST as if it were the supplier.", ["GST by ECO", "sec 9(5)", "tax paid by operator"], ["9(5)", "operator liable"], ["percent_of_base"], "service_value * 18%", "own_rate", 18, sac="998533", itc="not_available", notes="Not applicable where provider is liable for registration under sec 22(1) (proviso). Verify notification.", conf="verify", roles=["role.ecommerce_operator"])
v.chg("partner_commission", "Platform commission on partner earnings", "deduction", "Platform deducts take rate from technician's earnings; invoices 18% GST.", ["commission", "take rate", "platform fee to partner"], ["commission", "take rate"], ["percent_of_base"], "job_value * pct", "own_rate", 18, sac="998599", itc="available", conf="verify", rng={"pct": [15, 30]})
v.chg("minimum_wage_labour_component", "Labour cost component (AMC manpower at minimum wage)", "informational", "AMC/FM contracts with deployed manpower must pay at least state minimum wages + PF 13%/ESI 3.25% employer; quoted bids below are rejected by govt buyers.", ["minimum wages", "labour component", "PF ESI", "statutory cost"], ["minimum wage", "pf", "esi", "vda"], ["formula"], "basic+VDA (state notified) * days + employer PF (12%+admin) + ESI 3.25% + bonus 8.33% + margin", "not_applicable", inv=False, notes="Labour Codes (in force from 21 Nov 2025 — verify) replace older wage laws; state minimum wage + VDA revised Apr/Oct.", conf="verify")
v.chg("advance_against_amc", "Advance against AMC / estimate", "advance", "Advance paid on approval of estimate or AMC start.", ["advance", "deposit", "booking amount"], ["advance", "deposit"], ["flat", "percent_of_base"], "pct of estimate", "own_rate", 18, sac="998715", itc="available", notes="GST on advance for services at receipt (receipt voucher).", conf="statutory", co=["chg.advance_adjusted"])
v.chg("penalty_sla_deduction", "SLA penalty / downtime deduction (by client)", "deduction", "Client deducts for breach of response/uptime SLA (e.g., lift down > 24h).", ["SLA penalty", "downtime deduction", "penalty", "uptime shortfall"], ["sla", "penalty", "downtime"], ["percent_of_base", "flat"], "per hour/day of breach * rate, capped", "not_applicable", inv=False, notes="Per CBIC Circular 178/10/2022, penalties for breach are generally not consideration for a separate supply (verify per contract).", conf="verify", co=["chg.liquidated_damages"])
v.chg("gst_tds_govt_amc", "GST TDS on AMC for govt / PSU", "tax_withholding", "Govt/PSU deducts 2% GST TDS when contract value > ₹2.5 L.", ["GST TDS", "TDS u/s 51"], ["gst tds", "sec 51"], ["percent_of_base"], "taxable_value * 2%", "not_applicable", inv=False, conf="statutory", co=["chg.gst_tds"])
v.chg("it_tds_194c", "Income-tax TDS on repair/AMC (194C / 393)", "tax_withholding", "Business clients deduct TDS on AMC/repair: 194C (1%/2%) — or 194J if technical services (verify).", ["TDS", "194C", "TDS on contract"], ["tds", "194c", "393"], ["percent_of_base"], "invoice value excl GST * 1% (indiv/HUF) or 2% (others); thresholds ₹30k single / ₹1 L aggregate", "not_applicable", inv=False, notes="it_1961: 194C; it_2025: 393(1) Table — contractor payments (verify sl. no.). TDS on value excluding GST when GST shown separately.", conf="verify", co=["chg.tds_income_tax"])
v.chg("nano_cash_repair", "Nano repairer cash job (no bill)", "base_value", "Street-side mobile/cycle/cobbler/tailor job paid in cash; no bill or a token slip.", ["repairing", "kaam", "mazdoori"], ["repair", "repairing", "theek"], ["flat"], "quoted price", "not_applicable", inv=False, notes="Unregistered below ₹20 L services threshold; no GST.", conf="statutory", al={"hi_latn": ["theek karna", "repairing", "mazdoori"]}, scales=["scale.nano"])

data = {
    "id": "vert.repair_maintenance_amc",
    "name": "Repair, maintenance, AMC/CMC and home-service calls",
    "sector": "services",
    "summary": "Repair shops (mobile, electronics, appliances, watches, bicycles, footwear, garments), authorised service centres, AMC/CMC providers (lifts, DG sets, IT, AC/HVAC, RO) and home-service technicians. Billing combines inspection/visit charge, labour (flat menu or hourly), parts at HSN rate, consumables and gas per kg, with estimates/job cards before work, warranty (nil to customer, claim to OEM) vs chargeable repairs, and periodic AMC invoices billed in advance. Repair/maintenance services (SAC 9987) are 18% with ITC; parts mostly 18% under GST 2.0 (bicycle parts 5%); tailoring 5% (verify). Govt/PSU AMCs carry GST TDS 2% and income-tax TDS (194C → s.393). Nano repairers (cobbler, cycle, tailor, mobile kiosk) are unregistered and bill in cash.",
    "subsegments": [
        {"id": "vert.repair_maintenance_amc.mobile_repair", "name": "Mobile / tablet repair shops and kiosks", "notes": "From footpath kiosks to brand service centres.", "billing_specifics": ["Single quoted price per job (display combo, battery)", "IMEI on job card", "Warranty on repair 30-90 days", "Brand ASC: job sheet + tax invoice; IW nil"]},
        {"id": "vert.repair_maintenance_amc.appliance_service", "name": "Home appliance repair (AC, fridge, washing machine, TV, microwave)", "notes": "Brand ASCs and independent technicians.", "billing_specifics": ["Visit charge + labour + parts", "Gas filling per kg", "PCB repair vs replace", "Estimate approval before work"]},
        {"id": "vert.repair_maintenance_amc.amc_cmc_general", "name": "AMC / CMC contracts (office equipment, HVAC, RO, CCTV)", "notes": "Annual contracts billed in advance.", "billing_specifics": ["NCAMC (labour only) vs CMC (labour + parts)", "Billing quarterly/annual in advance", "Exclusion list", "Visit reports as annexure"]},
        {"id": "vert.repair_maintenance_amc.lift_escalator", "name": "Lift & escalator maintenance", "notes": "OEMs (Otis, Kone, Schindler, Johnson) and independents.", "billing_specifics": ["Per lift per year", "CMC excludes ropes, sheaves, controllers (varies)", "State lift licence/inspection renewals", "24x7 rescue SLA"]},
        {"id": "vert.repair_maintenance_amc.dg_power_backup", "name": "DG set / UPS / inverter AMC", "notes": "Gensets per kVA, UPS battery replacement.", "billing_specifics": ["Service per running hours", "Lube oil & filters extra in NCAMC", "Diesel at actuals (non-GST)"]},
        {"id": "vert.repair_maintenance_amc.it_amc", "name": "Computer / IT / printer AMC", "notes": "Per-device AMC, resident engineers, toner cost-per-copy.", "billing_specifics": ["Per device per year", "Resident engineer per month", "TDS 194C/194J by client", "Cost per copy (printers) metered"]},
        {"id": "vert.repair_maintenance_amc.ro_water_purifier", "name": "RO / water purifier service", "notes": "Kent, Aquaguard (Eureka Forbes) and local RO techs.", "billing_specifics": ["Filter kit replacement", "AMC with 2-4 services/year", "TDS reading on job sheet"]},
        {"id": "vert.repair_maintenance_amc.home_services_platform", "name": "Home services via platform (Urban Company-type)", "notes": "Plumbing, electrical, carpentry, appliance repair, cleaning, pest control.", "billing_specifics": ["Customer invoice for service + separate platform/visitation fee invoice", "Housekeeping services (plumbing/carpentry) under sec 9(5): ECO pays GST if provider unregistered", "Commission deducted from partner"]},
        {"id": "vert.repair_maintenance_amc.plumber_electrician", "name": "Independent plumbers / electricians", "notes": "Per visit, per job, minimum charge.", "billing_specifics": ["Cash/UPI; material bought by customer or added at cost", "Mostly unregistered"]},
        {"id": "vert.repair_maintenance_amc.nano_artisan_repair", "name": "Cobbler, tailor alterations, watch & bicycle repair", "notes": "Footpath/one-room artisans.", "billing_specifics": ["No bill; token slip for tailor", "Price per piece", "Unregistered"]}
    ],
    "typical_roles": ["role.repairer", "role.service_provider", "role.contractor", "role.sub_contractor", "role.retailer", "role.ecommerce_seller", "role.aggregator", "role.govt_supplier"],
    "typical_channels": ["chan.walk_in_counter", "chan.door_to_door", "chan.tele_order", "chan.marketplace", "chan.b2b_credit", "chan.b2g_tender", "chan.gem_portal", "chan.subscription"],
    "hsn_sac": [
        {"code": "998711", "description": "Maintenance & repair of fabricated metal products (except machinery)", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
        {"code": "998712", "description": "Maintenance & repair of office and accounting machinery", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
        {"code": "998713", "description": "Maintenance & repair of computers and peripherals", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
        {"code": "998714", "description": "Maintenance & repair of transport machinery (incl. bicycles — verify)", "gst_rate_pct": 18, "notes": "Motor vehicle repair at workshops: see automobile vertical", "confidence": "verify"},
        {"code": "998715", "description": "Maintenance & repair of electrical household appliances", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
        {"code": "998716", "description": "Maintenance & repair of telecom equipment (mobiles)", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
        {"code": "998717", "description": "Maintenance & repair of commercial and industrial machinery (DG sets)", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
        {"code": "998718", "description": "Maintenance & repair of elevators and escalators", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
        {"code": "998719", "description": "Maintenance & repair of other machinery and equipment", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
        {"code": "998721", "description": "Repair of footwear and leather goods", "gst_rate_pct": 18, "notes": "", "confidence": "verify"},
        {"code": "998722", "description": "Repair of watches, clocks and jewellery", "gst_rate_pct": 18, "notes": "", "confidence": "verify"},
        {"code": "998723", "description": "Repair of garments and household textiles", "gst_rate_pct": 18, "notes": "Tailoring services 5% (verify entry)", "confidence": "verify"},
        {"code": "99873", "description": "Installation services (AC, machinery, electrical)", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
        {"code": "995461", "description": "Electrical installation services", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
        {"code": "995465", "description": "Plumbing and drain-laying", "gst_rate_pct": 18, "notes": "verify code", "confidence": "verify"},
        {"code": "8517", "description": "Mobile phone parts", "gst_rate_pct": 18, "notes": "", "confidence": "common_practice"},
        {"code": "8415", "description": "AC parts", "gst_rate_pct": 18, "notes": "ACs moved to 18% under GST 2.0", "confidence": "statutory"},
        {"code": "8421", "description": "Water filter parts / RO", "gst_rate_pct": 18, "notes": "verify", "confidence": "verify"},
        {"code": "8714", "description": "Bicycle parts", "gst_rate_pct": 5, "notes": "GST 2.0", "confidence": "verify"},
        {"code": "8507", "description": "Batteries (inverter/UPS/mobile)", "gst_rate_pct": 18, "notes": "", "confidence": "verify"}
    ],
    "billing_models": ["bm.per_piece", "bm.time_based", "bm.subscription", "bm.contract_rate", "bm.cost_plus", "bm.commission", "bm.metered_usage", "bm.free_of_cost"],
    "uses_universal_charges": ["chg.base_price", "chg.mrp", "chg.installation", "chg.commissioning", "chg.amc", "chg.extended_warranty", "chg.exchange_buyback", "chg.delivery_charge", "chg.convenience_fee", "chg.platform_fee", "chg.advance_adjusted", "chg.special_discount", "chg.cash_discount", "chg.round_off", "chg.cgst", "chg.sgst", "chg.igst", "chg.utgst", "chg.gst_tds", "chg.gst_tcs", "chg.tds_income_tax", "chg.liquidated_damages", "chg.retention_money", "chg.security_deposit_deduction", "chg.reimbursement_pure_agent", "chg.late_payment_interest"],
    "computation_order": [
        {"step": 1, "name": "Inspection / visit", "formula": "inspection_fee + visit_charge; if estimate approved and policy='adjustable', add negative 'adjusted' line", "output": "callout_net"},
        {"step": 2, "name": "Labour", "formula": "sum(flat_job_rate) or hours * labour_rate (+ express surcharge %)", "output": "labour_total"},
        {"step": 3, "name": "Parts by HSN", "formula": "sum(qty * rate) grouped by GST rate (18% default; 5% bicycle parts)", "output": "parts_by_rate"},
        {"step": 4, "name": "Gas / consumables", "formula": "refrigerant_kg * rate_per_kg + consumables", "output": "gas_consumables"},
        {"step": 5, "name": "Discounts / exchange", "formula": "less on-invoice discounts; exchange credit (barter — value full new part)", "output": "discounts"},
        {"step": 6, "name": "Taxable value per rate", "formula": "group lines by rate", "output": "taxable_by_rate"},
        {"step": 7, "name": "GST", "formula": "CGST+SGST (intra) / IGST (inter); place of supply for repair = location where performed / goods located (sec 12(3)/13(3))", "output": "gst"},
        {"step": 8, "name": "AMC periodic billing", "formula": "annual_fee / periods per billing_frequency, invoiced at start of each period (sec 31(5) continuous supply)", "output": "period_invoice_value"},
        {"step": 9, "name": "Withholdings (B2B/B2G)", "formula": "GST TDS 2% of taxable (govt, contract > ₹2.5 L); IT TDS 194C 1%/2% of value excl GST; SLA penalties; retention", "output": "net_receivable"},
        {"step": 10, "name": "Round off", "formula": "round to rupee", "output": "grand_total"}
    ],
    "documents": [
        {"doc": "doc.job_card", "when": "on receiving device/complaint; lists fault, accessories, estimate, terms (90-day disposal)", "mandatory": False},
        {"doc": "doc.estimate_kacha_bill", "when": "estimate before chargeable repair", "mandatory": False},
        {"doc": "doc.quotation", "when": "AMC/CMC offer", "mandatory": False},
        {"doc": "doc.service_invoice", "when": "repair/AMC billing", "mandatory": False},
        {"doc": "doc.tax_invoice", "when": "every taxable supply by registered repairer", "mandatory": True},
        {"doc": "doc.work_order", "when": "B2B/B2G AMC", "mandatory": False},
        {"doc": "doc.purchase_order", "when": "corporate AMC/repairs", "mandatory": False},
        {"doc": "doc.receipt_voucher", "when": "advance against estimate/AMC", "mandatory": True},
        {"doc": "doc.delivery_challan", "when": "unit taken to workshop / sent to OEM for repair (not a supply)", "mandatory": False},
        {"doc": "doc.warranty_card", "when": "warranty eligibility check", "mandatory": False},
        {"doc": "doc.credit_note", "when": "AMC cancellation / overbilling", "mandatory": False},
        {"doc": "doc.cash_memo", "when": "unregistered repairers", "mandatory": False},
        {"doc": "doc.tds_certificate", "when": "B2B clients deducting TDS (Form 16A / 2025 Act equivalent)", "mandatory": False},
        {"doc": "doc.marketplace_settlement", "when": "platform payouts to partners", "mandatory": False},
        {"doc": "doc.gem_contract", "when": "AMC procured on GeM", "mandatory": False}
    ],
    "taxes": [
        {"tax": "tax.gst.cgst", "when": "intra-state", "notes": "9% on services/most parts"},
        {"tax": "tax.gst.sgst", "when": "intra-state", "notes": ""},
        {"tax": "tax.gst.igst", "when": "inter-state (e.g., device couriered from another state; on-site in another state where supplier unregistered there — check)", "notes": ""},
        {"tax": "tax.gst.utgst", "when": "UTs without legislature", "notes": ""},
        {"tax": "tax.gst.tds_sec51", "when": "govt/PSU contract value > ₹2.5 L", "notes": "2% of taxable value"},
        {"tax": "tax.gst.tcs_sec52", "when": "platform collects from registered partners", "notes": "0.5%"},
        {"tax": "tax.it.tds", "when": "B2B clients: 194C (contract) or 194J (technical) → s.393 Income-tax Act 2025", "notes": "it_1961: 194C/194J; it_2025: 393(1) Table (verify sl. no.)"}
    ],
    "compliance": [
        {"id": "comp.repair_maintenance_amc.job_card_terms", "name": "Job card terms & unclaimed goods", "applies_when": "repair shops", "detail": "Customer signature on job card with estimate; disposal of unclaimed goods after notice; Consumer Protection Act 2019 deficiency-of-service claims.", "confidence": "common_practice"},
        {"id": "comp.repair_maintenance_amc.lift_act", "name": "State Lift Acts & rules", "applies_when": "lift/escalator maintenance", "detail": "Licence & periodic inspection of lifts under state laws (e.g., Maharashtra Lifts, Escalators and Moving Walks Act 2017, Karnataka Lifts Act 1974, Delhi/others) — maintenance by licensed agency; names/fees vary — verify.", "confidence": "verify"},
        {"id": "comp.repair_maintenance_amc.refrigerant_rules", "name": "Ozone Depleting Substances rules (R22 phase-out)", "applies_when": "AC/refrigeration gas filling", "detail": "HCFC (R22) phase-out under ODS (Regulation and Control) Rules — servicing allowed with declining supply; record keeping by dealers (verify).", "confidence": "verify"},
        {"id": "comp.repair_maintenance_amc.e_waste", "name": "E-Waste (Management) Rules 2022", "applies_when": "replaced electronic parts/batteries", "detail": "Return to authorised recyclers/producers' EPR channels; Battery Waste Management Rules 2022 for batteries.", "confidence": "statutory"},
        {"id": "comp.repair_maintenance_amc.electrical_licence", "name": "Electrical contractor licence", "applies_when": "electrical installation/repair work beyond appliances", "detail": "State electrical licensing board licence for contractors/wiremen (CEA regulations).", "confidence": "regional_practice"},
        {"id": "comp.repair_maintenance_amc.minimum_wages", "name": "Minimum wages & labour codes for AMC manpower", "applies_when": "AMC/FM contracts with deployed staff", "detail": "Pay at least state-notified minimum wage + VDA (revised Apr/Oct); PF/ESI; Code on Wages 2019 & other labour codes (verify commencement and state rules).", "confidence": "verify"},
        {"id": "comp.repair_maintenance_amc.warranty_circular", "name": "Warranty replacement GST treatment", "applies_when": "ASCs / OEM warranty", "detail": "No GST on parts/repair supplied free under warranty by OEM; ASC billing to OEM taxable; no ITC reversal (CBIC circular Jul 2023 — verify number).", "confidence": "verify"},
        {"id": "comp.repair_maintenance_amc.eco_9_5", "name": "Sec 9(5) housekeeping via ECO", "applies_when": "plumbing/carpentry etc. via platforms", "detail": "ECO liable to pay GST unless provider liable to register under sec 22(1).", "confidence": "verify"}
    ],
    "scale_variations": {
        "scale.nano": "Cobbler, footpath tailor, cycle-puncture shop, mobile kiosk, freelance plumber/electrician: cash/UPI, no bill or token slip, unregistered; prices by piece (sole ₹80, puncture ₹50, fall-pico ₹60, screen guard ₹100).",
        "scale.micro": "Single repair shop / local AC-RO technician: handwritten job card + estimate; registered only if > ₹20 L or B2B clients; often parts bought on customer's behalf at counter MRP.",
        "scale.small": "Multi-tech service firm, brand ASC: software job sheets (IMEI/serial), OEM claim portal, tax invoices with parts by HSN + labour, AMC register; TDS from corporate clients.",
        "scale.medium": "Regional AMC companies (HVAC, DG, IT): contracts billed quarterly in advance, visit reports, SLA penalties, GeM participation, GST TDS from govt clients.",
        "scale.large": "OEM service arms / national FM & AMC players: e-invoicing, multi-state GSTINs, resident engineers, CMC with spares logistics, e-waste EPR.",
        "scale.enterprise_listed": "Listed elevator/HVAC/home-services companies: revenue recognised over contract period (Ind AS 115), deferred AMC revenue, platform partner payouts with TCS.",
        "scale.government": "Govt departments buy AMC via GeM/tenders; deduct GST TDS 2% and 194C TDS; PWD electrical wings maintain lifts/DG themselves (CPWD schedules of rates)."
    },
    "role_variations": {
        "role.repairer": "Bills labour + parts; may be ASC with OEM claims.",
        "role.service_provider": "AMC/CMC billing in advance per period.",
        "role.contractor": "Govt/corporate AMC under work order; deductions for TDS, retention, SLA.",
        "role.sub_contractor": "Technicians engaged by AMC firm bill the firm (18% if registered; 194C TDS).",
        "role.retailer": "Electronics retailer sells EW plans and books installation through brand.",
        "role.ecommerce_seller": "Platform partner technician; payout net of commission and TCS.",
        "role.aggregator": "Home-service app: own platform fee invoice; 9(5) GST on housekeeping where applicable.",
        "role.govt_supplier": "AMC to govt via GeM; CRAC-based payments."
    },
    "state_variations": [
        {"state": "state.MH", "detail": "Maharashtra Lifts, Escalators and Moving Walks Act 2017 — licence/inspection by PWD electrical inspectorate (verify); minimum wages Zone I/II/III; professional tax on technicians.", "terms": ["majuri", "mistri"], "confidence": "verify"},
        {"state": "state.KA", "detail": "Karnataka Lifts Act (verify year) & rules; Bengaluru high AC/RO density; minimum wages for 'automobile/engineering' scheduled employment.", "terms": [], "confidence": "verify"},
        {"state": "state.DL", "detail": "Delhi: lift licensing under Delhi Lift Rules (verify); highest minimum wages in north (revised every 6 months); plumbers/electricians often via apps.", "terms": ["mistri", "bijli wala"], "confidence": "verify"},
        {"state": "state.TN", "detail": "Tamil Nadu Lift Rules (verify); 'kooli' for labour; Chennai high AC servicing pre-summer AMC demand.", "terms": ["kooli"], "confidence": "verify"},
        {"state": "state.GJ", "detail": "Gujarat Lifts and Escalators Act (verify); DG AMC demand in industrial GIDCs.", "terms": ["majuri"], "confidence": "verify"},
        {"state": "state.WB", "detail": "West Bengal Lift Act (verify); Kolkata 'mistri' culture; cycle repair shops nano.", "terms": ["mistri"], "confidence": "verify"},
        {"state": "state.KL", "detail": "Kerala Lifts and Escalators Act (verify); high Gulf-remittance appliance ownership → appliance repair density.", "terms": [], "confidence": "verify"},
        {"state": "state.UP", "detail": "UP Lift and Escalator Act 2024 (verify); minimum wages notified per skill category.", "terms": ["mistri", "mazdoori"], "confidence": "verify"},
        {"state": "state.HR", "detail": "Haryana Lifts and Escalators Act 2008 (verify); Gurugram high-rise lift AMCs.", "terms": [], "confidence": "verify"},
        {"state": "state.TS", "detail": "Telangana: Hyderabad high-rise; lift registration under state rules (verify).", "terms": [], "confidence": "verify"},
        {"state": "state.PB", "detail": "Punjab: bicycle-parts hub Ludhiana — parts 5% under GST 2.0.", "terms": [], "confidence": "regional_practice"}
    ],
    "regional_terms": [
        {"term": "mistri", "lang": "hi_latn", "means": "f:technician"},
        {"term": "mazdoori / majduri", "lang": "hi_latn", "means": "c:labour_charge"},
        {"term": "kooli", "lang": "ta_latn", "means": "c:labour_charge"},
        {"term": "majuri", "lang": "mr_latn", "means": "c:labour_charge"},
        {"term": "checking charge", "lang": "en", "means": "c:inspection_diagnosis_charge"},
        {"term": "gas bharai", "lang": "hi_latn", "means": "c:gas_charging"},
        {"term": "panchar / puncture", "lang": "hi_latn", "means": "c:bicycle_repair"},
        {"term": "mochi", "lang": "hi_latn", "means": "c:cobbler_repair"},
        {"term": "chambhar", "lang": "mr_latn", "means": "c:cobbler_repair"},
        {"term": "silai / fall pico", "lang": "hi_latn", "means": "c:tailoring_alteration"},
        {"term": "folder / combo", "lang": "en", "means": "c:screen_replacement"},
        {"term": "cell dalna", "lang": "hi_latn", "means": "c:watch_repair"},
        {"term": "candle (RO)", "lang": "hi_latn", "means": "c:ro_filter_kit"}
    ],
    "detection_signals": {
        "strong": ["job card", "IMEI", "visit charge", "inspection charge", "labour + spare", "AMC", "CMC", "gas filling", "warranty claim", "SAC 9987", "lift maintenance", "PM visit"],
        "medium": ["technician", "complaint no", "fault", "estimate", "filter change", "running hours", "kVA"],
        "weak": ["service", "repair", "parts"],
        "hsn_prefixes": ["9987", "99871", "99872", "99873", "995461", "8517", "8415", "8421", "8714"],
        "units": ["unit.piece", "unit.hour", "unit.trip", "unit.kilogram", "unit.year", "unit.kva"],
        "negative": ["car service at dealership (see automobile vertical)", "new product sale only", "hair", "per room night", "freight"]
    },
    "validation_rules": [
        {"id": "rule.repair_maintenance_amc.labour_rate_18", "check": "repair/maintenance labour lines (9987) at 18%", "severity": "error"},
        {"id": "rule.repair_maintenance_amc.parts_rate_by_hsn", "check": "parts rate matches HSN (18% default; 8714 bicycle parts 5%)", "severity": "warn"},
        {"id": "rule.repair_maintenance_amc.warranty_nil", "check": "warranty_status = in_warranty ⇒ customer amount 0 (except non-covered items listed separately)", "severity": "warn"},
        {"id": "rule.repair_maintenance_amc.inspection_adjust", "check": "if estimate approved and inspection policy adjustable, net inspection = 0", "severity": "info"},
        {"id": "rule.repair_maintenance_amc.amc_period", "check": "AMC invoice period within contract_period; sum(period invoices) = annual fee (±₹1)", "severity": "error"},
        {"id": "rule.repair_maintenance_amc.gas_qty", "check": "refrigerant_kg <= rated full charge * 1.2 for the capacity", "severity": "warn"},
        {"id": "rule.repair_maintenance_amc.imei_luhn", "check": "IMEI 15 digits passes Luhn", "severity": "warn"},
        {"id": "rule.repair_maintenance_amc.gst_tds", "check": "govt contract > ₹2.5 L ⇒ GST TDS = 2% of taxable (±₹1); not on GST amount", "severity": "error"},
        {"id": "rule.repair_maintenance_amc.it_tds_base", "check": "194C/393 TDS computed on value excluding GST", "severity": "warn"},
        {"id": "rule.repair_maintenance_amc.arith", "check": "sum(lines) - discounts + GST ± round_off = total (±₹1)", "severity": "error"}
    ],
    "edge_cases": [
        "Inspection charge collected and repair declined: retain charge, issue invoice for inspection only (18%).",
        "Device sent by ASC to OEM's central repair hub in another state: movement under delivery challan, not supply.",
        "Customer brings own spare part: labour-only bill; warranty on labour only.",
        "CMC breakdown requiring excluded part: separate invoice for part; CMC fee unchanged.",
        "AMC billed annually in advance and cancelled after 4 months: credit note for unexpired period, within sec 34 time limit.",
        "Platform plumber unregistered → ECO pays GST under 9(5) and customer's invoice is issued by ECO; registered plumber → plumber invoices.",
        "Diesel at actuals for DG O&M: non-GST goods; whether pure agent depends on contract — flag for review.",
        "Exchange of old battery: new battery taxed on full price; old battery credit is consideration in kind.",
        "Repair in SEZ unit: zero-rated supply (LUT) — no GST if conditions met.",
        "Free service within warranty but customer pays for 'service kit/consumables': consumables taxable 18%.",
        "Tailor alterations billed with readymade garment sale: separate supplies (garment at its rate; alteration 5% verify).",
        "Unregistered nano repairer gets a government work order: govt deducts 194C TDS only if above threshold; no GST TDS as supplier unregistered."
    ],
    "related_verticals": ["vert.consumer_electronics_mobile", "vert.automobile_dealership_service", "vert.manpower_security_facility", "vert.government_supply_b2g", "vert.industrial_machinery_spares", "vert.equipment_rental_hire", "vert.textiles_apparel", "vert.footwear_leather"],
    "sources_to_verify": ["SAC scheme of classification — heading 9987 6-digit codes", "GST 2.0 rate notifications (parts: 8415, 8421, 8507, 8714)", "Notification for tailoring services rate", "CBIC circular on warranty replacement (Jul 2023)", "CBIC Circular 178/10/2022-GST (liquidated damages/penalties)", "Sec 9(5) notification — housekeeping services via ECO", "State Lift/Escalator Acts", "State minimum wage notifications (Apr/Oct revisions)", "Income-tax Act 2025 s.393 table entries for contract/technical services"]
}

ex = []
# 1 nano cobbler
lines = [("Chappal sole stitching", 1, 60), ("Shoe polish", 2, 30), ("Bag zip change", 1, 120)]
tot = sum(q * r for _, q, r in lines)
ex.append({"title": "Footpath cobbler, Dadar Mumbai — cash, no bill", "scale": "scale.nano", "state": "state.MH",
           "header": {"document": "none", "registered": False, "payment": "cash"},
           "lines": [{"job": s, "qty": q, "rate": r, "amount": q * r} for s, q, r in lines],
           "totals": {"total": tot, "gst": 0, "paid_cash": tot}, "notes": "Unregistered; prices per piece; no GST."})
# 2 AC repair Chennai
visit = 299; insp_adj = -299; leak = 800; gas_kg = 1.1; gas_rate = 2200; gas = r2(gas_kg * gas_rate); pcb = 2500; cap_part = 450
svc_tax = visit + insp_adj + leak + gas + pcb
parts_tax = cap_part
taxable = r2(svc_tax + parts_tax)
g = gst_split(taxable, 18)
gt = r2(taxable + g["cgst"] + g["sgst"])
ex.append({"title": "Split AC repair at home, Velachery Chennai — visit adjusted, leak brazing, R32 gas per kg, PCB repair, capacitor", "scale": "scale.micro", "state": "state.TN",
           "header": {"document": "doc.tax_invoice", "invoice_no": "CS/26-27/1188", "date": "2026-05-09", "job_card_no": "JC-0509-07", "warranty_status": "out_of_warranty", "item": "Split AC 1.5T, R32"},
           "lines": [{"desc": "Visit charge", "sac": "998715", "amount": visit}, {"desc": "Visit charge adjusted (repair approved)", "amount": insp_adj},
                     {"desc": "Leak test & brazing", "sac": "998715", "amount": leak},
                     {"desc": "R32 gas charging", "sac": "998715", "qty_kg": gas_kg, "rate": gas_rate, "amount": gas},
                     {"desc": "Outdoor PCB repair", "sac": "998715", "amount": pcb},
                     {"desc": "Fan capacitor 2.5 mfd", "hsn": "8532", "qty": 1, "rate": cap_part, "amount": cap_part}],
           "totals": {"taxable_18": taxable, "cgst_9": g["cgst"], "sgst_9": g["sgst"], "total": gt, "round_off": r2(r0(gt) - gt), "grand_total": r0(gt)},
           "notes": "All lines 18%. Repair warranty 90 days on PCB."})
# 3 Lift CMC quarterly to housing society Gurugram + GST TDS not applicable; plus corporate TDS example
lifts = 4; annual_per_lift = 72000
q_fee = r2(lifts * annual_per_lift / 4)
g = gst_split(q_fee, 18)
inv_total = r2(q_fee + g["cgst"] + g["sgst"])
tds = r2(q_fee * 0.02)
ex.append({"title": "Lift CMC quarterly invoice, 4 lifts, housing society Gurugram (TDS 194C by society)", "scale": "scale.large", "state": "state.HR",
           "header": {"document": "doc.tax_invoice", "invoice_no": "HR01/LC/2627/0931", "date": "2026-10-01", "contract_no": "CMC/GGN/2024/117", "contract_type": "comprehensive_cmc", "period": "2026-10-01 to 2026-12-31", "customer": "XYZ Apartment Owners Association (registered, GSTIN)", "e_invoice_irn": "present (AATO > ₹5 cr)"},
           "lines": [{"desc": "Comprehensive maintenance of passenger lifts (13 stops, 8 pax) — Q3", "sac": "998718", "qty": lifts, "rate_per_lift_quarter": annual_per_lift / 4, "amount": q_fee, "gst_rate": 18}],
           "totals": {"taxable": q_fee, "cgst_9": g["cgst"], "sgst_9": g["sgst"], "invoice_total": inv_total, "tds_194c_2pct_on_taxable": tds, "net_payable_by_society": r2(inv_total - tds)},
           "notes": "TDS 194C (→ s.393, verify) applies only if the society is required to deduct (e.g., audit/tax-deductor status). CMC excludes ropes & sheaves; any excluded part billed separately."})
# 4 Govt IT AMC Lucknow with GST TDS
devices = 220; rate = 1650
taxable = devices * rate
g = gst_split(taxable, 18)
inv_total = r2(taxable + g["cgst"] + g["sgst"])
gst_tds = r2(taxable * 0.02)
it_tds = r2(taxable * 0.02)
sla = 3500
net = r2(inv_total - gst_tds - it_tds - sla)
ex.append({"title": "IT AMC annual invoice to UP state department (GeM), Lucknow — GST TDS + IT TDS + SLA penalty", "scale": "scale.medium", "state": "state.UP",
           "header": {"document": "doc.tax_invoice", "invoice_no": "LKO/AMC/26-27/014", "date": "2026-07-10", "gem_contract": "GEMC-5116877xxxxxxx", "buyer_gstin": "09xxxxxxxxxxD (TDS registration)", "contract_value_excl_gst": taxable},
           "lines": [{"desc": "Non-comprehensive AMC desktops/printers (1 yr)", "sac": "998713", "qty": devices, "rate": rate, "amount": taxable, "gst_rate": 18}],
           "totals": {"taxable": taxable, "cgst_9": g["cgst"], "sgst_9": g["sgst"], "invoice_total": inv_total,
                      "less_gst_tds_1_cgst_1_sgst": gst_tds, "less_it_tds_194c_2pct": it_tds, "less_sla_penalty": sla, "net_paid_via_treasury_PFMS": net},
           "notes": "GST TDS 2% on taxable value (contract > ₹2.5 L, intra-state). SLA penalty deducted — not reducing GST liability unless a credit note is issued (verify per Circular 178)."})
# 5 Urban company plumber
svc = 249 + 349; visit = 0; platform_fee = 49
taxable = svc
g = gst_split(taxable, 18)
pg = gst_split(platform_fee, 18)
ex.append({"title": "Home-services app plumber booking, Hyderabad — service invoice + platform fee invoice", "scale": "scale.enterprise_listed", "state": "state.TS",
           "header": {"document": "doc.tax_invoice", "booking_id": "UCxxxxxx", "provider": "registered plumber partner (if unregistered, ECO pays GST under 9(5))"},
           "lines": [{"desc": "Tap repair", "sac": "995465", "amount": 249}, {"desc": "Wash basin drain unblock", "sac": "995465", "amount": 349},
                     {"desc": "Platform / visitation fee (platform's own invoice)", "sac": "998599", "amount": platform_fee}],
           "totals": {"service_taxable": taxable, "service_cgst": g["cgst"], "service_sgst": g["sgst"], "service_total": r2(taxable + g["cgst"] + g["sgst"]),
                      "platform_fee": platform_fee, "platform_cgst": pg["cgst"], "platform_sgst": pg["sgst"], "platform_total": r2(platform_fee + pg["cgst"] + pg["sgst"]),
                      "customer_pays": r2(taxable + g["cgst"] + g["sgst"] + platform_fee + pg["cgst"] + pg["sgst"])},
           "notes": "Two invoices in one app receipt. Partner payout = service value less commission (18%) less TCS 0.5% (sec 52)."})
data["example_invoices"] = ex
v.write(data)
