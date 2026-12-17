import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/generators/bed"))
from lib import *

v = V("packers_movers")
c, f = v.c, v.f
PM = ["role.service_provider", "role.transporter"]
CLS = "Classification disputed: (a) mover issuing a consignment note = GTA → whole composite move (packing+transport) at GTA rates: 5% RCM/forward or 18% forward with ITC; GTA service to an unregistered individual is exempt; (b) many movers treat the package as 'packing & moving' and charge 18% on everything; AAR rulings differ – verify."

# ---------------- header fields
v.hf("quote_no", "Quotation / estimate number", "code", en=["quotation no", "estimate no", "quote ref", "survey ref"], al={"hi_latn": ["quotation", "kotation"]})
v.hf("survey_date", "Pre-move survey date / mode", "date", en=["survey date", "video survey", "physical survey"])
v.hf("gr_no", "Consignment note / GR / LR / docket no", "code", req=True, en=["GR No", "LR No", "consignment note", "CN No", "docket", "bilty"], al={"hi_latn": ["bilty", "builty"]},
     val="Presence makes the mover a GTA for GST; IBA-approved/claim submissions usually need it.")
v.hf("invoice_no", "Bill / invoice number", "code", req=True, en=["bill no", "invoice no"])
v.hf("move_date", "Packing / loading date and delivery date", "date", req=True, en=["shifting date", "move date", "packing date", "delivery date"], al={"hi_latn": ["shifting ki tarikh"]})
v.hf("customer", "Customer (individual / employer / company)", "string", req=True, en=["customer", "client", "shipper", "name"], val="If employer pays, bill to employer GSTIN (RCM implications).")
v.hf("customer_type", "Customer type", "enum", enum=["individual_unregistered", "employee_reimbursed", "company_registered", "govt_dept", "bank_employee_iba", "defence_personnel"], en=["self", "company paid", "corporate", "govt employee", "defence"])
v.hf("customer_gstin", "Customer GSTIN (if company)", "code", en=["GSTIN"], val="GSTIN regex; absent for individuals.")
v.hf("origin_address", "Origin address, floor, lift", "string", req=True, en=["from address", "pickup address", "origin", "floor", "lift available"], al={"hi_latn": ["purana ghar", "kahan se", "manzil"]})
v.hf("destination_address", "Destination address, floor, lift", "string", req=True, en=["to address", "drop address", "destination"], al={"hi_latn": ["naya ghar", "kahan tak"]})
v.hf("distance_km", "Distance (km)", "quantity", unit="unit.kilometre", en=["distance", "km"])
v.hf("move_type", "Move type", "enum", enum=["local_intra_city", "inter_city", "international", "office_relocation", "vehicle_only", "storage_only", "part_load_shared"], req=True,
     en=["local shifting", "intercity", "domestic relocation", "office shifting", "car transport", "part load"], al={"hi_latn": ["ghar shifting", "saman shifting", "local shifting"]})
v.hf("house_size", "House / office size", "enum", enum=["1RK", "1BHK", "2BHK", "3BHK", "4BHK", "villa", "office_small", "office_large"], en=["1 BHK", "2 BHK", "3 BHK", "villa", "seats"])
v.hf("total_volume", "Total volume (CFT)", "quantity", unit="unit.cubic_foot", en=["CFT", "volume", "cubic feet", "load size"], val="Typical: 1BHK 300–450 cft, 2BHK 500–750, 3BHK 800–1,200 (common practice).")
v.hf("vehicle", "Vehicle type & number / dedicated vs shared", "string", en=["truck", "vehicle", "container truck", "dedicated", "shared", "14 ft", "17 ft", "20 ft", "32 ft"], al={"hi_latn": ["gaadi", "tempo", "chhota hathi"]})
v.hf("declared_value", "Declared value of goods (for insurance)", "money", req=True, en=["declared value", "value of goods", "insured value", "IDV"], al={"hi_latn": ["saman ki keemat"]})
v.hf("insurance_option", "Insurance / risk option", "enum", enum=["none_owners_risk", "transit_insurance_insurer", "carrier_risk_cover", "comprehensive_incl_storage"], en=["insurance", "transit insurance", "owner's risk", "carrier's risk"])
v.hf("inventory_ref", "Inventory list / packing list reference", "string", en=["inventory list", "packing list", "item list"], val="Itemised list signed at origin; basis for claims.")
v.hf("employer_policy_ref", "Employer relocation policy / approval ref", "string", en=["transfer order", "relocation approval", "entitlement"], val="Govt/bank/PSU entitlement by grade (truck size/ CFT / km) – verify norms.")
v.hf("gst_payable_by", "GST payable by", "enum", enum=["customer_rcm", "mover_forward_5", "mover_forward_18", "exempt_unregistered_individual", "mover_18_packing_service"], en=["GST payable by", "RCM", "GST @18%"])
v.hf("ewaybill_status", "E-way bill status", "enum", enum=["not_required_household_effects", "generated", "required_commercial_goods"], en=["e-way bill", "EWB"],
     val="Used personal and household effects are exempt from e-way bill (rule 138(14) annexure – verify); office goods/new goods need EWB.")
v.hf("payment_mode_terms", "Advance / balance terms", "string", en=["advance", "balance at delivery", "payment terms"], al={"hi_latn": ["advance", "baki delivery pe"]})

# ---------------- line fields
v.lf("item_category", "Item category", "enum", enum=["furniture", "electronics", "appliances", "kitchen", "clothes_books", "fragile_glass_crockery", "vehicle", "plants", "it_assets", "office_furniture", "piano_antique", "others"], en=["category", "room"])
v.lf("item_desc", "Item description", "string", req=True, en=["item", "article", "description"], al={"hi_latn": ["saman", "saamaan"]}, ex=["3-seater sofa", "double door fridge", "Activa"])
v.lf("qty", "Quantity", "quantity", unit="unit.piece", req=True, en=["qty", "nos", "pcs"], al={"hi_latn": ["nag"]})
v.lf("cartons", "Number of cartons / packages", "quantity", unit="unit.carton", en=["cartons", "boxes", "packages", "pkgs"], al={"hi_latn": ["dabbe", "peti"]})
v.lf("packing_type", "Packing type", "enum", enum=["bubble_wrap", "corrugated_roll", "carton", "wooden_crate", "stretch_film", "foam", "blanket_wrap", "anti_static", "none"], en=["packing", "bubble", "crate", "corrugation"])
v.lf("item_cft", "Item volume (CFT)", "quantity", unit="unit.cubic_foot", en=["CFT", "volume"])
v.lf("item_value", "Declared value per item", "money", en=["value", "declared value"])
v.lf("condition_remarks", "Pre-existing condition remarks", "string", en=["condition", "remarks", "scratches", "dent"], val="Recorded at packing to defend damage claims")
v.lf("dismantle_flag", "Dismantling/reassembly required", "boolean", en=["dismantle", "assemble", "fitting"], al={"hi_latn": ["kholna-jodna"]})
v.lf("floor_no", "Floor (origin/destination) and lift", "string", en=["floor", "lift", "stairs"], al={"hi_latn": ["manzil", "sidhi"]})
v.lf("vehicle_details", "Vehicle details (for car/bike carriage)", "string", en=["car model", "reg no", "bike model", "RC"], val="Registration no., RC copy, odometer, fuel level, dents photo")
v.lf("rate", "Rate", "money", req=True, en=["rate", "charges"])
v.lf("rate_basis", "Rate basis", "enum", enum=["lump_sum", "per_cft", "per_km", "per_truck", "per_item", "per_carton", "per_labour_day", "per_floor", "per_month", "pct_of_value"], req=True, en=["lump sum", "per cft", "per item", "per floor"])
v.lf("amount", "Amount", "money", req=True, en=["amount", "total"])
v.lf("labour_count", "Labour count × days", "quantity", unit="unit.person", en=["labour", "helpers", "manpower"], al={"hi_latn": ["mazdoor", "palledar", "labour"]})
v.lf("storage_days", "Storage days / months", "quantity", unit="unit.day", en=["storage days", "storage months"])
v.lf("damage_reported", "Damage reported at delivery", "string", en=["damage", "breakage", "missing"], al={"hi_latn": ["toot", "tuta", "gayab"]})
v.lf("claim_amount", "Claim amount", "money", en=["claim", "claim amount"])
v.lf("gst_rate_line", "GST rate applied", "percent", en=["GST %"], val="0 / 5 / 18 depending on classification")
v.lf("line_hsn_sac", "SAC on line", "code", en=["SAC"], ex=["996791", "998540"])

# ---------------- charges
v.ch("transportation", "Transportation charges (truck)", "base_value", "Truck freight for the move – lump sum by truck size & distance, per km, or per CFT in shared trucks.",
     ["transportation charges", "freight", "truck charges", "vehicle charges", "transport charges"], ["transportation", "freight", "truck", "vehicle charges"], ["calc.per_trip", "calc.per_distance", "calc.per_volume"],
     "dedicated: truck_rate(size, km) | shared: cft * rate_per_cft | km * rate_per_km",
     al={"hi": ["भाड़ा", "गाड़ी भाड़ा"], "hi_latn": ["bhada", "gaadi bhada", "truck ka bhada", "kiraya"], "mr_latn": ["gadi bhade"], "kn_latn": ["lorry baadige"], "ta_latn": ["vandi vaadagai"], "te_latn": ["kiraya"], "bn_latn": ["gari bhara"]},
     rx=["(?i)transport(ation)?\\s*(chg|charges?)", "(?i)\\bbha+da\\b"], basis=f("distance_km"), rng={"INR_17ft_1000km": [28000, 45000], "INR_per_cft_shared_long_haul": [25, 60]},
     gst="own_rate", rate=18, sac="996791", tnotes=CLS, conf="verify", roles=PM, ledger="Relocation Income", side="cr")
v.ch("packing_labour_material", "Packing charges (labour + material)", "charge", "Packing of household/office goods incl. cartons, bubble wrap, corrugated rolls, tape, stretch film.",
     ["packing charges", "packing", "packing & material", "wrapping charges"], ["packing", "bubble wrap", "carton", "packaging"], ["calc.flat", "calc.per_volume", "calc.per_piece"], "lump sum | cft * rate | items * rate",
     al={"hi": ["पैकिंग"], "hi_latn": ["packing", "paiking", "packing kharcha", "bandhai"], "mr_latn": ["packing"], "ta_latn": ["packing"], "bn_latn": ["packing khoroch"]}, rx=["(?i)packing\\s*(chg|charges?|&\\s*material)?"],
     rng={"pct_of_transport": [30, 60], "INR_2BHK_lump": [8000, 18000]}, gst="follows_principal", rate=18, sac="998540", tnotes=CLS, conf="verify", roles=PM)
v.ch("packing_material_separate", "Packing material (separately itemised)", "charge", "Cartons, bubble rolls, corrugated sheets, foam, stretch film billed per unit.",
     ["packing material", "cartons", "bubble roll", "corrugated sheet", "stretch film", "tape"], ["material", "carton", "bubble", "corrugated"], ["calc.per_piece", "calc.per_unit"], "Σ units * unit_price",
     al={"hi_latn": ["dabba", "gatta", "bubble", "patti"]}, gst="follows_principal", tnotes="Part of composite service; if sold standalone, goods rates (corrugated boxes/cartons 5% after GST 2.0, plastic film 18% – verify).", conf="verify", roles=PM)
v.ch("wooden_crating", "Wooden crating", "charge", "Custom wooden crates for TVs, glass tops, idols, artwork, marble.", ["wooden crate", "crating", "wooden box", "pallet crate"], ["crate", "crating", "wooden"],
     ["calc.per_piece", "calc.per_volume"], "crates * rate | cft * rate_per_cft", al={"hi_latn": ["lakdi ki peti", "crate"]}, rng={"INR_per_crate": [800, 4000]}, gst="follows_principal", roles=PM)
v.ch("loading", "Loading charges", "charge", "Labour for carrying and loading into the truck.", ["loading", "loading charges", "labour loading"], ["loading", "ladai"], ["calc.flat", "calc.per_unit"], "labour * rate | lump",
     al={"hi_latn": ["ladai", "laadai", "chadhai", "palledari"]}, gst="follows_principal", roles=PM)
v.ch("unloading", "Unloading charges", "charge", "Unloading at destination and placing in rooms.", ["unloading", "unloading charges"], ["unloading", "utrai"], ["calc.flat", "calc.per_unit"], "labour * rate | lump",
     al={"hi_latn": ["utrai", "utaarai", "utarvai"]}, gst="follows_principal", roles=PM)
v.ch("unpacking_rearrangement", "Unpacking & rearrangement", "charge", "Unpacking cartons, placing items, debris removal.", ["unpacking", "unpacking & rearranging", "unpack", "rearrangement"], ["unpacking", "rearrang"],
     ["calc.flat"], "lump", al={"hi_latn": ["kholna", "saman jamana"]}, gst="follows_principal", roles=PM)
v.ch("dismantle_reassemble", "Furniture dismantling & reassembly", "charge", "Beds, wardrobes, modular furniture, dining tables.", ["dismantling", "reassembly", "carpentry", "fitting", "assembly"], ["dismantl", "reassembl", "carpenter"],
     ["calc.per_piece", "calc.flat"], "items * rate", al={"hi_latn": ["kholna jodna", "carpenter kharcha", "mistri"]}, rng={"INR_per_item": [300, 1500]}, gst="follows_principal", roles=PM)
v.ch("ac_uninstall_install", "AC uninstallation & installation", "charge", "Split/window AC removal and re-fitting; gas top-up extra.", ["AC installation", "AC uninstallation", "AC fitting", "gas filling"], ["AC", "split AC", "gas"],
     ["calc.per_piece"], "units * rate (+ gas refill at actuals)", rng={"INR_per_split_AC": [1200, 2500]}, gst="own_rate", rate=18, tnotes="Often by third-party technician; 18%.", roles=PM)
v.ch("electrician_plumber", "Electrician / plumber / TV-mount / chandelier", "charge", "Handyman services at origin/destination.", ["electrician", "plumber", "TV mounting", "geyser", "chandelier", "RO fitting"], ["electrician", "plumber", "mount", "geyser"],
     ["calc.per_piece"], "jobs * rate", al={"hi_latn": ["bijli wala", "nal wala", "mistri"]}, gst="own_rate", rate=18, roles=PM)
v.ch("floor_charges", "Floor / no-lift carrying charges", "charge", "Extra per floor where no lift or bulky items via stairs.", ["floor charges", "staircase charges", "no lift charges", "per floor"], ["floor", "stairs", "no lift"],
     ["calc.per_unit"], "floors_above_ground * rate_per_floor (origin + destination)", al={"hi_latn": ["manzil charge", "seedhi charge", "upar chadhai"]}, rng={"INR_per_floor": [200, 1000]}, gst="follows_principal", roles=PM)
v.ch("long_carry_shuttle", "Long carry / shuttle vehicle charges", "charge", "Truck cannot reach door (narrow lanes, no-entry hours) – carrying distance or a small shuttle vehicle.",
     ["long carry", "shuttle", "shifting to small vehicle", "no entry shuttle"], ["long carry", "shuttle", "transshipment"], ["calc.flat", "calc.per_trip"], "trips * rate", gst="follows_principal", roles=PM)
v.ch("crane_hoisting", "Crane / rope hoisting charges", "charge", "Hoisting sofas/fridges via balcony using ropes or crane.", ["hoisting", "rope hoisting", "crane", "balcony lifting"], ["hoist", "rope", "crane"], ["calc.flat", "calc.per_time"],
     "per item | hours * rate", al={"hi_latn": ["rassi se upar", "crane"]}, gst="follows_principal", roles=PM)
v.ch("car_carrier", "Car transportation (car carrier / closed container)", "base_value", "Car moved on multi-car carrier (open) or single closed container; incl. loading ramp.",
     ["car transport", "car carrier", "car shifting", "vehicle transportation", "closed car carrier"], ["car transport", "car carrier", "car shifting"], ["calc.per_trip", "calc.per_distance"],
     "rate(car_segment, km, open|closed)", al={"hi_latn": ["gaadi shifting", "car bhejna"]}, rng={"INR_hatchback_1000km_open": [9000, 16000], "INR_closed_container_premium_pct": [30, 60]},
     gst="own_rate", rate=5, sac="996791", tnotes="Car carriers issuing consignment note are GTA (5% RCM/forward or 18% with ITC); to unregistered individual GTA service exempt; many bill 18% – verify.", conf="verify", roles=PM)
v.ch("bike_transport", "Two-wheeler transport", "base_value", "Bike/scooter packing and carriage.", ["bike transport", "two wheeler shifting", "bike packing"], ["bike", "two wheeler", "scooter", "activa"], ["calc.per_trip", "calc.flat"],
     "packing + carriage", al={"hi_latn": ["bike bhejna", "gaadi packing"]}, rng={"INR_1000km": [3500, 8000]}, gst="own_rate", rate=18, tnotes=CLS, conf="verify", roles=PM,
     edges=["Bikes by rail parcel (Indian Railways) is an alternative with different charges/GST."])
v.ch("transit_insurance", "Transit insurance (% of declared value)", "reimbursement", "Insurance premium for declared value of goods; 1–3% common for household goods; policy by an insurer.",
     ["transit insurance", "insurance", "goods insurance", "marine insurance", "risk coverage"], ["insurance", "transit insurance", "declared value"], ["calc.percent_of_base"], "declared_value * pct/100",
     al={"hi_latn": ["bima", "insurance"]}, rx=["(?i)(transit\\s*)?insurance\\s*@?\\s*\\d+(\\.\\d+)?\\s*%"], basis=f("declared_value"), rng={"pct_of_declared_value": [1, 3]},
     gst="follows_principal", tnotes="Insurer's premium carries 18% GST; if mover collects and remits at actuals with policy in customer's name it is a pure-agent reimbursement (no further GST); a mover's own 'insurance' (self-cover) is not insurance – it is a carrier's-risk charge taxable with the move.", conf="verify", roles=PM)
v.ch("carrier_risk_cover", "Carrier's risk / damage-protection charge (mover's own cover)", "charge", "Mover's in-house liability cover (not an insurance policy) priced as % of declared value.",
     ["carrier risk", "damage protection", "safety cover", "risk charges"], ["carrier risk", "protection", "risk cover"], ["calc.percent_of_base"], "declared_value * pct/100", rng={"pct_of_declared_value": [0.5, 3]}, gst="follows_principal", roles=PM)
v.ch("storage_household", "Storage of household goods (per month)", "charge", "Warehouse storage between move-out and move-in, per CFT/month or per container/month.",
     ["storage", "warehouse storage", "storage per month", "godown storage"], ["storage", "per month", "warehouse"], ["calc.per_volume", "calc.per_time"], "cft * rate_per_cft_month * months | container * rate",
     al={"hi_latn": ["godown mein rakhna", "storage kharcha"]}, rng={"INR_per_cft_month": [5, 15]}, gst="own_rate", rate=18, sac="996729", tnotes="Storage 18% (separate supply if not incidental to transport).", roles=PM)
v.ch("warehouse_handling", "Warehouse in/out handling", "charge", "Handling into and out of storage plus re-delivery.", ["warehouse handling", "in-out handling", "redelivery from storage"], ["handling", "in-out"], ["calc.flat"], "lump", gst="own_rate", rate=18, roles=PM)
v.ch("local_shifting_package", "Local shifting package (intra-city)", "base_value", "All-inclusive intra-city package by house size (tempo/truck + labour + basic packing).",
     ["local shifting", "local move package", "within city shifting", "house shifting package"], ["local shifting", "within city", "package"], ["calc.flat"], "package_rate(house_size, km_band)",
     al={"hi_latn": ["ghar shifting", "local shifting", "saman shifting"]}, rng={"INR_1BHK": [5000, 12000], "INR_2BHK": [8000, 20000]}, gst="own_rate", rate=18, tnotes=CLS, conf="verify", roles=PM)
v.ch("part_load_shared", "Part-load / shared truck charge", "base_value", "Shared truck for small moves priced per CFT or per item with longer transit.",
     ["part load", "shared truck", "per CFT", "groupage"], ["part load", "shared", "per cft"], ["calc.per_volume", "calc.minimum_charge"], "max(min_cft, cft) * rate_per_cft", gst="own_rate", rate=18, tnotes=CLS, conf="verify", roles=PM)
v.ch("diy_box_rental", "DIY / self-pack box & crate rental", "charge", "Customer self-packs using rented plastic crates or purchased boxes; mover only transports.",
     ["box rental", "crate rental", "self pack", "DIY packing kit"], ["DIY", "self pack", "crate rental", "box rental"], ["calc.per_piece", "calc.per_time"], "crates * days * rate | kits * price",
     gst="own_rate", rate=18, tnotes="Rental of crates 18%; sale of boxes at goods rate.", conf="verify", roles=PM)
v.ch("fragile_special_handling", "Fragile / special item handling (piano, antiques, idols, aquarium)", "charge", "Specialised packing and handling of high-value or fragile items.",
     ["fragile handling", "piano moving", "antique packing", "special handling"], ["piano", "antique", "fragile", "special handling"], ["calc.per_piece"], "items * rate", gst="follows_principal", roles=PM)
v.ch("plant_pet_relocation", "Plant / pet relocation add-on", "charge", "Plants carried with care; pets via pet-relocation partner (cages, vet certificate).", ["plants", "pet relocation", "pet transport"], ["plants", "pet", "dog", "cat"],
     ["calc.per_piece", "calc.flat"], "items * rate | package", gst="own_rate", rate=18, roles=PM)
v.ch("it_asset_packing", "IT asset / workstation packing (office moves)", "charge", "Anti-static packing of desktops, servers, monitors; labelling and seat mapping.",
     ["IT packing", "workstation packing", "server packing", "anti-static packing"], ["workstation", "IT asset", "server", "anti-static"], ["calc.per_unit"], "workstations * rate", rng={"INR_per_workstation": [250, 600]},
     gst="own_rate", rate=18, roles=PM)
v.ch("labour_manpower_day", "Labour / manpower per day", "charge", "Packers/helpers per man-day (office moves, extra labour).", ["labour charges", "manpower", "helpers", "per man day"], ["labour", "manpower", "helper", "man day"],
     ["calc.per_unit", "calc.per_time"], "men * days * rate", al={"hi_latn": ["mazdoori", "majduri", "labour", "palledar"], "mr_latn": ["hamali"], "ta_latn": ["coolie"], "kn_latn": ["coolie", "hamali"]},
     rng={"INR_per_man_day": [700, 1200]}, gst="follows_principal", roles=PM)
v.ch("crate_rental_office", "Crate rental (office moves)", "charge", "Plastic moving crates rented per crate per day.", ["crate rental", "moving crates"], ["crate rental", "crates"], ["calc.per_piece", "calc.per_time"], "crates * days * rate", rng={"INR_per_crate_day": [10, 25]}, gst="own_rate", rate=18, roles=PM)
v.ch("weekend_holiday_surcharge", "Weekend / holiday / night surcharge", "charge", "Surcharge for moves on weekends, holidays or night shifts (office moves).", ["weekend surcharge", "holiday surcharge", "night shift"], ["weekend", "holiday", "night"],
     ["calc.percent_of_line", "calc.flat"], "labour_amount * pct/100", rng={"pct": [10, 25]}, gst="follows_principal", roles=PM)
v.ch("waiting_detention", "Waiting / detention of truck", "charge", "Truck held because new house not ready, society permission delayed.", ["waiting charges", "detention", "halting"], ["waiting", "detention", "halting"],
     ["calc.per_time"], "days * rate_per_day", al={"hi_latn": ["rukai", "halting", "intezaar"]}, rng={"INR_per_day": [1500, 3500]}, gst="follows_principal", roles=PM)
v.ch("toll_permit", "Toll / state permit / entry charges", "reimbursement", "Highway toll and interstate entry costs (often included in transportation).", ["toll", "toll tax", "permit", "entry charges"], ["toll", "permit", "entry"],
     ["calc.actuals", "calc.flat"], "actuals", al={"hi_latn": ["toll tax", "naka", "chungi"]}, gst="follows_principal", tnotes="Mover's own cost – part of taxable value; only pure agent if rule 33 met.", conf="verify", roles=PM)
v.ch("society_move_fee", "Society / RWA move-in-move-out fee", "reimbursement", "Fee charged by housing society for shifting (lift use, guard), paid on customer's behalf.",
     ["society charges", "RWA fee", "move in fee", "lift charges", "NOC fee"], ["society", "RWA", "move-in", "NOC"], ["calc.actuals"], "actuals", gst="not_applicable", inval=False,
     tnotes="Society's liability; can be pure-agent reimbursement if paid on behalf and shown at actuals. Mumbai/Bengaluru societies commonly levy (verify GST on RWA charges > ₹7,500/month per member is separate).", conf="verify", roles=PM)
v.ch("survey_charge", "Survey / estimation charge", "charge", "Usually free; some charge for physical survey refundable on booking.", ["survey charge", "estimation charge", "visit charge"], ["survey", "visit charge"], ["calc.flat"], "flat", gst="own_rate", rate=18, roles=PM)
v.ch("cancellation_charge", "Cancellation / rescheduling charge", "charge", "Forfeiture of advance or fixed fee on cancellation.", ["cancellation", "rescheduling", "booking forfeit"], ["cancellation", "reschedul", "forfeit"],
     ["calc.flat", "calc.percent_of_base"], "advance retained | pct of quote", gst="own_rate", rate=18, tnotes="Forfeited advance for cancellation treated as consideration for tolerating an act – GST view evolving (CBIC 2024 circular on LD – verify).", conf="verify", roles=PM)
v.ch("debris_disposal", "Packing debris / waste disposal", "charge", "Removal of packing waste after unpacking.", ["debris removal", "waste disposal", "garbage"], ["debris", "waste", "garbage"], ["calc.flat"], "flat", gst="follows_principal", roles=PM)
v.ch("booking_advance", "Booking advance", "advance", "Advance paid at booking (10–30%).", ["advance", "booking amount", "token"], ["advance", "booking", "token"], ["calc.flat", "calc.percent_of_base"], "pct * quote",
     al={"hi_latn": ["advance", "bayana", "token"]}, gst="not_applicable", inval=False, tnotes="GST on advance for services is payable at receipt (time of supply) if mover is registered on forward charge.", conf="statutory", roles=PM)
v.ch("damage_claim_settlement", "Damage / loss claim settlement", "deduction", "Deduction or compensation for items damaged/lost; via insurer claim or mover's direct settlement.",
     ["damage claim", "claim settlement", "breakage compensation", "loss claim"], ["claim", "damage", "breakage", "missing"], ["calc.actuals"], "repair cost | depreciated value of item (per policy terms)",
     al={"hi_latn": ["nuksan", "toot-phoot", "harjana"]}, co=[f("damage_reported")], gst="not_applicable", inval=False, tnotes="Compensation, not consideration (verify); insurer settles under policy with excess/deductible.", conf="verify", roles=PM)
v.ch("gst_rcm_legend", "GST under RCM (company customer)", "tax", "Mover as GTA billing a registered company: GST 5% payable by recipient under reverse charge.",
     ["reverse charge", "RCM", "GST payable by recipient"], ["reverse charge", "RCM"], ["calc.percent_of_subtotal"], "taxable_value * 5/100 paid by recipient", gst="rcm", rate=5, inval=False, sac="996791",
     tnotes="Applies only if mover is a GTA (issues consignment note) and has not opted forward charge.", conf="statutory", roles=PM)
v.ch("gst_forward_18", "GST charged by mover (18%)", "tax", "Mover charges 18% CGST+SGST/IGST on the package (packing-service view or GTA 18% option).", ["GST @18%", "CGST 9%", "SGST 9%", "IGST 18%"], ["GST", "CGST", "SGST", "IGST"],
     ["calc.percent_of_subtotal"], "taxable_value * 18/100", gst="own_rate", rate=18, inval=False, tnotes="POS for transport of goods: registered recipient's location; unregistered → place where goods handed over (sec 12(8)).", conf="verify", roles=PM)
v.ch("tds_194c", "TDS by company customer (194C / s.393)", "tax_withholding", "Company paying a mover deducts 1%/2%.", ["TDS", "TDS 194C"], ["TDS", "194C", "393"], ["calc.percent_of_subtotal"], "value_excl_gst * (1|2)/100",
     gst="not_applicable", inval=False, tnotes="it_1961: 194C; it_2025: s.393 Table – contractor payments (verify sl. no.). Individual customers (non-business) do not deduct.", conf="verify", roles=PM)

# ---------------- compliance
v.comp("gta_status", "GTA classification of mover", "Mover issues consignment note/GR", CLS, "verify")
v.comp("ewb_household", "E-way bill exemption for household effects", "Used personal & household effects", "Listed as exempt from e-way bill in rule 138(14) annexure (verify); new goods/office assets need EWB with value.", "verify")
v.comp("insurance_intermediary", "Insurance via licensed insurer/agent", "Mover offering transit insurance", "Only IRDAI-licensed insurers issue policies; mover acting as corporate agent/POSP needs licence; else must not sell 'insurance' as its own product.", "common_practice")
v.comp("iba_approval", "IBA-approved / employer-empanelled movers", "Bank/PSU/govt employees claiming relocation", "Claims need GST invoice, consignment note, truck no., distance; entitlement by grade/CFT (verify IBA/govt norms).", "verify")
v.comp("common_carrier", "Common carrier registration", "Movers operating as common carriers", "Carriage by Road Act 2007 registration and consignment note (verify).", "verify")
v.comp("consumer_protection", "Consumer protection & fake-mover fraud", "B2C moves", "Written quote, itemised bill, GSTIN; fraudulent 'packers' holding goods hostage → consumer forum/police; verify GSTIN on portal.", "common_practice")
v.comp("msme_45_days", "MSME 45-day payment", "Udyam-registered mover billing a business", "Payment within 45 days; interest & 43B(h) (verify 2025 Act).", "statutory")

# ---------------- rules
v.rule("insurance_pct", "insurance = declared_value × pct/100 (1–3% typical); flag if > 5% or declared value missing", "warn")
v.rule("line_sum", "Σ line amounts = taxable subtotal (± ₹1)", "error")
v.rule("gst_class_consistent", "If GR/consignment note present and customer registered: GST either RCM 5% legend or forward 5%/18%; not both RCM legend and tax charged", "error")
v.rule("unregistered_individual", "Customer individual unregistered + mover is GTA → GTA service exempt (flag if 5% charged); 18% packing-service view possible – classify", "warn")
v.rule("volume_truck_fit", "total_volume ≤ truck capacity (14ft≈350–400, 17ft≈600–700, 20ft≈900–1,000, 32ft≈1,800–2,000 cft) – common practice", "info")
v.rule("pos_rule", "Registered recipient → POS = recipient state; unregistered → origin (handover) state", "error")
v.rule("advance_adjusted", "balance = total − booking_advance (advance shown with GST if registered forward-charge mover)", "warn")
v.rule("pure_agent_lines", "Society fee / insurer premium outside taxable value only if at actuals with supporting document", "warn")
v.rule("floor_charge", "floor_charges = floors_without_lift × rate_per_floor", "warn")
v.rule("gstin_valid", "Mover GSTIN valid and active (fake-mover check)", "warn")

data = {
 "id": "vert.packers_movers",
 "name": "Packers and movers – household, office and vehicle relocation",
 "sector": "services",
 "summary": "Billing for relocation of household goods, offices and vehicles: from a tempo owner with three labourers doing a local shift on a cash parchi, to registered packers issuing quotes, consignment notes and itemised bills for inter-city moves (packing, loading, transport, unloading, unpacking, dismantling, AC/electrician work, car/bike carriage, storage, transit insurance), to corporate relocation companies billing employers. Core issues: GST classification (GTA at 5%/18% vs 18% packing service; exemption when a GTA serves an unregistered individual), insurance as pure-agent vs own cover, e-way bill exemption for used household effects, employer/IBA claim documentation, TDS for corporate payers.",
 "subsegments": [
  {"id": "vert.packers_movers.local_tempo", "name": "Local tempo shifting (informal)", "notes": "Tempo/Tata Ace owner + labour, intra-city.", "billing_specifics": ["Lump sum for vehicle + per labour; packing material extra", "Floor charges; cash/UPI; no GST; kacha parchi or nothing"]},
  {"id": "vert.packers_movers.household_intercity", "name": "Household inter-city relocation", "notes": "Registered packers with own/hired trucks.", "billing_specifics": ["Quote by house size/CFT and distance; dedicated vs shared truck", "Itemised bill: packing, loading, transport, unloading, unpacking, insurance %", "GR/consignment note issued → GTA question; many charge 18%"]},
  {"id": "vert.packers_movers.corporate_relocation", "name": "Corporate / employee relocation", "notes": "Billed to employer; entitlement-based.", "billing_specifics": ["Billed to employer GSTIN → RCM 5% if GTA or 18% forward", "Entitlement caps (truck size, km, car carriage) per policy", "TDS 194C by employer"]},
  {"id": "vert.packers_movers.office_relocation", "name": "Office / commercial relocation", "notes": "Weekend moves, IT assets.", "billing_specifics": ["Per workstation/trip/man-day, crate rental, IT packing, weekend surcharge", "E-way bill needed for office assets (not household effects)"]},
  {"id": "vert.packers_movers.vehicle_carrier", "name": "Car & bike carriers", "notes": "Multi-car carriers, closed containers.", "billing_specifics": ["Per vehicle by segment & distance; open vs closed", "Vehicle condition report; insurance on IDV"]},
  {"id": "vert.packers_movers.storage", "name": "Household storage", "notes": "Short/long-term storage in warehouse.", "billing_specifics": ["Per CFT/month or per container/month; in/out handling; 18%"]},
  {"id": "vert.packers_movers.aggregator_platform", "name": "Online relocation aggregators", "notes": "App/marketplace booking with partner movers.", "billing_specifics": ["Platform fee/convenience fee 18%; partner bills customer or platform bills as principal", "Fixed-price quotes, protection plans"]},
  {"id": "vert.packers_movers.international", "name": "International relocation (household effects)", "notes": "Door-to-door with ocean/air legs.", "billing_specifics": ["Origin services + ocean/air freight + destination services; transfer of residence customs rules (baggage rules) – see ocean/air verticals"]}
 ],
 "typical_roles": ["role.service_provider", "role.transporter", "role.aggregator", "role.broker", "role.sub_contractor", "role.pure_agent"],
 "typical_channels": ["chan.b2c_retail", "chan.b2b_credit", "chan.tele_order", "chan.d2c_website", "chan.marketplace", "chan.b2g_tender"],
 "hsn_sac": [
  {"code": "996791", "description": "Goods transport agency services (mover issuing consignment note)", "gst_rate_pct": 5, "notes": "5% RCM/forward without ITC or 18% with ITC; exempt to unregistered individuals.", "confidence": "verify"},
  {"code": "996511", "description": "Road transport of goods incl. household & office furniture", "gst_rate_pct": 5, "notes": "SAC description explicitly mentions household & office furniture; rate as per GTA/non-GTA status.", "confidence": "verify"},
  {"code": "998540", "description": "Packaging services", "gst_rate_pct": 18, "notes": "Used by movers treating the package as packing service.", "confidence": "verify"},
  {"code": "996729", "description": "Other storage and warehousing", "gst_rate_pct": 18, "notes": "Household storage.", "confidence": "common_practice"},
  {"code": "996719", "description": "Other cargo handling (loading/unloading)", "gst_rate_pct": 18, "notes": "Standalone labour.", "confidence": "common_practice"},
  {"code": "997133", "description": "Accident and health / general insurance – transit (marine) insurance by insurer", "gst_rate_pct": 18, "notes": "Insurer's premium; passed through.", "confidence": "verify"},
  {"code": "998729", "description": "Maintenance/repair & installation of other goods (AC installation etc.)", "gst_rate_pct": 18, "notes": "Add-on services.", "confidence": "verify"}
 ],
 "billing_models": ["bm.package", "bm.per_trip", "bm.per_km", "bm.volume_based", "bm.per_piece", "bm.time_based", "bm.percentage_of_value", "bm.contract_rate"],
 "header_fields": v.hfields,
 "line_item_fields": v.lfields,
 "charge_elements": v.charges,
 "uses_universal_charges": ["chg.packing_material", "chg.loading", "chg.unloading", "chg.hamali_labour", "chg.insurance_transit", "chg.toll", "chg.detention", "chg.installation", "chg.service_charge", "chg.convenience_fee", "chg.platform_fee", "chg.advance_adjusted", "chg.reimbursement_pure_agent", "chg.damage_deduction", "chg.special_discount", "chg.round_off", "chg.cgst", "chg.sgst", "chg.igst", "chg.tds_income_tax"],
 "computation_order": steps(
  ("Survey & volume", "total_cft = Σ item_cft (or house-size norm); choose truck where capacity ≥ total_cft", "total_volume"),
  ("Transportation", "dedicated: truck_rate(size, distance) | shared: max(min_cft, cft) × rate_per_cft", "transport"),
  ("Packing", "lump sum or cft × rate + crates + special items", "packing"),
  ("Labour & handling", "loading + unloading + floors × rate + long carry + hoisting + unpacking", "handling"),
  ("Add-ons", "dismantle/reassemble + AC + electrician + car/bike carriage + plants/pets", "addons"),
  ("Storage", "cft × rate_per_cft_month × months + in/out handling", "storage"),
  ("Risk", "insurer premium = declared_value × pct (pure agent) | carrier-risk cover = declared_value × pct (taxable)", "risk"),
  ("Surcharges & waiting", "weekend % + waiting days × rate", "surcharges"),
  ("Taxable value", "transport + packing + handling + addons + storage + taxable risk + surcharges − discount", "taxable_value"),
  ("GST", "classification: GTA→ RCM 5% (company) / exempt (unregistered individual) / forward 5% or 18% ; non-GTA packing view → 18%; POS: registered recipient state else handover state", "gst"),
  ("Total", "taxable_value + gst + pure-agent items (insurance, society fee) ± round_off", "invoice_total"),
  ("Settlement", "balance = invoice_total − booking_advance; employer: − TDS", "balance")
 ),
 "documents": [
  {"doc": "doc.quotation", "when": "After survey – itemised estimate", "mandatory": False},
  {"doc": "doc.packing_list", "when": "Inventory list signed by customer at origin (condition remarks)", "mandatory": True},
  {"doc": "doc.consignment_note", "when": "GR/LR issued by mover for transport (GTA status)", "mandatory": False},
  {"doc": "doc.lorry_receipt", "when": "Same as GR for household moves", "mandatory": False},
  {"doc": "doc.tax_invoice", "when": "Registered mover – final bill", "mandatory": False},
  {"doc": "doc.bill_of_supply", "when": "Exempt GTA service to unregistered individual / composition mover", "mandatory": False},
  {"doc": "doc.receipt_voucher", "when": "Booking advance", "mandatory": False},
  {"doc": "doc.insurance_policy", "when": "Transit insurance certificate from insurer", "mandatory": False},
  {"doc": "doc.e_way_bill", "when": "Office/new goods > threshold (household effects exempt – verify)", "mandatory": False},
  {"doc": "doc.pod", "when": "Delivery receipt signed by customer with damage remarks", "mandatory": True},
  {"doc": "doc.insurance_claim_invoice", "when": "Claim for damage", "mandatory": False},
  {"doc": "doc.cash_receipt", "when": "Informal local moves", "mandatory": False},
  {"doc": "doc.estimate_kacha_bill", "when": "Nano tempo movers", "mandatory": False},
  {"doc": "doc.tds_certificate", "when": "Employer deducts TDS", "mandatory": False}
 ],
 "document_flows": [
  {"name": "Household inter-city move", "flow": ["doc.quotation", "doc.receipt_voucher", "doc.packing_list", "doc.consignment_note", "doc.insurance_policy", "doc.pod", "doc.tax_invoice"], "notes": "Bill often issued at loading with balance collected before unloading."},
  {"name": "Corporate relocation", "flow": ["doc.quotation", "doc.packing_list", "doc.consignment_note", "doc.pod", "doc.tax_invoice", "doc.tds_certificate"]},
  {"name": "Local tempo move", "flow": ["doc.estimate_kacha_bill", "doc.cash_receipt"]}
 ],
 "taxes": [
  {"tax": "tax.gst.rcm", "when": "GTA mover → registered company customer (not opted forward)", "notes": "5%"},
  {"tax": "tax.gst.cgst", "when": "Forward charge, intra-state POS", "notes": "2.5% or 9%"},
  {"tax": "tax.gst.sgst", "when": "Forward charge, intra-state POS", "notes": "2.5% or 9%"},
  {"tax": "tax.gst.igst", "when": "Forward charge, POS in another state (registered recipient elsewhere)", "notes": "5% or 18%"},
  {"tax": "tax.it.tds", "when": "Company/firm customers", "notes": "it_1961: 194C; it_2025: s.393 Table (verify)"}
 ],
 "compliance": v.comps,
 "scale_variations": {
  "scale.nano": "Tempo owner + labour team in a city: verbal/WhatsApp quote, lump sum for tempo and per-labour charge, packing material bought on the spot, floor charges; cash/UPI; no GST, no bill or a kacha parchi.",
  "scale.micro": "Local packers & movers office with 1–3 trucks and hired vehicles: printed quotation and GR book, itemised bill, insurance '3%' collected; GST registered (often 18% on all) or below threshold; Justdial/online leads; frequent misclassification.",
  "scale.small": "Regional mover with branches (Bengaluru–Pune–Hyderabad–Chennai corridor): survey app, consignment notes, tie-up with insurer, car carrier partners, storage godown; GST invoices; employer billing with RCM.",
  "scale.medium": "Multi-city relocation company and online aggregators: CRM quotes, video surveys, fixed-price packages, protection plans, partner network, GST forward 18%, e-invoice for B2B above threshold.",
  "scale.large": "National corporate relocation & office-move specialists: rate contracts with employers, entitlement engines, weekend IT moves, multi-GSTIN, SLA penalties.",
  "scale.enterprise_listed": "Listed logistics groups offering relocation as a segment (and international movers): consolidated billing, Ind-AS revenue on delivery, insurer master policies."
 },
 "role_variations": {
  "role.service_provider": "Mover billing the package; decides GTA vs packing-service classification.",
  "role.transporter": "Truck owner/GTA hired by the mover for the transport leg (GTA-to-GTA or exempt hire to GTA).",
  "role.aggregator": "Platform taking booking/convenience fee (18%) or acting as principal mover.",
  "role.broker": "Lead broker passing jobs to movers for commission (18%).",
  "role.sub_contractor": "Local labour/packing contractors at origin/destination.",
  "role.pure_agent": "Mover paying society fees/insurer premium on customer's behalf at actuals."
 },
 "state_variations": [
  sv("state.KA", "Bengaluru – highest relocation volumes (IT transfers); Bengaluru–Pune/Hyderabad/Chennai corridors; society move-in fees and lift booking; 'baadige', 'hamali'.", ["baadige", "hamali"]),
  sv("state.MH", "Mumbai/Pune: society NOC and move-in/out fees, restricted truck entry hours in Mumbai, mathadi workers in notified areas may demand loading; long carry common in old buildings.", ["mathadi", "society NOC"]),
  sv("state.KL", "Headload workers' union historically insisted on loading/unloading household goods ('nokkukooli' – banned, verify); movers budget union labour.", ["nokkukooli", "chumattu kooli"], "verify"),
  sv("state.DL", "Delhi/NCR: Gurugram/Noida mover clusters; no-entry hours for trucks; ECC on commercial vehicle entry.", ["ECC"]),
  sv("state.HR", "Gurugram – large number of mover offices; many fake-mover complaints (verify GSTIN).", []),
  sv("state.TS", "Hyderabad IT relocations; Gachibowli corridor.", []),
  sv("state.TN", "Chennai; coolie/union labour at some localities; Chennai–Bengaluru moves.", ["coolie"]),
  sv("state.WB", "Kolkata narrow lanes – long carry/shuttle; 'kuli' labour.", ["kuli"]),
  sv("state.GJ", "Ahmedabad/Vadodara; local tempo shifting culture.", []),
  sv("state.UP", "Noida/Lucknow; defence and govt employee transfers.", []),
  sv("state.AS", "Guwahati gateway for NE moves; ILP for NE states (AR, NL, MZ, MN) for crew; higher rates and transit times.", ["ILP"]),
  sv("state.JK", "Winter road closures; security checks; special rates; defence relocations.", []),
  sv("state.LA", "Seasonal access; very high rates.", []),
  sv("state.AN", "Moves via ship from Chennai/Kolkata – sea freight and port handling added.", []),
  sv("state.GA", "Tourism-season truck restrictions on some roads (verify).", [], "verify"),
  sv("state.HP", "Hill routes – smaller trucks, shuttle charges.", []),
  sv("state.UK", "Hill routes – smaller trucks, shuttle charges.", []),
  sv("state.CH", "Tricity moves; Chandigarh Transport Area movers.", []),
  sv("state.PB", "NRI and defence household moves; Ludhiana movers.", []),
  sv("state.RJ", "Jaipur movers; long-distance to Gujarat/Delhi.", []),
  sv("state.MP", "Bhopal/Indore govt transfers.", []),
  sv("state.AP", "Visakhapatnam/Vijayawada; navy/defence moves.", []),
  sv("state.OT", "Not applicable.", [])
 ],
 "regional_terms": [
  rt("ghar shifting / saman shifting", "hi_latn", c("local_shifting_package")), rt("bhada / gaadi bhada", "hi_latn", c("transportation")), rt("ladai / chadhai", "hi_latn", c("loading")),
  rt("utrai", "hi_latn", c("unloading")), rt("manzil charge", "hi_latn", c("floor_charges")), rt("kholna-jodna", "hi_latn", c("dismantle_reassemble")), rt("mistri", "hi_latn", c("dismantle_reassemble")),
  rt("bima", "hi_latn", c("transit_insurance")), rt("bayana / token", "hi_latn", c("booking_advance")), rt("palledar / mazdoor", "hi_latn", c("labour_manpower_day")), rt("lakdi ki peti", "hi_latn", c("wooden_crating")),
  rt("hamali", "kn_latn", c("labour_manpower_day")), rt("coolie", "ta_latn", c("labour_manpower_day")), rt("nokkukooli", "ml_latn", c("labour_manpower_day"), "not billable informal union demand"),
  rt("rukai", "hi_latn", c("waiting_detention")), rt("bilty / GR", "hi_latn", "doc.consignment_note"), rt("saman list", "hi_latn", "doc.packing_list")
 ],
 "detection_signals": {
  "strong": ["packers and movers", "household goods shifting", "packing + loading + transportation + unloading + unpacking", "transit insurance 3% of declared value", "car carrier", "1BHK/2BHK/3BHK", "dismantling & reassembly", "IBA approved"],
  "medium": ["floor charges", "bubble wrap", "wooden crating", "AC installation", "storage per month", "declared value", "GR no"],
  "weak": ["shifting", "relocation", "truck", "labour"],
  "hsn_prefixes": ["996791", "996511", "998540", "996729"],
  "units": ["unit.cubic_foot", "unit.trip", "unit.kilometre", "unit.piece", "unit.carton", "unit.month", "unit.person"],
  "regex": {
   "house_size": "(?i)\\b[1-5]\\s*-?\\s*(BHK|RK)\\b",
   "insurance_pct": "(?i)insurance\\s*@?\\s*\\d(\\.\\d+)?\\s*%",
   "truck_size": "(?i)\\b(14|17|19|20|22|24|32)\\s*(ft|feet|')\\b",
   "gr_no": "(?i)\\b(?:G\\.?R|L\\.?R|C\\.?N)\\s*(?:no\\.?)?\\s*[:\\-]?\\s*[A-Z0-9/\\-]{3,15}"
  },
  "negative": ["per MT", "TBB", "cement", "steel coils", "container freight station", "airway bill"]
 },
 "validation_rules": v.rules,
 "example_invoices": [
  {"title": "Local tempo shift – Lucknow 1BHK (informal, no GST)", "scale": "scale.nano", "state": "state.UP",
   "header": {"document": "kacha parchi / WhatsApp message", "move_type": "local_intra_city", "house_size": "1BHK", "vehicle": "Tata Ace (chhota hathi)", "origin_floor": "2nd, no lift", "gst": "none (unregistered)"},
   "lines": [
    {"charge": c("transportation"), "desc": "Tempo 12 km", "amount": 3500},
    {"charge": c("labour_manpower_day"), "desc": "3 mazdoor × ₹800", "qty": 3, "rate": 800, "amount": 2400},
    {"charge": c("packing_material_separate"), "desc": "Boxes, tape, bubble roll", "amount": 1200},
    {"charge": c("floor_charges"), "desc": "2nd floor no lift – ₹300 × 2 floors", "qty": 2, "rate": 300, "amount": 600}],
   "totals": {"total": 7700, "advance_upi": 1000, "balance_cash": 6700, "gst": 0},
   "notes": "No consignment note, unregistered; customer individual. Paid by UPI/cash."},
  {"title": "2BHK Bengaluru → Pune household move, individual customer, 18% on package + insurer pass-through", "scale": "scale.small", "state": "state.KA",
   "header": {"invoice_no": "BLR/PM/26-27/0457", "gr_no": "BLR-7721", "customer_type": "individual_unregistered (employer reimburses)", "distance_km": 840, "total_volume_cft": 650, "vehicle": "17 ft dedicated", "declared_value": 500000, "gst_payable_by": "mover_18_packing_service", "ewaybill_status": "not_required_household_effects"},
   "lines": [
    {"charge": c("transportation"), "desc": "17 ft dedicated truck 840 km (toll incl.)", "amount": 32000},
    {"charge": c("packing_labour_material"), "desc": "Packing labour + material", "amount": 14500},
    {"charge": c("loading"), "amount": 3000}, {"charge": c("unloading"), "amount": 3000},
    {"charge": c("unpacking_rearrangement"), "amount": 3500},
    {"charge": c("dismantle_reassemble"), "desc": "Bed + wardrobe + dining", "amount": 2000},
    {"charge": c("ac_uninstall_install"), "desc": "1 split AC", "amount": 1800},
    {"charge": c("car_carrier"), "desc": "Hatchback, closed carrier", "amount": 14000},
    {"charge": c("transit_insurance"), "desc": "3% × ₹5,00,000 – insurer policy in customer's name (premium ₹12,712 + GST ₹2,288)", "amount": 15000, "pure_agent": True}],
   "totals": {"taxable_value": 73800, "cgst_9": 6642, "sgst_9": 6642, "pure_agent_reimbursement": 15000, "invoice_total": 102084},
   "notes": "Unregistered customer → POS = place goods handed over (KA) → CGST+SGST. Alternative view: mover issuing GR is a GTA and service to an unregistered individual is exempt; many movers nonetheless charge 18% – classification marked verify."},
  {"title": "Corporate relocation Gurugram → Hyderabad billed to employer (GTA, RCM 5%)", "scale": "scale.medium", "state": "state.HR",
   "header": {"invoice_no": "GGN/REL/26-27/1189", "gr_no": "GGN-55102", "customer": "IT company (GSTIN 36…)", "customer_type": "company_registered", "employer_policy_ref": "Grade M2 – 3BHK, 32 ft, car", "gst_payable_by": "customer_rcm"},
   "lines": [
    {"charge": c("transportation"), "desc": "Composite move package incl. packing, loading, transport (32 ft), unloading, unpacking", "amount": 85000},
    {"charge": c("car_carrier"), "desc": "Sedan, open carrier", "amount": 16000},
    {"charge": c("waiting_detention"), "desc": "Truck held 1 day (flat not ready)", "amount": 2500}],
   "totals": {"taxable_value": 103500, "gst_on_bill": 0, "invoice_total": 103500, "rcm_igst_5pct_by_employer": 5175, "tds_194c_2pct": 2070, "net_paid": 101430},
   "notes": "Legend 'GST payable by recipient under reverse charge'. Supplier HR, registered recipient TS → POS TS → employer pays IGST ₹5,175 under RCM. Insurance arranged under employer's master policy (not on bill)."},
  {"title": "Office relocation Mumbai (intra-city), forward charge 18% – 120 workstations", "scale": "scale.large", "state": "state.MH",
   "header": {"invoice_no": "MUM/OFF/26-27/0076", "customer": "financial services firm (GSTIN 27…)", "move_type": "office_relocation", "ewaybill_status": "generated (office assets – delivery challan + EWB)", "gst_payable_by": "mover_forward_18"},
   "lines": [
    {"charge": c("transportation"), "desc": "6 trips × 20 ft × ₹9,500", "amount": 57000},
    {"charge": c("it_asset_packing"), "desc": "120 workstations × ₹350", "amount": 42000},
    {"charge": c("dismantle_reassemble"), "desc": "120 desks × ₹250", "amount": 30000},
    {"charge": c("crate_rental_office"), "desc": "300 crates × 7 days × ₹15", "amount": 31500},
    {"charge": c("labour_manpower_day"), "desc": "20 men × 2 days × ₹900", "amount": 36000},
    {"charge": c("weekend_holiday_surcharge"), "desc": "10% of labour", "amount": 3600},
    {"charge": c("carrier_risk_cover"), "desc": "0.25% × ₹80,00,000 (mover's own cover)", "amount": 20000}],
   "totals": {"taxable_value": 220100, "cgst_9": 19809, "sgst_9": 19809, "invoice_total": 259718, "tds_194c_2pct": 4402, "net_receivable": 255316},
   "notes": "Mover's own risk cover is not an insurer policy → taxable with the service. E-invoice IRN generated (mover AATO > ₹5 cr). Mathadi labour at building may be required in some Mumbai areas."}
 ],
 "edge_cases": [
  "Mover issues a GR but bills 18% 'packing & moving' – if it is a GTA, 18% forward is valid only with Annexure V option; otherwise 5% RCM (company) or exempt (individual).",
  "Individual customer reimbursed by employer: invoice in employee's name → unregistered recipient; employer cannot claim ITC; employer RCM does not apply.",
  "'Insurance 3%' collected by a mover with no insurer policy is not insurance – it is a carrier-risk charge and taxable; claims depend on mover's goodwill.",
  "Used household effects exempt from e-way bill, but new appliances bought for the move (with invoice) or office goods need e-way bill (verify).",
  "Car carriage: separate GR per vehicle; vehicle documents (RC, insurance) travel; GST on car carriage follows GTA rules.",
  "Fake movers (no GSTIN or someone else's GSTIN) inflate charges at destination and hold goods – validate GSTIN and address before payment.",
  "Society move-in fees collected by mover and passed at actuals – pure agent; if bundled in 'handling' they become taxable.",
  "Storage between moves billed monthly – 18% storage even if transport leg is RCM/exempt (separate supply when contracted separately).",
  "International household moves: export/import of personal effects under baggage/transfer of residence rules; origin services in India taxable, ocean/air freight treatment differs – see ocean/air verticals.",
  "Damage claim settled by reducing bill vs paying compensation – reduce taxable value only if it is a price reduction agreed before/at invoicing (credit note).",
  "Cancellation charges / forfeited advance – GST treatment debated (consideration for tolerating an act); mark verify.",
  "Defence/govt transfers often reimbursed per km per CFT entitlement; bills must show truck no., distance, CFT – mismatch leads to claim rejection."
 ],
 "related_verticals": ["vert.road_transport_gta", "vert.warehousing_cold_storage_3pl", "vert.ocean_shipping_freight_forwarding", "vert.air_freight_cargo", "vert.rail_freight_multimodal", "vert.repair_maintenance_amc", "vert.financial_services_nbfc"],
 "sources_to_verify": [
  "CBIC Notifications 11/2017-CTR (GTA rates incl. GST 2.0 changes), 12/2017-CTR (GTA to unregistered persons exemption) and 13/2017-CTR (RCM)",
  "AAR rulings on classification of packers & movers services (GTA vs packing services) – conflicting",
  "Rule 138(14) CGST Rules annexure – e-way bill exemption for used personal and household effects",
  "Rule 33 CGST Rules – pure agent conditions for insurance/society fees",
  "IGST Act sec 12(8) – place of supply for transport of goods",
  "IBA / government (GFR/TA rules) norms on transfer TA – truck size/CFT/km entitlements",
  "Income-tax Act 2025 section 393 table – contractor payments",
  "CBIC 2024 circular on liquidated damages/cancellation charges"
 ]
}

ver = write("packers_movers", data)
print("\n".join(ver))
