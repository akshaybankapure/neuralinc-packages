import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/generators/bed"))
from lib import *

v = V("rail_freight_multimodal")
c, f = v.c, v.f
IR = ["role.service_provider", "role.transporter"]
CTO = ["role.transporter", "role.freight_forwarder", "role.service_provider"]
IR_TT = "Transport of goods by rail (Indian Railways): 5% (ITC position for IR – verify). Goods exempt when moved by rail (relief material, defence equipment, newspapers/magazines, railway equipment, agricultural produce, milk, salt, food grain incl. flour/pulses/rice, organic manure – verify current list). Payments to IR: no income-tax TDS (Govt)."
CONT_TT = "Transport of goods in containers by rail by a person other than Indian Railways: was 12% with ITC; revised by GST 2.0 (Sep 2025) – likely 5% (verify ITC condition / any 18% option)."
MTO_TT = "Multimodal transport of goods within India by an MTO: was 12%; GST 2.0 revised rate (5% without ITC or 18% with ITC – verify). International multimodal (India→abroad): POS/destination rules (verify)."
ANC_TT = "Ancillary charges (demurrage, wharfage, siding, shunting, stabling) billed separately: generally 18% (verify whether IR treats some as part of 5% freight)."

# ---------------- header fields
v.hf("rr_no", "Railway receipt (RR / e-RR) number", "code", req=True, en=["RR No", "R/R No", "railway receipt", "e-RR", "eRR No", "invoice no (railway)"], al={"hi": ["रेलवे रसीद"], "hi_latn": ["RR", "rail bilty", "railway rasid"]},
     val="System-generated via FOIS; numeric (typically 9–10 digits – verify format); e-RR transmitted electronically to consignee.", ex=["241234567"])
v.hf("rr_date", "RR / loading date", "date", req=True, en=["RR date", "date of loading", "booking date"])
v.hf("fois_indent", "FOIS indent / demand registration number", "code", en=["indent no", "demand no", "e-demand", "FOIS indent", "wagon demand"], val="Wagon/rake demand registered in FOIS with registration fee (verify).")
v.hf("from_station", "Forwarding station (code)", "code", req=True, en=["from station", "forwarding station", "loading point", "siding"], val="IR station codes 2–5 letters (e.g. TLHR, NDLS…); private siding / PFT / goods shed name", ex=["TLHR", "Ludhiana (LDH)"])
v.hf("to_station", "Destination station (code)", "code", req=True, en=["to station", "destination", "unloading point"])
v.hf("siding_terminal", "Siding / goods shed / PFT / terminal", "string", en=["siding", "goods shed", "PFT", "private freight terminal", "CRT", "ICD"], ex=["NTPC Rajpura siding", "Patna goods shed", "ICD TKD"])
v.hf("rake_type", "Rake / wagon type", "enum", enum=["BOXN", "BOXNHL", "BCN", "BCNA", "BCNHL", "BOBRN", "BOST", "BTPN", "BLC", "BLL", "BCACBM", "BRN", "BTAP", "NMG", "VPU", "SLR", "BOY", "BCFC"], en=["rake type", "wagon type", "stock"], val="BOXN coal/ore open; BCN covered (cement, food grain, fertiliser); BTPN tank; BLC container flats; BCACBM autos; VPU/SLR parcel")
v.hf("no_of_wagons", "Number of wagons", "quantity", en=["no of wagons", "wagons", "units", "rake size"], val="Full rake ~ 42–58 wagons depending on type; mini/two-point rakes for smaller lots")
v.hf("load_type", "Load type", "enum", enum=["trainload", "wagonload", "mini_rake", "two_point_rake", "container", "parcel", "multimodal_door_door"], en=["train load", "wagon load", "mini rake", "two point", "parcel"])
v.hf("commodity", "Commodity & tariff class", "string", req=True, en=["commodity", "description", "class", "goods tariff class"], ex=["Coal – class 145 (illustrative)", "Cement – class 150 (illustrative)"])
v.hf("chargeable_distance", "Chargeable distance (km)", "quantity", unit="unit.kilometre", req=True, en=["distance", "chargeable distance", "km"], val="Via shortest/notified route; minimum distance for charge (verify, e.g. 125 km)")
v.hf("consignor", "Consignor", "string", req=True, en=["consignor", "sender"])
v.hf("consignee", "Consignee", "string", req=True, en=["consignee", "receiver"])
v.hf("payment_mode", "Freight payment", "enum", enum=["paid_fois_epayment", "to_pay", "freight_account_credit", "cash"], en=["paid", "to pay", "e-payment", "credit note", "freight account"])
v.hf("risk_rate", "Risk rate", "enum", enum=["railway_risk", "owners_risk"], en=["RR (railway risk)", "OR (owner's risk)", "risk rate"], val="Railways Act 1989 liability; percentage charge for value declared (verify)")
v.hf("cto_operator", "Container train operator / MTO", "string", en=["CTO", "container operator", "CONCOR", "MTO", "operator"], ex=["CONCOR", "Adani Logistics", "Gateway Rail Freight", "Hind Terminals"])
v.hf("mto_document_no", "Multimodal transport document number", "code", en=["MTD no", "multimodal transport document", "through BL", "FBL"])
v.hf("train_no", "Train / rake ID", "code", en=["train no", "rake id", "train id"])
v.hf("ewaybill_no", "E-way bill (RR no. in Part B)", "code", en=["EWB", "e-way bill"], val="For rail, Part B carries RR number; EWB must be produced before delivery (verify)")
v.hf("supplier_gstin", "Railway zone / operator GSTIN", "code", en=["GSTIN", "zone GSTIN"], val="IR has state-wise GSTINs per zone")
v.hf("free_time_hours", "Free time for loading/unloading (hours)", "number", unit="unit.hour", en=["free time", "permissible time"], val="Per rake/wagon type and mechanised/manual siding (verify)")
v.hf("parcel_way_bill", "Parcel way bill (PWB) number", "code", en=["PWB", "parcel way bill", "luggage ticket"], val="Parcel bookings")

# ---------------- line item fields
v.lf("wagon_no", "Wagon number", "code", en=["wagon no", "wagon number", "veh no"], val="11-digit IR wagon number: type(2) + owning rly(2) + year(2) + serial(4) + check(1) – verify scheme", ex=["31041512345"])
v.lf("wagon_type", "Wagon type", "string", en=["type", "stock"], ex=["BOXNHL", "BCNA"])
v.lf("pcc", "Permissible carrying capacity (t)", "quantity", unit="unit.metric_ton", req=True, en=["PCC", "carrying capacity", "CC"], val="Freight normally charged on PCC (+ any notified tolerance) – verify")
v.lf("actual_weight_t", "Actual weight (t)", "quantity", unit="unit.metric_ton", req=True, en=["actual weight", "loaded weight", "weighment"], al={"hi_latn": ["wajan"]})
v.lf("chargeable_weight_t", "Chargeable weight (t)", "quantity", unit="unit.metric_ton", req=True, en=["chargeable weight", "charged weight"], val="max(actual, PCC) for wagonload/trainload (verify rule per commodity)")
v.lf("overload_t", "Overload beyond permissible (t)", "quantity", unit="unit.metric_ton", en=["overload", "excess weight", "punitive weight"])
v.lf("tariff_class", "Tariff class", "string", en=["class", "LR1", "class 100"], val="Train-load classes (LR series) and class 100–200 (verify)")
v.lf("rate_per_tonne", "Rate per tonne for distance slab", "money", req=True, en=["rate per tonne", "rate/MT", "per tonne"])
v.lf("freight", "Freight", "money", req=True, en=["freight", "basic freight", "haulage"], al={"hi_latn": ["bhada", "rail bhada"]})
v.lf("container_no", "Container number (ISO 6346)", "code", en=["container no", "cntr"], val="ISO 6346 with check digit")
v.lf("container_size", "Container size", "enum", enum=["20", "40", "45", "domestic_20", "domestic_40"], en=["20'", "40'", "TEU", "FEU"])
v.lf("teu", "TEU", "quantity", unit="unit.teu", en=["TEU"])
v.lf("weight_slab", "Weight slab (container)", "enum", enum=["empty", "upto_10t", "10_20t", "20_26t", "above_26t"], en=["weight slab", "<10T", "10-20T", "20-26T"], val="CTO haulage tariffs by gross weight slab (verify slab cut-offs per operator)")
v.lf("distance_slab", "Distance slab", "string", en=["distance slab", "km slab"], ex=["1301–1400 km"])
v.lf("hours_detained", "Hours detained beyond free time", "quantity", unit="unit.hour", en=["hours", "detention hours", "demurrage hours"])
v.lf("days_storage", "Days of storage / ground rent", "quantity", unit="unit.day", en=["days", "ground rent days"])
v.lf("parcel_weight_kg", "Parcel weight (kg, rounded)", "quantity", unit="unit.kilogram", en=["parcel weight", "chargeable weight"], val="Rounded up to next 10 kg slab (verify)")
v.lf("packages", "Packages", "quantity", en=["packages", "pkgs", "nag"], al={"hi_latn": ["nag", "bundle"]})
v.lf("rate", "Rate", "money", en=["rate"])
v.lf("amount", "Amount", "money", req=True, en=["amount", "total"])
v.lf("sac", "SAC", "code", en=["SAC"], ex=["996512", "996711", "996739"])
v.lf("gst_rate", "GST rate", "percent", en=["GST %"])
v.lf("charge_code", "Charge code / head", "code", en=["charge head", "code"], ex=["FRT", "DEV", "BSS", "DEM", "WHF"])

# ---------------- charges
v.ch("rr_freight", "Rail freight (RR) – tonnes × class rate for distance", "base_value", "IR freight = chargeable weight × rate per tonne from the class-rate table for chargeable distance; trainload vs wagonload classes differ.",
     ["freight", "rail freight", "RR freight", "haulage", "basic freight", "goods freight"], ["RR", "rail freight", "per tonne", "class", "FOIS"], ["calc.per_weight", "calc.slab", "calc.formula"],
     "Σ wagons max(actual_t, PCC) × rate(class, distance_slab)", al={"hi": ["रेल भाड़ा", "माल भाड़ा"], "hi_latn": ["rail bhada", "maal bhada", "railway bhada", "malgadi bhada"], "bn_latn": ["rail bhara"], "ta_latn": ["rayil kattanam"]},
     rx=["(?i)\\b(e-?)?r\\.?r\\.?\\s*(no|freight)", "(?i)rail(way)?\\s*freight"], co=[f("pcc"), f("rate_per_tonne")], neg=["air freight", "ocean freight", "passenger"], basis=f("chargeable_weight_t"),
     rng={"INR_per_t_coal_1000km_illustrative": [1000, 1800]}, gst="own_rate", rate=5, sac="996512", tnotes=IR_TT, conf="verify", roles=IR, ledger="Freight Inward (buyer)", side="dr",
     edges=["Wagonload traffic charged at higher class than trainload (verify uplift).", "Minimum chargeable distance applies to short leads (verify)."])
v.ch("wagonload_minirake_surcharge", "Wagonload / mini-rake / two-point rake surcharge", "charge", "Extra over trainload for smaller lots, mini-rakes, two-point or multi-point rakes (verify current rules).",
     ["wagon load class", "mini rake charge", "two point rake", "multi point rake", "WL surcharge"], ["mini rake", "two point", "wagon load"], ["calc.percent_of_freight", "calc.flat"], "freight × pct/100 or class uplift",
     gst="own_rate", rate=5, sac="996512", tnotes=IR_TT, conf="verify", roles=IR)
v.ch("busy_season_surcharge", "Busy season surcharge (BSS)", "charge", "% on base freight during notified busy season for notified commodities (historically ~15%, Oct–Jun; many commodities exempt – verify).",
     ["busy season surcharge", "BSS", "busy season charge"], ["busy season", "BSS"], ["calc.percent_of_freight"], "freight × bss_pct/100", rx=["(?i)busy\\s*season", "(?i)\\bb\\.?s\\.?s\\b"],
     rng={"pct": [0, 15]}, gst="own_rate", rate=5, sac="996512", tnotes=IR_TT, conf="verify", roles=IR)
v.ch("development_surcharge", "Development surcharge", "charge", "% surcharge on freight levied by IR (historically 2% – verify).", ["development surcharge", "DS", "dev surcharge"], ["development surcharge", "dev chg"], ["calc.percent_of_freight"],
     "freight × ds_pct/100", rx=["(?i)development\\s*surcharge"], rng={"pct": [2, 2]}, gst="own_rate", rate=5, sac="996512", tnotes=IR_TT, conf="verify", roles=IR)
v.ch("port_congestion_surcharge", "Port congestion / short-lead surcharge", "charge", "Surcharge on rail traffic to/from certain ports or short-lead traffic (verify current applicability).", ["port congestion surcharge", "PCS", "short lead surcharge"],
     ["port congestion", "short lead"], ["calc.percent_of_freight"], "freight × pct/100", gst="own_rate", rate=5, sac="996512", tnotes=IR_TT, conf="verify", roles=IR)
v.ch("terminal_charge", "Terminal charge / terminal surcharge", "charge", "Per-tonne charge at originating/terminating terminals (and coal terminal surcharge where notified) – verify rates.",
     ["terminal charge", "TC", "terminal surcharge", "TSC", "coal terminal surcharge"], ["terminal charge", "terminal surcharge"], ["calc.per_weight"], "tonnes × rate_per_t (each end)", rx=["(?i)terminal\\s*(charge|surcharge)"],
     rng={"INR_per_t": [10, 60]}, gst="own_rate", rate=5, sac="996512", tnotes=IR_TT, conf="verify", roles=IR)
v.ch("punitive_overloading", "Punitive charge for overloading", "charge", "Penal freight on weight beyond PCC + permissible tolerance, multiple of normal rate by slab (verify slabs/multiples).",
     ["punitive charges", "overloading charges", "POL", "penal freight", "excess loading charge"], ["punitive", "overloading", "penal freight"], ["calc.per_weight", "calc.tiered"], "overload_t × rate × punitive_multiple(slab)",
     al={"hi_latn": ["overloading jurmana", "dand bhada"]}, rx=["(?i)punitive", "(?i)over\\s*load(ing)?\\s*(chg|charges?)"], co=[f("overload_t")], gst="own_rate", rate=5, sac="996512",
     tnotes="Collected as part of freight under Railways Act – GST treatment as freight (verify; some argue penalty).", conf="verify", roles=IR)
v.ch("misdeclaration_penalty", "Misdeclaration punitive charge", "charge", "Penal freight when commodity/weight is misdeclared (higher class goods declared as lower).", ["misdeclaration", "punitive misdeclaration", "wrong declaration"],
     ["misdeclaration", "misdeclared"], ["calc.formula"], "multiple × (correct_class_freight)", gst="own_rate", rate=5, sac="996512", tnotes="verify", conf="verify", roles=IR)
v.ch("siding_charge", "Siding charge", "charge", "For serving private/assisted sidings – based on round-trip engine time/distance to siding, per wagon (verify basis).", ["siding charges", "siding charge", "SC"],
     ["siding charge", "siding"], ["calc.per_unit", "calc.per_time"], "wagons × siding_rate (per notified trip time)", rx=["(?i)siding\\s*(charge|chg)"], gst="own_rate", rate=18, sac="996739", tnotes=ANC_TT, conf="verify", roles=IR)
v.ch("shunting_charge", "Shunting charge (engine hours)", "charge", "Engine shunting time at siding beyond what is covered in siding charges.", ["shunting charges", "engine shunting", "shunting"], ["shunting"], ["calc.per_time"],
     "engine_half_hours × rate", rx=["(?i)shunting"], gst="own_rate", rate=18, sac="996731", tnotes=ANC_TT, conf="verify", roles=IR)
v.ch("demurrage_wagon", "Demurrage (wagon detention)", "charge", "Per wagon per hour beyond free time for loading/unloading at siding/goods shed (verify rate, historically ~₹150/wagon/hour with step-ups).",
     ["demurrage", "wagon demurrage", "demurrage charges", "DEM"], ["demurrage", "per wagon per hour"], ["calc.per_time", "calc.tiered"], "wagons × max(0, hours_used − free_hours) × rate_per_wagon_hour (escalating slabs)",
     al={"hi_latn": ["demurrage", "damrej", "damraj", "wagon rukai"]}, rx=["(?i)demurr?age"], co=[f("hours_detained"), f("free_time_hours")], basis=f("hours_detained"),
     rng={"INR_per_wagon_hour": [100, 300]}, gst="own_rate", rate=18, sac="996739", tnotes=ANC_TT, conf="verify", roles=IR,
     edges=["Waiver applications (force majeure, rake bunching) reduce demurrage after billing → refund.", "Rake bunching by railways is a common ground for waiver."])
v.ch("wharfage_goods_shed", "Wharfage at goods shed", "charge", "Charge for goods left on railway premises beyond free time after unloading (per tonne/wagon per period – verify).", ["wharfage", "wharfage charges", "WHF"],
     ["wharfage"], ["calc.per_time", "calc.per_weight"], "tonnes_or_wagons × max(0, hours − free_hours) × rate", al={"hi_latn": ["wharfage", "warfej"]}, rx=["(?i)wharfage"], gst="own_rate", rate=18, sac="996739", tnotes=ANC_TT, conf="verify", roles=IR)
v.ch("stacking_charge", "Stacking / ground usage charge at goods shed", "charge", "Charge for stacking goods at goods-shed platforms before loading (verify).", ["stacking charges", "ground usage"], ["stacking"], ["calc.per_time"], "area_or_t × days × rate",
     gst="own_rate", rate=18, sac="996739", tnotes=ANC_TT, conf="verify", roles=IR)
v.ch("stabling_charge", "Stabling / rake detention charge", "charge", "Charge when loaded/empty rakes are stabled at customer's request or due to consignee's inability (verify).", ["stabling charges", "stabling", "rake detention"], ["stabling"],
     ["calc.per_time"], "rake_hours × rate", gst="own_rate", rate=18, sac="996739", tnotes=ANC_TT, conf="verify", roles=IR)
v.ch("indent_registration_fee", "Wagon/rake demand registration fee", "deposit", "Fee/deposit per wagon on registering demand in FOIS, adjusted against freight or forfeited on cancellation (verify).",
     ["registration fee", "WRF", "wagon registration fee", "indent fee"], ["registration fee", "WRF"], ["calc.per_unit"], "wagons × fee", gst="not_applicable", inval=False,
     tnotes="Adjusted against freight; forfeiture becomes consideration – verify.", conf="verify", roles=IR)
v.ch("diversion_charge", "Diversion / change of destination charge", "charge", "Charge for diverting a loaded rake/wagons en route or rebooking.", ["diversion charge", "change of destination", "re-booking"], ["diversion"], ["calc.flat", "calc.formula"],
     "flat per wagon + freight difference", gst="own_rate", rate=5, sac="996512", tnotes=IR_TT, conf="verify", roles=IR)
v.ch("risk_rate_charge", "Railway risk / percentage charge on declared value", "charge", "Additional charge when value is declared for railway risk (Railways Act liability).", ["percentage charge", "risk rate", "value declaration charge"],
     ["percentage charge", "risk"], ["calc.percent_of_base"], "declared_value × pct/100", gst="own_rate", rate=5, sac="996512", tnotes=IR_TT, conf="verify", roles=IR)
v.ch("concession_rebate", "Freight concession / rebate (TEFD, long lead, loyalty, incremental)", "discount", "Discount schemes on freight: traditional empty flow direction, long-lead, incremental loading, station-to-station rates (verify current schemes).",
     ["concession", "rebate", "TEFD", "freight rebate", "discount", "STS rate"], ["concession", "rebate", "TEFD"], ["calc.percent_of_freight"], "freight × concession_pct/100", rx=["(?i)\\btefd\\b", "(?i)freight\\s*rebate"],
     gst="follows_principal", rate=5, tnotes="Reduces taxable freight when given on RR.", conf="verify", roles=IR)
v.ch("own_wagon_rebate", "Own-wagon / wagon investment scheme freight rebate", "discount", "Freight rebate/haulage for customer- or lessor-owned rakes (GPWIS, LWIS, AFTO, SFTO-type schemes) – verify current rates.",
     ["GPWIS rebate", "own wagon rebate", "AFTO", "SFTO", "LWIS", "wagon leasing rebate"], ["GPWIS", "AFTO", "SFTO", "LWIS"], ["calc.percent_of_freight"], "freight × rebate_pct/100",
     gst="follows_principal", rate=5, tnotes="verify", conf="verify", roles=IR)
v.ch("parcel_freight", "Parcel freight (SLR / parcel van / luggage)", "base_value", "Parcel rates per weight slab by distance and scale (standard/premium/Rajdhani etc. – verify), booked via PWB at parcel office.",
     ["parcel freight", "parcel charges", "luggage charges", "SLR charges", "PWB freight"], ["parcel", "PWB", "SLR", "luggage"], ["calc.slab", "calc.per_weight", "calc.minimum_charge"],
     "ceil(kg/10) × rate_per_10kg(scale, distance) ≥ minimum", al={"hi_latn": ["parcel bhada", "rail parcel", "luggage"]}, rx=["(?i)\\bp\\.?w\\.?b\\b", "(?i)parcel\\s*(way\\s*bill|freight|charges?)"],
     gst="own_rate", rate=5, sac="996512", tnotes=IR_TT, conf="verify", roles=IR)
v.ch("parcel_van_lease", "Leased parcel van / SLR lease charge", "base_value", "Per trip lease of SLR/VPU compartments by tender to parcel leaseholders (who then charge traders).", ["parcel van lease", "SLR lease", "VP lease", "leased parcel"], ["lease", "VPU", "SLR"],
     ["calc.per_trip"], "trips × tendered_rate", gst="own_rate", rate=5, sac="996512", tnotes=IR_TT + " Leaseholder reselling space to traders = transport of goods by rail/GTA-like? – verify classification.", conf="verify", roles=["role.transporter", "role.broker"])
v.ch("parcel_porterage", "Parcel porterage / loading by licensed porters", "charge", "Loading/unloading of parcels; licensed porters charge per package (cash, often informal). Only official parcel handling charges go on PWB.",
     ["porterage", "coolie", "parcel handling", "loading charges"], ["porter", "coolie", "handling"], ["calc.per_piece"], "packages × rate", al={"hi_latn": ["coolie", "kuli", "palledari", "hamali"]},
     gst="own_rate", rate=18, tnotes="Official handling by contractor 18% (verify); cash to porters is not on RR/PWB.", conf="verify", roles=IR)
v.ch("cto_haulage", "Container rail haulage (per TEU/FEU by distance & weight slab)", "base_value", "CONCOR/private CTO haulage between ICD/CRT and port or between domestic terminals.",
     ["haulage", "rail haulage", "container haulage", "rail freight 20'", "TEU haulage"], ["haulage", "TEU", "20'", "40'", "CONCOR"], ["calc.per_container", "calc.slab"], "containers × rate(size, weight_slab, distance_slab)",
     al={"hi_latn": ["container bhada", "rail haulage"]}, rx=["(?i)rail\\s*haulage", "(?i)\\b(20|40)\\s*('|ft)"], co=[f("weight_slab"), f("distance_slab")], basis=f("container_size"),
     rng={"INR_per_20_loaded_1300_1400km_illustrative": [25000, 40000]}, gst="own_rate", rate=5, sac="996512", tnotes=CONT_TT, conf="verify", roles=CTO)
v.ch("empty_container_haulage", "Empty container haulage / repositioning", "charge", "Rail movement of empty containers (lines, leasing cos.).", ["empty haulage", "empty repositioning", "empty TEU"], ["empty"], ["calc.per_container"], "containers × empty_rate",
     gst="own_rate", rate=5, sac="996512", tnotes=CONT_TT, conf="verify", roles=CTO)
v.ch("terminal_handling_icd", "Terminal handling at ICD/CFS (lift on/off)", "charge", "Handling of containers at rail terminal: lift-on/lift-off, reach stacker, documentation.", ["terminal handling", "THC", "lift on lift off", "LOLO", "handling charges"],
     ["terminal handling", "LOLO", "lift on"], ["calc.per_container"], "containers × rate", rx=["(?i)\\blolo\\b", "(?i)terminal\\s*handling"], rng={"INR_per_20": [2500, 6000]}, gst="own_rate", rate=18, sac="996711", tnotes="Container handling 18%.", conf="common_practice", roles=CTO)
v.ch("ground_rent_container", "Ground rent / storage at ICD", "charge", "Storage beyond free days per TEU per day in slabs.", ["ground rent", "storage", "GR"], ["ground rent", "storage"], ["calc.per_time", "calc.tiered"],
     "Σ slab_days × rate × TEU", al={"hi_latn": ["ground rent"]}, rx=["(?i)ground\\s*rent"], gst="own_rate", rate=18, sac="996729", tnotes="Storage 18%.", roles=CTO)
v.ch("stuffing_destuffing", "Stuffing / destuffing / palletisation", "charge", "Container stuffing/destuffing at terminal or factory.", ["stuffing", "destuffing", "de-stuffing", "palletisation"], ["stuffing", "destuffing"], ["calc.per_container", "calc.per_weight"],
     "containers × rate | t × rate", gst="own_rate", rate=18, sac="996711", tnotes="Handling 18%.", roles=CTO)
v.ch("customs_exam_icd", "Customs examination / grounding at ICD", "charge", "Grounding and examination of EXIM containers at ICD.", ["examination", "grounding", "customs exam"], ["examination", "grounding"], ["calc.per_container"], "containers × rate",
     gst="own_rate", rate=18, sac="996711", tnotes="18%.", roles=CTO)
v.ch("reefer_plug_rail", "Reefer plug-in / monitoring at terminal", "charge", "Electricity for reefers at ICD.", ["reefer plug-in", "monitoring"], ["reefer", "plug"], ["calc.per_time"], "hours × rate", gst="own_rate", rate=18, sac="996719", tnotes="18%.", roles=CTO)
v.ch("fmlm_road", "First-mile / last-mile road haulage (by CTO/MTO)", "charge", "Road leg factory↔terminal arranged by CTO/MTO.", ["first mile", "last mile", "road bridging", "door delivery", "trailer"], ["first mile", "last mile", "road"],
     ["calc.per_container", "calc.per_trip"], "containers × road_rate", al={"hi_latn": ["trailer bhada"]}, gst="own_rate", rate=5, sac="996791",
     tnotes="Billed standalone with consignment note → GTA (5% RCM/forward or 18%); billed inside a multimodal through-rate → MTO rate.", conf="verify", roles=CTO)
v.ch("mto_through_freight", "Multimodal through freight (door-to-door)", "base_value", "Single consideration for rail+road (or sea) movement under one multimodal transport document.", ["multimodal freight", "door to door", "through freight", "MTD freight", "DTD rate"],
     ["multimodal", "door to door", "MTD"], ["calc.per_container", "calc.per_trip", "calc.per_weight"], "containers × through_rate", rx=["(?i)multi-?modal", "(?i)door\\s*to\\s*door"],
     gst="own_rate", rate=5, sac="996512", tnotes=MTO_TT, conf="verify", roles=["role.freight_forwarder", "role.transporter"])
v.ch("mto_detention", "Detention of container/truck at consignee (multimodal)", "charge", "Per day after free time at factory.", ["detention", "container detention"], ["detention"], ["calc.per_time"], "max(0, days − free) × rate",
     gst="follows_principal", tnotes="Within multimodal contract → follows through-freight rate (verify).", conf="verify", roles=["role.freight_forwarder"])
v.ch("lashing_securing", "Lashing / securing / dunnage", "charge", "Securing steel coils, autos, machinery on wagons; dunnage material.", ["lashing", "securing", "dunnage", "chocking"], ["lashing", "dunnage"], ["calc.per_unit", "calc.flat"],
     "wagons × rate", gst="own_rate", rate=18, tnotes="18% if separate.", roles=CTO)
v.ch("weighment_rail", "Weighment (in-motion weighbridge)", "charge", "Weighment of rakes at in-motion weighbridges (usually no separate charge; private weighbridges may charge).", ["weighment", "weighbridge", "IMWB"], ["weighment", "weighbridge"],
     ["calc.per_unit"], "wagons × rate", gst="own_rate", rate=18, tnotes="18%.", roles=IR)
v.ch("pft_handling", "Private freight terminal / goods-shed handling (contractor)", "charge", "Loading/unloading by handling contractor at PFT/goods shed (per tonne).", ["handling", "PFT charges", "loading unloading", "hamali"], ["PFT", "handling", "hamali"],
     ["calc.per_weight"], "tonnes × rate", al={"hi_latn": ["hamali", "palledari", "chadhai utrai"]}, gst="own_rate", rate=18, sac="996719", tnotes="18%; handling of agricultural produce exempt.", conf="common_practice", roles=["role.service_provider", "role.contractor"])
v.ch("dfc_premium", "DFC / time-tabled service premium", "charge", "Premium for time-tabled or DFC-routed services where offered (track access charges between IR and DFCCIL are internal) – verify.", ["DFC charge", "time tabled premium", "guaranteed transit"],
     ["DFC", "time-tabled"], ["calc.percent_of_freight", "calc.per_container"], "freight × pct", gst="follows_principal", tnotes="verify", conf="verify", roles=IR)
v.ch("gst_rail", "GST on rail freight / ancillary charges", "tax", "IGST or CGST+SGST at 5% on freight; 18% on ancillary charges (verify).", ["IGST", "CGST", "SGST", "GST 5%"], ["IGST", "CGST", "SGST", "GST"], ["calc.percent_of_subtotal"],
     "freight_taxable × 5% + ancillary × 18%", gst="own_rate", rate=5, inval=False, tnotes=IR_TT, conf="verify", roles=IR)
v.ch("tds_rail", "TDS – nil on Indian Railways; 194C on CTO/MTO", "tax_withholding", "No TDS on sums payable to Government (Indian Railways); private CTO/MTO/CONCOR: 194C 2%.", ["TDS", "194C"], ["TDS", "194C", "393"], ["calc.percent_of_subtotal"],
     "0 for IR; taxable_value × 2% for CTO/MTO companies", gst="not_applicable", inval=False, tnotes="it_1961: s.196 (Govt) / 194C; it_2025: s.393 Table + Govt exclusion (verify).", conf="verify", roles=CTO)

data = {
 "id": "vert.rail_freight_multimodal",
 "name": "Rail freight, container trains and multimodal transport",
 "sector": "services",
 "summary": "Billing for goods moved by rail in India and door-to-door multimodal moves: Indian Railways railway receipts (RR/e-RR via FOIS) priced as chargeable weight (normally wagon PCC) × class rate for the distance slab with surcharges (busy season, development, terminal), punitive overloading, and ancillary demurrage/wharfage/siding/shunting charges; parcel bookings (PWB, leased SLR/parcel vans); container rail by CONCOR and private CTOs priced per TEU by distance and weight slab plus terminal handling, ground rent and stuffing; and MTOs selling through-rates under a multimodal transport document. GST: 5% on IR freight, container rail and domestic multimodal rates revised under GST 2.0 (verify), ancillary charges 18% (verify); no TDS on payments to Indian Railways.",
 "subsegments": [
  {"id": "vert.rail_freight_multimodal.ir_trainload", "name": "Indian Railways trainload (bulk)", "notes": "Coal, iron ore, cement, fertiliser, food grains, steel, POL.",
   "billing_specifics": ["e-RR from FOIS; freight paid via FOIS e-payment / freight account", "Chargeable weight on PCC; punitive charges for overloading", "Busy season & development surcharges; terminal charges", "Demurrage/wharfage at sidings & goods sheds billed separately"]},
  {"id": "vert.rail_freight_multimodal.ir_wagonload", "name": "Wagonload / mini-rake / two-point rake", "notes": "Smaller lots from goods sheds.", "billing_specifics": ["Higher class or surcharge vs trainload (verify)", "Goods-shed handling by contractors; wharfage after free time"]},
  {"id": "vert.rail_freight_multimodal.parcel", "name": "Rail parcel (SLR / VP / leased parcel vans)", "notes": "Traders, e-commerce, newspapers, perishables.",
   "billing_specifics": ["PWB with weight slab freight by scale & distance", "Leaseholders resell space; porterage often informal", "E-way bill with PWB/RR reference"]},
  {"id": "vert.rail_freight_multimodal.container_rail_exim", "name": "EXIM container rail (port ↔ ICD)", "notes": "CONCOR, Adani, Gateway Rail, Hind Terminals, etc.",
   "billing_specifics": ["Haulage per TEU by distance & weight slab", "Terminal handling, ground rent, examination at ICD", "May be billed to line (carrier haulage/IHC) or cargo owner (merchant haulage)"]},
  {"id": "vert.rail_freight_multimodal.container_rail_domestic", "name": "Domestic container rail", "notes": "FMCG, white goods, cement bags, autos in containers.", "billing_specifics": ["Door-to-door with FMLM road legs", "Rate per container per route"]},
  {"id": "vert.rail_freight_multimodal.mto", "name": "Multimodal transport operator (MTO)", "notes": "Registered with DGS; single MTD.", "billing_specifics": ["Through freight lump sum; detention after free days", "GST rate for domestic multimodal revised by GST 2.0 (verify)"]},
  {"id": "vert.rail_freight_multimodal.auto_special_wagons", "name": "Automobile / special-purpose wagon operators", "notes": "AFTO/SFTO rakes (BCACBM etc.).", "billing_specifics": ["Haulage to IR + operator margin", "Freight rebates for owned wagons (verify)"]},
  {"id": "vert.rail_freight_multimodal.siding_pft_operator", "name": "Private siding / PFT / GatiShakti cargo terminal operator", "notes": "Terminal operators earning handling and terminal access charges.", "billing_specifics": ["Handling per tonne; storage; terminal access charge (verify)"]}
 ],
 "typical_roles": ["role.service_provider", "role.transporter", "role.freight_forwarder", "role.contractor", "role.broker", "role.manufacturer", "role.importer", "role.exporter"],
 "typical_channels": ["chan.b2b_credit", "chan.b2b_cash", "chan.institutional", "chan.export", "chan.import"],
 "hsn_sac": [
  {"code": "9965", "description": "Goods transport services", "gst_rate_pct": 5, "notes": "Rail goods transport 5% (verify ITC).", "confidence": "statutory"},
  {"code": "996512", "description": "Rail transport services of goods (incl. containers, parcels, bulk)", "gst_rate_pct": 5, "notes": "IR freight; container rail by others & multimodal – verify GST 2.0 rates.", "confidence": "verify"},
  {"code": "996711", "description": "Container handling services", "gst_rate_pct": 18, "notes": "ICD/terminal", "confidence": "common_practice"},
  {"code": "996729", "description": "Other storage and warehousing", "gst_rate_pct": 18, "notes": "Ground rent", "confidence": "common_practice"},
  {"code": "996731", "description": "Railway pushing or towing services", "gst_rate_pct": 18, "notes": "Shunting (verify)", "confidence": "verify"},
  {"code": "996739", "description": "Other supporting services for railway transport", "gst_rate_pct": 18, "notes": "Siding, demurrage, wharfage (verify)", "confidence": "verify"},
  {"code": "996719", "description": "Other cargo handling", "gst_rate_pct": 18, "notes": "PFT/goods shed handling", "confidence": "common_practice"}
 ],
 "billing_models": ["bm.weight_based", "bm.tariff_slab", "bm.per_trip", "bm.contract_rate", "bm.time_based", "bm.package", "bm.per_piece"],
 "header_fields": v.hfields,
 "line_item_fields": v.lfields,
 "charge_elements": v.charges,
 "uses_universal_charges": ["chg.base_price", "chg.loading", "chg.unloading", "chg.hamali_labour", "chg.handling", "chg.demurrage", "chg.detention", "chg.weighment", "chg.insurance_transit", "chg.surcharge", "chg.documentation_fee", "chg.reimbursement_pure_agent", "chg.shortage_deduction", "chg.damage_deduction", "chg.round_off", "chg.igst", "chg.cgst", "chg.sgst", "chg.tds_income_tax"],
 "computation_order": steps(
  ("Chargeable weight per wagon", "cw_i = max(actual_t_i, PCC_i) (verify commodity-specific rules); overload_i = max(0, actual_t_i − PCC_i − tolerance)", "chargeable_weight"),
  ("Class & distance", "class = commodity tariff class (trainload/wagonload); rate = table(class, chargeable_distance_slab)", "rate_per_t"),
  ("Base freight", "Σ cw_i × rate_per_t (min distance rule applies)", "base_freight"),
  ("Surcharges", "BSS = base × bss% (if season & commodity notified); development = base × ds%; terminal = t × rate each end; congestion where notified", "surcharges"),
  ("Concessions/rebates", "− base × (TEFD/long-lead/own-wagon rebate %)", "rebates"),
  ("Punitive", "Σ overload_i × rate × multiple(slab); misdeclaration penalties", "punitive"),
  ("Freight total (RR)", "base + surcharges − rebates + punitive", "rr_freight"),
  ("Container rail (CTO)", "Σ containers × haulage(size, weight_slab, distance_slab) + terminal handling + ground rent + stuffing + FMLM", "cto_amount"),
  ("Ancillary (IR)", "demurrage = wagons × max(0, hrs − free) × rate; wharfage = units × max(0, hrs − free) × rate; siding/shunting per notified basis", "ancillary"),
  ("GST", "freight lines × 5% (IR; CTO/MTO per GST 2.0 – verify) + ancillary/handling × 18%; IGST if supplier GSTIN state ≠ POS (registered recipient location; unregistered → where goods handed over)", "gst"),
  ("Total", "rr_freight + cto_amount + ancillary + gst ± round_off", "total"),
  ("TDS", "IR: nil; CTO/MTO: taxable × 2% (194C / s.393)", "tds")
 ),
 "documents": [
  {"doc": "doc.loading_slip", "when": "Forwarding note by consignor (declaration of goods, weight, risk) before loading", "mandatory": True, "local_name": "Forwarding note"},
  {"doc": "doc.railway_receipt", "when": "RR / e-RR issued via FOIS after loading & freight assessment; surrendered (or e-RR authenticated) for delivery", "mandatory": True},
  {"doc": "doc.e_way_bill", "when": "Goods > threshold; Part B with RR number; produce before taking delivery (verify)", "mandatory": True},
  {"doc": "doc.tax_invoice", "when": "Consignor's goods invoice; CTO/MTO invoices; IR GST invoice for freight (RR serves as invoice – verify)", "mandatory": True},
  {"doc": "doc.weighbridge_slip", "when": "In-motion weighbridge records for trainload", "mandatory": False},
  {"doc": "doc.cash_receipt", "when": "Money receipt for demurrage/wharfage/parcel charges", "mandatory": False},
  {"doc": "doc.consignment_note", "when": "Multimodal transport document issued by MTO / FMLM road consignment note", "mandatory": False, "local_name": "MTD"},
  {"doc": "doc.lorry_receipt", "when": "First/last-mile road legs", "mandatory": False},
  {"doc": "doc.bill_of_entry", "when": "EXIM import containers cleared at ICD", "mandatory": False},
  {"doc": "doc.shipping_bill", "when": "EXIM export containers from ICD", "mandatory": False},
  {"doc": "doc.gate_pass", "when": "Terminal gate-in/out, container EIR", "mandatory": False},
  {"doc": "doc.pod", "when": "Delivery acknowledgement (MTO/CTO door delivery)", "mandatory": False},
  {"doc": "doc.freight_bill", "when": "CTO/MTO monthly bills", "mandatory": False},
  {"doc": "doc.debit_note", "when": "Shortage/damage claims, punitive recoveries", "mandatory": False},
  {"doc": "doc.insurance_claim_invoice", "when": "Claims against IR (Railway Claims Tribunal) or insurer", "mandatory": False},
  {"doc": "doc.tds_certificate", "when": "TDS by customers of CTO/MTO", "mandatory": False}
 ],
 "document_flows": [
  {"name": "Trainload siding to siding", "flow": ["doc.loading_slip", "doc.weighbridge_slip", "doc.railway_receipt", "doc.e_way_bill", "doc.cash_receipt"], "notes": "FOIS demand → rake placement → loading → forwarding note → weighment → e-RR & e-payment → transit → unloading (demurrage) → e-RR delivery."},
  {"name": "EXIM import via ICD", "flow": ["doc.bill_of_lading_master", "doc.railway_receipt", "doc.bill_of_entry", "doc.tax_invoice", "doc.gate_pass", "doc.e_way_bill", "doc.lorry_receipt"]},
  {"name": "Rail parcel", "flow": ["doc.tax_invoice", "doc.e_way_bill", "doc.railway_receipt", "doc.cash_receipt"], "notes": "PWB issued at parcel office (RR-type document)."},
  {"name": "Domestic multimodal door-to-door", "flow": ["doc.tax_invoice", "doc.e_way_bill", "doc.consignment_note", "doc.railway_receipt", "doc.pod", "doc.freight_bill"]}
 ],
 "taxes": [
  {"tax": "tax.gst.igst", "when": "Supplier zone/operator GSTIN state ≠ POS", "notes": "5% freight; 18% ancillary"},
  {"tax": "tax.gst.cgst", "when": "Intra-state", "notes": ""},
  {"tax": "tax.gst.sgst", "when": "Intra-state", "notes": ""},
  {"tax": "tax.gst.utgst", "when": "Intra-UT", "notes": ""},
  {"tax": "tax.it.tds", "when": "Private CTO/MTO/handling contractors (194C); not on IR", "notes": "it_2025 s.393 (verify)"}
 ],
 "compliance": v.comps,
 "scale_variations": {
  "scale.nano": "Small traders booking parcels at a station parcel office or through a parcel-van leaseholder/agent: PWB plus cash to porters and the agent; kacha slips from leaseholders ('per bundle'); informal 'chai-pani' to staff is never billable.",
  "scale.micro": "Goods-shed traders (fertiliser, cement, food grain stockists) taking wagonload/mini-rake: pay freight via FOIS through an agent, wharfage/demurrage receipts; handling contractor bills (hamali per tonne).",
  "scale.small": "Regional multimodal/MTO or ICD-based forwarder: CTO haulage + FMLM trucks; monthly invoices; GST 2.0 rate choice; DGS MTO registration.",
  "scale.medium": "Industrial shippers with private sidings (cement, steel): FOIS e-payment freight account, demurrage waiver claims, siding agreements, weighbridge reconciliation, transit-loss claims.",
  "scale.large": "Power/steel/coal majors moving thousands of rakes: rake-wise e-RR reconciliation to ERP, freight audit, BSS/DS/TC checks, punitive charge disputes, Railway Claims Tribunal claims.",
  "scale.enterprise_listed": "CONCOR and listed CTOs/terminal operators: published tariffs per TEU/slab, terminal networks, customer portals, multi-state GSTINs; shippers like listed cement/steel cos with dedicated logistics arms."
 },
 "role_variations": {
  "role.service_provider": "Indian Railways (zonal railways, state-wise GSTINs) – freight 5%, ancillary 18% (verify); no TDS on payments to it.",
  "role.transporter": "CTO (container train operator) – haulage + terminal services; FMLM via own/hired trucks.",
  "role.freight_forwarder": "MTO issuing multimodal transport document with through-rate; registered with DGS.",
  "role.contractor": "Goods-shed/PFT handling contractor – per tonne loading/unloading (18%).",
  "role.broker": "Parcel van leaseholders/agents reselling space to traders.",
  "role.manufacturer": "Siding owner/consignor paying freight via freight account; demurrage exposure.",
  "role.importer": "Merchant haulage from port to ICD via CTO; ground rent and examination at ICD.",
  "role.exporter": "Factory stuffing → ICD → rail to port; CTO haulage + terminal charges."
 },
 "state_variations": [
  sv("state.OD", "Talcher/IB Valley coal and Keonjhar/Joda iron ore loading (ECoR); Paradip port rail traffic; heavy demurrage/punitive overloading scrutiny.", ["Talcher", "BOXN", "punitive"]),
  sv("state.JH", "Dhanbad coal belt (ECR); Eastern DFC junction areas; coal sidings.", ["Dhanbad", "siding"]),
  sv("state.CG", "Korba/Raigarh coal; Kirandul–Kottavalasa iron ore line (KK line) to Vizag; Bhilai steel.", ["Korba", "KK line"]),
  sv("state.WB", "Kolkata/Haldia port rail; Sealdah/Howrah parcel; Dankuni (Eastern DFC eastern end planned – verify).", ["Howrah parcel"], "verify"),
  sv("state.BR", "Sonnagar – Eastern DFC eastern terminal; Patna goods sheds (fertiliser, cement).", ["Sonnagar", "EDFC"]),
  sv("state.UP", "Eastern & Western DFC meet at Dadri; ICD Dadri, Kanpur (CONCOR), Moradabad; Khurja junction.", ["Dadri", "DFC"]),
  sv("state.PB", "Eastern DFC western terminal at Sahnewal (Ludhiana); ICDs Dhandari Kalan; food grain (FCI) rakes – GST-exempt goods when by rail (verify).", ["Sahnewal", "FCI rake"]),
  sv("state.HR", "Western DFC via Rewari; ICDs Garhi Harsaru, Rewari, Ballabgarh; Kathuwas MMLP.", ["Rewari", "WDFC"]),
  sv("state.RJ", "Western DFC Rewari–Palanpur section; ICD Kanakpura/Jaipur; cement/limestone rakes.", ["WDFC"]),
  sv("state.GJ", "Western DFC to Mundra/Pipavav/Kandla; ICD Khodiyar; MMLPs; double-stack container trains.", ["double stack", "WDFC"]),
  sv("state.MH", "JNPT (WDFC terminus under construction/completion – verify), ICD Nagpur, Pune (Talegaon); Mathadi labour at goods sheds.", ["JNPT rail", "Mathadi"], "verify"),
  sv("state.DL", "ICD Tughlakabad (CONCOR), Patparganj; parcel at New Delhi/Old Delhi stations.", ["ICD TKD"]),
  sv("state.KA", "Bellary–Hospet iron ore rakes; ICD Whitefield; parcel at KSR Bengaluru.", ["Whitefield"]),
  sv("state.GA", "Iron ore rakes to Mormugao (historic, curtailed after mining ban – verify).", [], "verify"),
  sv("state.AP", "Vizag steel & port rail; Krishnapatnam port rail link.", []),
  sv("state.TS", "ICD Sanathnagar; cement belt (Nalgonda) rakes.", []),
  sv("state.TN", "Chennai port & Kattupalli rail; Tuticorin; ICD Tondiarpet/Irugur (Coimbatore).", ["Irugur"]),
  sv("state.KL", "Vallarpadam ICTT rail link; parcel traffic for fish/perishables.", []),
  sv("state.MP", "Coal (Singrauli), cement (Satna/Katni) rakes; ICD Pithampur.", ["Singrauli", "Satna"]),
  sv("state.AS", "NFR gateway Guwahati; Amingaon ICD; rail-river multimodal options.", []),
  sv("state.MZ", "Bairabi–Sairang new line extends rail freight to Aizawl area (verify opening status).", [], "verify"),
  sv("state.TR", "Agartala rail link; limited freight.", []),
  sv("state.ML", "Limited rail (Mendipathar).", []),
  sv("state.AR", "Naharlagun rail head; limited freight.", []),
  sv("state.NL", "Dimapur rail head for Nagaland freight.", []),
  sv("state.MN", "Jiribam rail head; line to Imphal under construction (verify).", [], "verify"),
  sv("state.JK", "USBRL completed to Srinagar/Baramulla (verify freight services); Jammu goods sheds.", [], "verify"),
  sv("state.UK", "Haridwar/Kathgodam goods sheds; limited freight.", []),
  sv("state.HP", "Narrow-gauge only; cement moved by road to rail heads in Punjab.", [])
 ],
 "regional_terms": [
  rt("RR / rail bilty", "hi_latn", "doc.railway_receipt"), rt("maal bhada / rail bhada", "hi_latn", c("rr_freight")), rt("malgadi", "hi_latn", c("rr_freight"), "goods train"),
  rt("rake", "en", f("rake_type"), "full train of wagons"), rt("damrej", "hi_latn", c("demurrage_wagon")), rt("warfej", "hi_latn", c("wharfage_goods_shed")),
  rt("PWB", "en", f("parcel_way_bill")), rt("coolie / kuli", "hi_latn", c("parcel_porterage")), rt("chadhai-utrai", "hi_latn", c("pft_handling"), "loading-unloading"),
  rt("dand bhada", "hi_latn", c("punitive_overloading")), rt("TEFD", "en", c("concession_rebate")), rt("FOIS", "en", f("fois_indent")),
  rt("rayil kattanam", "ta_latn", c("rr_freight")), rt("rail bhara", "bn_latn", c("rr_freight")), rt("door to door / DTD", "en", c("mto_through_freight"))
 ],
 "detection_signals": {
  "strong": ["RR No / e-RR", "FOIS", "wagon no + PCC", "BOXN / BCN / BLC", "rake", "class rate", "busy season surcharge", "development surcharge", "demurrage per wagon hour", "wharfage", "siding charge", "CONCOR", "haulage per TEU", "PWB"],
  "medium": ["ICD", "terminal handling", "ground rent", "multimodal", "MTD", "goods shed", "PFT"],
  "weak": ["freight", "tonne", "station"],
  "hsn_prefixes": ["9965", "996512", "996711", "996729", "996731", "996739"],
  "units": ["unit.metric_ton", "unit.teu", "unit.container_20", "unit.container_40", "unit.hour", "unit.day", "unit.kilometre", "unit.kilogram"],
  "regex": {
   "rr_no": "(?i)\\b(?:e-?)?R\\.?R\\.?\\s*(?:no\\.?|number)?\\s*[:\\-]?\\s*(\\d{8,12})\\b",
   "wagon_no_11": "\\b\\d{11}\\b",
   "station_code": "\\b[A-Z]{2,5}\\b",
   "container_iso6346": "\\b[A-Z]{3}[UJZ]\\s?\\d{6}\\s?\\d\\b",
   "pwb": "(?i)\\bP\\.?W\\.?B\\.?\\s*(?:no\\.?)?\\s*[:\\-]?\\s*(\\d{5,12})",
   "wagon_type": "\\b(BOXN(HL|HA|R)?|BCN(A|HL)?|BOBRN|BOST|BTPN|BLC[AB]?|BLL|BCACBM|BRN|BTAP|VPU|SLR|BCFC|BOY)\\b"
  },
  "negative": ["passenger", "PNR", "berth", "ticket", "airway bill", "bill of lading", "LR No"]
 },
 "validation_rules": v.rules,
 "example_invoices": [],
 "edge_cases": [
  "Wagon loaded below PCC is still charged on PCC (verify commodity exceptions) – shippers' 'actual weight' freight claims are wrong.",
  "Overloading beyond tolerance attracts punitive charges in slabs – often disputed using weighbridge calibration records.",
  "Busy season surcharge applies only in notified months and commodities; containers/coal often excluded (verify current circular).",
  "Freight on exempt goods by rail (food grains, salt, milk, agri produce, etc. – verify list) has no GST, but demurrage on the same rake may be taxable.",
  "e-RR delivery without paper RR: consignee authentication in FOIS; banks financing goods may still want RR copies.",
  "Demurrage waiver granted months later → refund; GST on waived demurrage must be reversed via credit note equivalent.",
  "Container rail billed by CTO to a shipping line (IHC) vs to cargo owner (merchant haulage): rates and GST treatment flow differently.",
  "Domestic multimodal with an ocean leg (e.g. Mundra→Kattupalli coastal + rail) – MTO rate vs separate legs (verify).",
  "Parcel leaseholder charging traders a per-bundle rate above IR's PWB charge – leaseholder's own supply (GST classification verify).",
  "IR has state-wise GSTINs per zone; RR issued at forwarding station decides supplier GSTIN – POS for registered recipient = recipient state.",
  "Payments to Indian Railways: no TDS (Govt); CONCOR is a company → TDS 194C applies.",
  "Transit loss/shortage claims against IR go to Railway Claims Tribunal; not deductible from freight.",
  "GST 2.0 changed container-rail and multimodal rates: invoices around 22 Sep 2025 need time-of-supply checks."
 ],
 "related_verticals": ["vert.road_transport_gta", "vert.ocean_shipping_freight_forwarding", "vert.import_export_trade", "vert.mining_coal_minerals", "vert.cement_building_materials", "vert.steel_metals_scrap", "vert.agri_mandi_apmc", "vert.warehousing_cold_storage_3pl", "vert.petroleum_fuel_gas"],
 "sources_to_verify": [
  "Indian Railways Goods Tariff / Rates Circulars – class rates, distance slabs, busy season surcharge, development surcharge, terminal charges, punitive charges",
  "Railway Board circulars on demurrage, wharfage, siding and shunting charges (current rates and free time)",
  "Railways Act 1989 – liability, risk rates, Railway Claims Tribunal",
  "FOIS e-RR / e-payment procedures",
  "CBIC Notification 11/2017-CTR as amended incl. GST 2.0 (Sep 2025) – rail goods, container rail by non-IR operators, multimodal transport",
  "CBIC Notification 12/2017-CTR – goods exempt when transported by rail",
  "Multimodal Transportation of Goods Act 1993 – MTO registration with DGS",
  "CONCOR / private CTO published tariffs (haulage slabs, terminal, ground rent)",
  "Income-tax: s.196 (Govt payees) & 194C (1961); Income-tax Act 2025 s.393 equivalents",
  "Wagon investment / leasing schemes (GPWIS, LWIS, AFTO, SFTO) current rebate rules",
  "DFCCIL operations and any customer-facing DFC tariffs"
 ]
}

v.comp("fois_registration", "FOIS registration & e-demand", "Customers booking wagons/rakes", "Register demand electronically with registration fee; e-RR and e-payment.", "common_practice")
v.comp("forwarding_note", "Forwarding note & correct declaration", "Every rail consignment", "Consignor declares commodity, weight, risk rate; misdeclaration attracts punitive charges (Railways Act).", "statutory")
v.comp("eway_bill_rail", "E-way bill for rail movement", "Goods above threshold moved by rail", "Generate EWB with RR/PWB no. as transport document; railway delivers only on production of EWB (verify).", "verify")
v.comp("mto_registration", "MTO registration", "Persons issuing multimodal transport documents", "Registration with DGS under Multimodal Transportation of Goods Act 1993.", "statutory")
v.comp("cto_concession", "CTO permission/concession", "Private container train operators", "Concession agreement with Indian Railways; haulage charges payable to IR.", "common_practice")
v.comp("customs_icd", "Customs procedures at ICD", "EXIM containers by rail", "Transhipment/ICD procedures; BE/SB filed at ICD; bonded movement port↔ICD (verify current procedure).", "verify")
v.comp("no_tds_govt", "No TDS on payments to Indian Railways", "Freight/demurrage paid to IR", "Sums payable to Government not subject to TDS (s.196, 1961 Act; verify 2025-Act equivalent).", "verify")
v.comp("gst2_rate_change", "GST 2.0 rate transition (22 Sep 2025)", "Container rail by non-IR operators & domestic multimodal", "Apply new rate based on time of supply rules; verify ITC conditions of new rate.", "verify")
v.comp("hazardous_rail", "Dangerous goods by rail (Red Tariff)", "Petroleum, gases, explosives", "IR Red Tariff rules for dangerous goods; tank wagon norms.", "common_practice")

v.rule("chargeable_weight", "chargeable_weight_t ≥ PCC for each wagon (unless commodity exception) and ≥ actual weight", "error")
v.rule("freight_arith", "freight = Σ chargeable_t × rate_per_t (± ₹1)", "error")
v.rule("surcharge_pct", "BSS/DS = base_freight × pct; applied only if season/commodity notified", "warn")
v.rule("punitive_arith", "punitive = overload_t × rate × multiple(slab); overload_t = actual − PCC − tolerance", "warn")
v.rule("demurrage_arith", "demurrage = wagons × max(0, hours − free_hours) × rate (+ slab step-ups)", "error")
v.rule("wharfage_arith", "wharfage = units × max(0, hours_or_days − free) × rate", "error")
v.rule("cto_haulage_slab", "CTO haulage rate matches size × weight slab × distance slab table", "warn")
v.rule("gst_rates", "IR freight 5%; ancillary 18% (verify); CTO/MTO rate per GST 2.0 table (no 12% after 22 Sep 2025)", "error")
v.rule("no_tds_ir", "No TDS on IR payments; 194C on CTO/MTO", "warn")
v.rule("wagon_no_format", "wagon_no is 11 digits (check digit – verify algorithm)", "info")
v.rule("container_check_digit", "container_no passes ISO 6346 check digit", "error")
v.rule("parcel_slab", "parcel chargeable kg = ceil(kg/10)×10 ≥ min; freight = slabs × rate", "warn")
v.rule("exempt_goods", "If commodity in rail-exempt list (verify) → GST on freight 0", "warn")

data["validation_rules"] = v.rules
data["compliance"] = v.comps

data["example_invoices"] = [
 {"title": "Coal trainload e-RR – Talcher (Odisha) → Punjab power plant siding, 58 BOXNHL wagons", "scale": "scale.enterprise_listed", "state": "state.OD",
  "header": {"rr_no": "e-RR 261234567 (illustrative)", "rr_date": "2026-11-12", "from_station": "Talcher area colliery siding", "to_station": "Rajpura thermal plant siding (PB)", "rake_type": "BOXNHL", "no_of_wagons": 58, "commodity": "Coal – class 145 (illustrative)", "chargeable_distance": 1600, "payment_mode": "paid_fois_epayment", "freight_payer": "power company (GSTIN 03…)", "supplier_gstin": "East Coast Railway – Odisha GSTIN"},
  "lines": [
   {"field": f("chargeable_weight_t"), "desc": "58 × PCC 64 t", "value": 3712},
   {"charge": c("rr_freight"), "desc": "3,712 t × ₹2,050/t (illustrative rate)", "amount": 7609600},
   {"charge": c("development_surcharge"), "desc": "2% of base (verify)", "amount": 152192},
   {"charge": c("terminal_charge"), "desc": "3,712 t × ₹20/t (illustrative, verify)", "amount": 74240}],
  "totals": {"taxable_freight": 7836032, "igst_5": 391801.60, "round_off": 0.40, "rr_total": 8227834, "tds": 0,
             "separate_demurrage_bill": {"calc": "58 wagons × 6 h beyond free time × ₹150", "amount": 52200, "igst_18_verify": 9396, "total": 61596}},
  "notes": "Registered recipient in Punjab, supplier GSTIN Odisha → IGST. Busy season surcharge not applied (coal assumed exempt from BSS – verify). No TDS: Indian Railways is Government. All rates illustrative – take actual class rate table."},
 {"title": "CONCOR EXIM import – JNPT → ICD Tughlakabad, 2×20' (10–20 t slab), Delhi importer", "scale": "scale.medium", "state": "state.DL",
  "header": {"invoice_no": "TKD/IMP/26-27/22145", "supplier": "CTO, Delhi GSTIN", "recipient": "Delhi importer (GSTIN 07…)", "containers": "TCKU3001547, MSKU1234565", "weight_slab": "10_20t", "distance_slab": "1301–1400 km"},
  "lines": [
   {"charge": c("cto_haulage"), "qty": 2, "rate": 32500, "amount": 65000, "gst_pct": "5 (verify GST 2.0)"},
   {"charge": c("terminal_handling_icd"), "qty": 2, "rate": 4200, "amount": 8400, "gst_pct": 18},
   {"charge": c("ground_rent_container"), "desc": "2 TEU × 2 days beyond free × ₹520", "amount": 2080, "gst_pct": 18},
   {"charge": c("customs_exam_icd"), "qty": 1, "rate": 3100, "amount": 3100, "gst_pct": 18}],
  "totals": {"haulage_taxable": 65000, "cgst_2_5": 1625, "sgst_2_5": 1625, "services_taxable": 13580, "cgst_9": 1222.20, "sgst_9": 1222.20, "round_off": -0.40, "invoice_total": 84274, "tds_194c_2pct": 1572, "net_payable": 82702},
  "notes": "Merchant haulage billed to importer (not via line IHC). Haulage GST rate after GST 2.0 to be verified; rates illustrative."},
 {"title": "Rail parcel PWB – Surat → Howrah, 6 textile bundles 240 kg, small trader", "scale": "scale.nano", "state": "state.GJ",
  "header": {"pwb_no": "PWB 0045123 (illustrative)", "from": "Surat parcel office", "to": "Howrah", "sender": "unregistered saree trader", "goods_value": 120000, "ewaybill_no": "required (inter-state > ₹50,000) with PWB no."},
  "lines": [
   {"field": f("parcel_weight_kg"), "value": 240},
   {"charge": c("parcel_freight"), "desc": "24 slabs of 10 kg × ₹110 (illustrative scale rate)", "amount": 2640},
   {"charge": c("gst_rail"), "desc": "5%: CGST 66 + SGST 66", "amount": 132}],
  "totals": {"pwb_total": 2772, "porterage_cash_not_on_pwb": 300},
  "notes": "Unregistered recipient → POS = place where goods handed over (Gujarat) → CGST+SGST by Western Railway's Gujarat GSTIN. ₹300 cash to licensed porters is outside the PWB; any 'chai-pani' to staff is informal and never billable."},
 {"title": "Domestic multimodal MTO bill – Ahmedabad → Guwahati door-to-door, 1×40' domestic container", "scale": "scale.small", "state": "state.GJ",
  "header": {"invoice_no": "MTO/AMD/26-27/0311", "mto_document_no": "MTD-AMD-GHY-0311", "supplier": "MTO (GSTIN 24…, DGS registered)", "recipient": "Ahmedabad FMCG distributor (GSTIN 24…)", "route": "Factory → ICD Khodiyar → rail → Amingaon → consignee"},
  "lines": [
   {"charge": c("mto_through_freight"), "desc": "Door-to-door through rate incl. FMLM", "amount": 145000},
   {"charge": c("mto_detention"), "desc": "1 day beyond 2 free days at consignee × ₹3,000", "amount": 3000}],
  "totals": {"taxable": 148000, "cgst_2_5_verify": 3700, "sgst_2_5_verify": 3700, "invoice_total": 155400, "tds_194c_2pct": 2960, "net_payable": 152440},
  "notes": "Intra-state (GJ supplier, GJ recipient). Domestic multimodal rate under GST 2.0 shown at 5% – verify (18% with ITC option may apply)."}
]

ver = write("rail_freight_multimodal", data)
print("\n".join(ver))
