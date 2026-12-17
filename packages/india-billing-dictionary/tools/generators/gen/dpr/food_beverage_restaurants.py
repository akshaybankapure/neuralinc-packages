from dprlib import *
V = "food_beverage_restaurants"
def F(k): return f"fld.{V}.{k}"
def C(k): return f"chg.{V}.{k}"
def c(key, name, kind, desc, aliases, kw, methods, formula, gst, in_tv=True, **kw2):
    return ch(V, key, name, kind, desc, aliases, kw, methods, formula, gst, in_tv, **kw2)
def f(key, name, t, aliases=None, **kw2):
    return fd(V, key, name, t, aliases, **kw2)

SUB = [
 {"id": f"vert.{V}.standalone_restaurant", "name": "Standalone restaurant / café / bar-restaurant (dine-in, takeaway, delivery)",
  "notes": "Restaurant service (SAC 9963) at 5% without ITC, unless inside 'specified premises' (hotel where any unit's value of supply > ₹7,500/day, or hotel opts) → 18% with ITC.",
  "billing_specifics": ["KOT (kitchen order ticket) per course → consolidated bill at settlement", "Header: table no., covers/pax, captain/steward, server, bill time", "Lines: item, portion (half/full), qty, rate, amount; NC (no-charge) KOTs for complimentary", "Service charge only if voluntary (CCPA guidelines 2022); GST 5% on food + any service charge", "Liquor on separate bill under state VAT (outside GST)", "FSSAI licence no. on bill; GSTIN; SAC 9963/996331"]},
 {"id": f"vert.{V}.qsr_chain", "name": "QSR / casual-dining chains and franchises",
  "notes": "POS-driven (Petpooja, Posist, Rista, Restroworks), combo pricing, loyalty, coupon codes, tax-inclusive menu prices back-calculated.",
  "billing_specifics": ["MRP-style tax-inclusive pricing; taxable = price/1.05", "Combo/meal deals, BOGO, app coupons", "Dynamic B2C QR on invoice if AATO > ₹500 cr", "Franchise royalty (18%) is B2B between franchisee and franchisor — never on customer bill"]},
 {"id": f"vert.{V}.cloud_kitchen_aggregator", "name": "Cloud kitchens & aggregator (Swiggy/Zomato/ONDC) orders",
  "notes": "For restaurant services supplied through an e-commerce operator, the ECO pays GST under sec 9(5); the restaurant does not charge GST on those orders but files them as ECO supplies. ECO invoices restaurant for commission/ads/PG at 18%.",
  "billing_specifics": ["Customer invoice issued by ECO on behalf of restaurant with restaurant GSTIN/FSSAI", "Packaging/container charges part of restaurant supply", "Weekly payout statement: order value − commission − PG fee − ads − GST on fees − TDS 194O (0.1%) ± adjustments", "No GST TCS (sec 52) on 9(5) supplies"]},
 {"id": f"vert.{V}.dhaba_nano_eatery", "name": "Dhaba, roadside eatery, mess, tiffin centre, pice hotel, chai/juice stall",
  "notes": "Mostly below registration threshold; hand-written chitthi/parchi or verbal bill; per-plate/thali pricing; truck drivers on khata.",
  "billing_specifics": ["Chitthi with item tally (e.g. 'roti 8, dal 1, sabzi 1, chai 3'), total only", "Half/full plate pricing; unlimited thali", "Monthly mess/tiffin subscription (per meal × days − absent days)", "No GST, no FSSAI number often; UPI QR payment"]},
 {"id": f"vert.{V}.sweet_shop_bakery", "name": "Sweet shops (mithai/namkeen), bakeries, farsan, ice-cream parlours",
  "notes": "Mostly goods by weight (per kg) at 5% (sweets, namkeen, cakes, ice cream after GST 2.0); bread/roti/khakhra 0%; if seating and served, restaurant service at 5%.",
  "billing_specifics": ["Per-kg rate × net weight (box tare excluded under Legal Metrology)", "Box/packing charged separately or included", "Best-before date for loose sweets on tray display (FSSAI direction 2020)", "Festival gift-box orders (Diwali) — B2B corporate invoices"]},
 {"id": f"vert.{V}.catering_events", "name": "Outdoor/indoor catering — weddings, events, corporate",
  "notes": "Per-plate pricing with guaranteed minimum pax; staff, live counters, crockery, transport; advances 25–50%.",
  "billing_specifics": ["Quotation → booking with advance → final bill on actual plates (≥ guaranteed)", "Composite supply of outdoor catering: 5% no ITC; 18% with ITC if at specified premises (verify)", "TDS 194C when payer is company/firm"]},
 {"id": f"vert.{V}.canteen_institutional", "name": "Industrial/office canteens, school/college messes, hospital & railway catering",
  "notes": "Contract canteen operator bills employer monthly (meals × rate), employer may recover from employees; supply to educational institutions up to higher secondary exempt.",
  "billing_specifics": ["Monthly invoice: meal counts by type (breakfast/lunch/dinner/tea) × rate", "Employer subsidy vs employee recovery split", "Meal vouchers (Pluxee/Sodexo, Zeta) as payment mode", "Canteen services 5% (verify); ITC blocked for employer except where statutorily obligated (Factories Act canteen)"]},
 {"id": f"vert.{V}.food_court_cinema_airport", "name": "Food courts, cinema F&B, airport/railway outlets",
  "notes": "Prepaid card food courts; cinema F&B independent of ticket at restaurant rate; airports sell packaged goods sometimes above MRP via service model.",
  "billing_specifics": ["Food court card recharge (deposit) vs consumption", "Cinema F&B bundled with ticket — composite supply at ticket rate (verify)", "Railway/IRCTC menu price lists fixed"]},
]

HSN = [
 {"code": "SAC 996331", "description": "Restaurant, café, eating facility services incl. takeaway and door delivery (not in specified premises)", "gst_rate_pct": 5, "notes": "No ITC. Composition restaurants: 5% (2.5+2.5) on turnover, bill of supply.", "confidence": "statutory"},
 {"code": "SAC 996332", "description": "Restaurant services in hotels/specified premises (any unit value of supply > ₹7,500/day in preceding FY, or declared)", "gst_rate_pct": 18, "notes": "With ITC. 'Specified premises' test from 1 Apr 2025 uses preceding-FY value of supply / declaration (verify mechanics).", "confidence": "verify"},
 {"code": "SAC 996333", "description": "Canteen services", "gst_rate_pct": 5, "notes": "Supply to educational institutions (pre-school to higher secondary) exempt.", "confidence": "verify"},
 {"code": "SAC 996334", "description": "Outdoor/event catering (marriage halls, exhibitions, functions)", "gst_rate_pct": 5, "notes": "5% no ITC; 18% with ITC when at specified premises (verify).", "confidence": "verify"},
 {"code": "SAC 996335/996336", "description": "Catering in trains/flights; supply to transport operators", "gst_rate_pct": 5, "notes": "", "confidence": "verify"},
 {"code": "SAC 996337", "description": "Other contract food services (corporate cafeterias)", "gst_rate_pct": 5, "notes": "", "confidence": "verify"},
 {"code": "2106 90", "description": "Indian sweets (mithai), namkeen, bhujia, mixtures (sold as goods)", "gst_rate_pct": 5, "notes": "Namkeen moved 12%→5% under GST 2.0.", "confidence": "statutory"},
 {"code": "1905 90 10", "description": "Bread (not pizza bread exceptions)", "gst_rate_pct": 0, "notes": "Exempt.", "confidence": "statutory"},
 {"code": "1905 / 2106", "description": "Roti, chapati, paratha, parotta, khakhra, pizza bread", "gst_rate_pct": 0, "notes": "Made 0% under GST 2.0 (verify list for paratha/parotta).", "confidence": "verify"},
 {"code": "1905 90", "description": "Cakes, pastries, biscuits, rusks", "gst_rate_pct": 5, "notes": "Reduced to 5% under GST 2.0.", "confidence": "verify"},
 {"code": "1806", "description": "Chocolates, cocoa products", "gst_rate_pct": 5, "notes": "18%→5% under GST 2.0.", "confidence": "statutory"},
 {"code": "2105", "description": "Ice cream", "gst_rate_pct": 5, "notes": "18%→5% under GST 2.0; ice-cream parlours selling pre-made ice cream = supply of goods, not restaurant service (CBIC circular 2021 — verify number).", "confidence": "verify"},
 {"code": "2202 10", "description": "Aerated/sugar-added waters (cola, soda with sugar), caffeinated beverages", "gst_rate_pct": 40, "notes": "Demerit rate from 22 Sep 2025; earlier 28% + 12% cess.", "confidence": "statutory"},
 {"code": "2202 99", "description": "Non-aerated beverages, fruit drinks, plant-based milk drinks", "gst_rate_pct": 5, "notes": "Verify rate per beverage type (fruit-pulp drinks 5%).", "confidence": "verify"},
 {"code": "2201", "description": "Packaged drinking water", "gst_rate_pct": 5, "notes": "18%→5% under GST 2.0 (verify).", "confidence": "verify"},
 {"code": "0902 / 0901 / 2101", "description": "Tea, coffee (packaged), instant coffee", "gst_rate_pct": 5, "notes": "Instant coffee/extracts 18%→5% under GST 2.0 (verify).", "confidence": "verify"},
 {"code": "2208 / 2203 / 2204", "description": "Alcoholic liquor for human consumption (beer, wine, spirits)", "gst_rate_pct": 0, "notes": "Outside GST — state excise + state VAT/sales tax; bill separately.", "confidence": "statutory"},
]

HDR = [
 f("bill_no", "Bill / invoice number", "code", {"en": ["bill no", "inv no", "receipt no", "B.No"], "hi_latn": ["bill sankhya"]}, required=True, validation="≤16 chars, unique per FY (if registered)"),
 f("kot_no", "KOT number(s)", "code", {"en": ["KOT", "K.O.T.", "order no", "token no", "BOT"], "hi_latn": ["order parchi"], "ta_latn": ["token"]}, validation="BOT = bar order ticket (liquor)"),
 f("table_no", "Table number", "code", {"en": ["table", "tbl", "T-", "table no"], "hi_latn": ["mez", "table"], "ta_latn": ["mesai"], "bn_latn": ["table"]}),
 f("covers", "Covers / pax", "quantity", {"en": ["covers", "pax", "guests", "persons", "PAX"], "hi_latn": ["vyakti", "log"]}, unit="unit.cover"),
 f("steward", "Captain / steward / server", "string", {"en": ["captain", "steward", "server", "waiter", "cashier"], "hi_latn": ["waiter", "baira", "bearer"]}),
 f("order_type", "Order type", "enum", {"en": ["dine in", "takeaway", "parcel", "delivery", "online order"], "hi_latn": ["parcel", "packing"], "ta_latn": ["parcel"]}, enum=["dine_in", "takeaway", "own_delivery", "aggregator", "room_service", "catering"], required=True),
 f("aggregator_name", "Aggregator / ECO", "enum", {"en": ["Swiggy", "Zomato", "ONDC", "Magicpin", "EatSure"]}, enum=["Swiggy", "Zomato", "ONDC", "Magicpin", "other"]),
 f("aggregator_order_id", "Aggregator order ID", "code", {"en": ["order ID", "Zomato order", "Swiggy order no"]}),
 f("fssai_no", "FSSAI licence / registration no.", "code", {"en": ["FSSAI", "FSSAI Lic", "FSSAI No", "Food Lic"]}, required=True, validation="14 digits; mandatory on bills from 1 Oct 2021 (FSSAI direction — verify)"),
 f("gstin", "Restaurant GSTIN", "code", {"en": ["GSTIN", "GST No"]}),
 f("outlet_code", "Outlet / store code", "code", {"en": ["store", "outlet", "branch"]}),
 f("specified_premises", "Specified premises flag (hotel > ₹7,500)", "boolean", {"en": ["hotel restaurant", "specified premises"]}, validation="true → 18% with ITC"),
 f("composition_flag", "Composition taxpayer legend", "boolean", {"en": ["composition taxable person", "not eligible to collect tax"]}, validation="bill of supply, no GST shown"),
 f("event_date_venue", "Event date and venue (catering)", "string", {"en": ["function date", "venue", "event"], "hi_latn": ["karyakram", "shaadi", "vivah sthal"]}),
 f("guaranteed_pax", "Guaranteed / minimum plates", "quantity", {"en": ["guaranteed pax", "minimum plates", "MG"], "hi_latn": ["kam se kam plate"]}, unit="unit.cover"),
 f("room_no", "Room number (charge to room)", "code", {"en": ["room no", "room charge", "post to room"]}),
 f("customer_gstin", "Customer GSTIN (B2B / corporate)", "code", {"en": ["customer GSTIN", "company GST"]}),
 f("bill_time", "Bill date & time", "date", {"en": ["date", "time", "dt"]}, required=True),
]

LINE = [
 f("item_name", "Menu item", "string", {"en": ["item", "particulars", "description", "dish"], "hi_latn": ["vivran", "saman"], "ta_latn": ["porul"], "te_latn": ["vivaram"]}, required=True),
 f("item_code", "Item / PLU code", "code", {"en": ["code", "PLU", "SKU"]}),
 f("qty", "Quantity", "quantity", {"en": ["qty", "nos", "Q"], "hi_latn": ["matra", "nag"]}, unit="unit.piece", required=True),
 f("portion", "Portion size", "enum", {"en": ["half", "full", "quarter", "regular", "large", "plate"], "hi_latn": ["half", "full", "aadha", "poora", "quarter"], "pa_latn": ["adhi", "poori"], "ta_latn": ["arai", "muzhu"]}, enum=["quarter", "half", "full", "single", "double", "regular", "medium", "large"]),
 f("unit_price", "Rate", "money", {"en": ["rate", "price", "MRP", "unit price"], "hi_latn": ["dam", "rate", "keemat"], "bn_latn": ["dam"], "ta_latn": ["vilai"]}, required=True),
 f("amount", "Amount", "money", {"en": ["amount", "amt", "value", "total"]}, required=True, validation="qty × rate (±₹0.01)"),
 f("veg_flag", "Veg / non-veg / egg", "enum", {"en": ["veg", "non-veg", "egg", "jain"], "hi_latn": ["shakahari", "mansahari"]}, enum=["veg", "non_veg", "egg", "jain", "vegan"]),
 f("category", "Item category", "enum", {"en": ["food", "beverage", "bar", "dessert", "tobacco"]}, enum=["food", "non_alc_beverage", "aerated_mrp", "liquor", "dessert", "packaged_goods", "merchandise"], validation="liquor → VAT bill; aerated MRP sealed → goods 40% if sold separately"),
 f("modifiers", "Add-ons / modifiers", "string", {"en": ["add on", "extra cheese", "extra butter", "less spicy", "toppings"], "hi_latn": ["extra makkhan", "tadka"]}),
 f("course", "Course", "enum", {"en": ["starter", "main course", "dessert", "soup"]}, enum=["soup", "starter", "main", "bread", "rice", "dessert", "beverage"]),
 f("kot_ref", "KOT reference on line", "code", {"en": ["KOT no", "order ref"]}),
 f("nc_flag", "No-charge / complimentary", "boolean", {"en": ["NC", "comp", "complimentary", "on house", "FOC"], "hi_latn": ["muft"]}),
 f("line_discount", "Line discount", "money", {"en": ["disc", "discount", "offer"]}),
 f("gst_rate", "GST rate", "percent", {"en": ["GST%", "tax%", "CGST 2.5%", "SGST 2.5%"]}, enum=["0", "5", "18", "40"]),
 f("sac_hsn", "SAC / HSN", "code", {"en": ["SAC", "HSN", "996331"]}),
 f("tax_type", "Tax regime of line", "enum", {"en": ["GST", "VAT"]}, enum=["gst", "vat_liquor", "exempt", "non_taxable"]),
 f("net_weight_kg", "Net weight (sweets, namkeen)", "quantity", {"en": ["net wt", "kg", "gm", "weight"], "hi_latn": ["vajan", "wazan", "tol"], "gu_latn": ["vajan"], "mr_latn": ["vajan"], "bn_latn": ["ojon"], "ta_latn": ["edai"], "te_latn": ["baruvu"], "kn_latn": ["tooka"]}, unit="unit.kilogram", validation="must exclude box/tray tare (Legal Metrology)"),
 f("box_tare_g", "Box / tray tare weight", "quantity", {"en": ["box wt", "tare", "dabba"], "hi_latn": ["dabba", "dibba"]}, unit="unit.gram"),
 f("plates", "Plates (catering/thali)", "quantity", {"en": ["plates", "pax", "thali"], "hi_latn": ["plate", "thali"], "ta_latn": ["ilai", "saapadu"]}, unit="unit.cover"),
 f("per_plate_rate", "Rate per plate", "money", {"en": ["per plate", "per head", "per cover", "per pax"], "hi_latn": ["prati plate"]}),
 f("peg_ml", "Peg / pour size (liquor)", "quantity", {"en": ["30 ml", "60 ml", "peg", "small", "large", "pint", "pitcher"], "hi_latn": ["peg", "patiala"]}, unit="unit.millilitre", enum=["30", "60", "90", "180", "330", "500", "650", "750"]),
 f("bottle_mrp", "Printed MRP (sealed bottle/can)", "money", {"en": ["MRP", "bottle price"]}, validation="above-MRP sale allowed when served on premises (SC 2018 FHRAI ruling — verify)"),
 f("served_time", "Served / KOT time", "date", {"en": ["time", "KOT time"]}),
 f("hsn_goods", "HSN of goods (sweets/bakery)", "code", {"en": ["HSN"]}),
 f("taxable_value", "Taxable value of line", "money", {"en": ["taxable", "value before tax", "net"]}),
]

REST_ROLES = ["role.retailer", "role.service_provider", "role.franchisee"]
CH = [
 c("food_value", "Food & non-alcoholic beverage value (menu items)", "base_value", "Σ qty × menu rate for food/non-alcoholic items; core consideration for restaurant service.",
   {"en": ["food", "sub total", "subtotal", "item total", "food amount", "F&B"], "hi": ["भोजन", "खाना"], "hi_latn": ["khana", "bhojan", "nashta", "thali"], "pa_latn": ["khana", "parshada"], "gu_latn": ["jaman", "nasto", "thali"], "mr_latn": ["jevan", "nashta"], "ta_latn": ["saapadu", "unavu", "meals", "tiffin"], "te_latn": ["bhojanam", "tiffin", "meals", "bhojanalu"], "kn_latn": ["oota", "tindi"], "ml_latn": ["oonu", "bhakshanam", "meals"], "bn_latn": ["khabar", "bhaat", "thali"]},
   ["subtotal", "food", "sub total", "item total"], ["calc.per_unit", "calc.per_piece"], "Σ qty × rate − line discounts", "follows_principal", True,
   regex=["(?i)sub\\s*-?\\s*total", "(?i)food\\s*(amt|amount|total)"], co=[F("kot_no"), F("table_no"), F("covers")], hsn="996331", rate=5, itc="not_available",
   tnotes="Restaurant service 5% w/o ITC; 18% with ITC in specified premises.", conf="statutory", roles=REST_ROLES, ledger="Sales — Food", side="cr"),
 c("thali_buffet_per_cover", "Thali / buffet / unlimited meals per cover", "base_value", "Fixed price per person/plate (unlimited meals, buffet, thali).",
   {"en": ["buffet", "thali", "unlimited meals", "per cover", "per head"], "hi_latn": ["thali", "bhojan thali"], "gu_latn": ["gujarati thali"], "ta_latn": ["full meals", "ilai saapadu", "unlimited meals"], "te_latn": ["full meals", "bhojanam"], "kn_latn": ["oota", "full meals"], "bn_latn": ["thali", "pice hotel"]},
   ["buffet", "thali", "unlimited", "per head"], ["calc.per_unit"], "covers × rate_per_cover (child rate separate)", "follows_principal", True, basis=F("covers"), rate=5, hsn="996331", conf="common_practice"),
 c("beverage_value", "Non-alcoholic beverages (tea, coffee, juice, mocktail)", "base_value", "Prepared beverages served — part of restaurant service at the same rate.",
   {"en": ["beverages", "tea", "coffee", "juice", "mocktail", "shake", "lassi"], "hi_latn": ["chai", "chay", "coffee", "nimbu pani", "lassi", "shikanji"], "ta_latn": ["tea", "kaapi", "filter kaapi"], "te_latn": ["tea", "coffee", "chai"], "kn_latn": ["coffee", "kaapi", "by two"], "bn_latn": ["cha", "lebu cha"], "gu_latn": ["chaa", "cha"], "mr_latn": ["chaha", "cutting"], "ml_latn": ["chaya", "kaapi"], "pa_latn": ["chaah", "lassi"]},
   ["tea", "coffee", "chai", "juice", "mocktail"], ["calc.per_unit"], "qty × rate", "follows_principal", True, rate=5, conf="statutory"),
 c("aerated_mrp_goods", "Sealed aerated drinks / packaged goods sold at MRP", "base_value", "Sealed cans/bottles (cola, energy drinks), packaged water, chips sold over counter. If sold as separate goods: own HSN rate (aerated 40%, water 5%); if served as part of meal: restaurant service rate (AAR views differ).",
   {"en": ["soft drink", "cold drink", "coke", "pepsi", "mineral water", "bisleri", "can", "MRP"], "hi_latn": ["thanda", "cold drink", "botal", "pani ki botal"], "ta_latn": ["cool drinks"], "te_latn": ["cool drink"], "kn_latn": ["cool drinks"], "bn_latn": ["thanda"]},
   ["cold drink", "soft drink", "mineral water", "MRP"], ["calc.per_unit", "calc.back_calculated_from_mrp"], "qty × MRP (tax-inclusive) → taxable = MRP / (1 + rate)", "own_rate", True, rate=40, hsn="2202 10",
   tnotes="Composite vs mixed supply question; many POS tax at restaurant 5% when served at table — risk area (verify).", conf="verify"),
 c("packing_charges", "Packing / parcel / container charges", "charge", "Containers, bags, cutlery charged for takeaway or delivery; part of composite restaurant supply.",
   {"en": ["packing", "packaging", "parcel charges", "container charges", "takeaway charges"], "hi_latn": ["packing", "parcel kharcha", "dabba"], "ta_latn": ["parcel charge", "packing"], "te_latn": ["parcel"], "kn_latn": ["parcel"], "bn_latn": ["packing"], "mr_latn": ["parcel"], "gu_latn": ["parcel"]},
   ["packing", "parcel", "container"], ["calc.per_piece", "calc.flat"], "containers × rate or flat per order", "follows_principal", True, rng={"INR_per_order": [10, 60]}, rate=5,
   tnotes="Same rate as restaurant service; CCPA/consumer forums have penalised charging for carry bags without disclosure.", conf="common_practice"),
 c("service_charge_voluntary", "Service charge (voluntary)", "charge", "Percentage added to bill for service. CCPA guidelines (4 Jul 2022) bar levying it automatically or by default or under another name; customer may refuse. Delhi HC upheld the guidelines (2025 — verify appeal status). If collected, part of taxable value.",
   {"en": ["service charge", "S.C.", "SC", "service chg", "staff welfare", "service fee"], "hi_latn": ["seva shulk", "service charge"], "ta_latn": ["service charge"], "bn_latn": ["service charge"]},
   ["service charge", "S.C."], ["calc.percent_of_subtotal"], "food_subtotal × sc_pct (commonly 5–10%)", "follows_principal", True,
   regex=["(?i)\\bs\\.?\\s*c\\.?\\s*@?\\s*\\d+(\\.\\d+)?\\s*%", "(?i)service\\s*ch(ar)?ge?s?"], rng={"pct": [5, 10]}, rate=5,
   tnotes="Taxable at the restaurant rate when charged (forms part of value under sec 15).", conf="verify", printed=["Service charge @5%", "S.C. (optional)", "staff contribution"],
   edge=["Renamed charges like 'staff welfare fund' are covered by the CCPA ban.", "Customer may request removal; bill reprinted without it — detect two bills for same KOT."]),
 c("tips_gratuity", "Tips (voluntary, to staff)", "payment", "Tip added on card/UPI slip or POS tip line; passed to staff.",
   {"en": ["tip", "tips", "gratuity", "TIP"], "hi_latn": ["baksheesh", "inam", "tip"], "ur_latn": ["bakhshish"], "ta_latn": ["tip"], "bn_latn": ["bakshish"]},
   ["tip", "tips", "gratuity"], ["calc.flat", "calc.percent_of_subtotal"], "customer-entered amount", "outside_scope", False,
   tnotes="Voluntary tips passed wholly to staff generally not consideration for supply (verify); if retained by restaurant, taxable.", conf="verify"),
 c("cover_charge_entry", "Cover charge / entry fee (redeemable against F&B)", "charge", "Club/lounge entry fee adjustable against consumption; non-redeemable portion is entry/admission.",
   {"en": ["cover charge", "entry", "stag entry", "couple entry"], "hi_latn": ["entry"]}, ["cover charge", "entry", "stag"], ["calc.per_unit"], "persons × cover_charge; adjust redeemable part against F&B", "own_rate", True,
   tnotes="Redeemable cover = advance for restaurant service; non-redeemable entry to club/event may be 18% and attract local entertainment tax (verify).", conf="verify"),
 c("minimum_billing", "Minimum billing / minimum guarantee shortfall", "charge", "Private dining/party bookings with minimum spend; shortfall billed.",
   {"en": ["minimum billing", "minimum spend", "MG shortfall", "minimum guarantee"]}, ["minimum billing", "minimum spend"], ["calc.minimum_charge"], "max(0, minimum − actual_consumption)", "follows_principal", True, rate=5),
 c("delivery_charge_own", "Delivery charge (own delivery)", "charge", "Restaurant's own delivery boys; composite with restaurant supply.",
   {"en": ["delivery", "delivery charges", "home delivery"], "hi_latn": ["delivery", "ghar pahunch"], "ta_latn": ["delivery"]}, ["delivery charge", "home delivery"], ["calc.flat", "calc.per_distance"], "flat or slab by distance", "follows_principal", True, rate=5),
 c("corkage", "Corkage charge", "charge", "Charge for serving customer's own wine/liquor (where permitted).",
   {"en": ["corkage", "BYOB charge", "glass charge"]}, ["corkage", "BYOB"], ["calc.per_unit"], "bottles × corkage", "follows_principal", True,
   tnotes="Service (not liquor sale) → GST at restaurant rate (verify); state excise may prohibit BYOB in licensed bars.", conf="verify"),
 c("cake_cutting_fee", "Cake cutting / outside food fee", "charge", "Fee for cutting cake brought by customer, or for outside food.",
   {"en": ["cake cutting", "outside cake", "plating charge"]}, ["cake cutting"], ["calc.flat"], "flat per cake", "follows_principal", True, rate=5),
 c("live_counter", "Live counter / special counter (catering)", "charge", "Chaat, jalebi, dosa, pasta live stations with chef, per counter or per plate add-on.",
   {"en": ["live counter", "live station", "chaat counter"], "hi_latn": ["live counter", "chaat counter", "jalebi counter"]}, ["live counter", "live station"], ["calc.flat", "calc.per_unit"], "counters × rate or plates × add-on", "follows_principal", True, rate=5),
 c("per_plate_catering", "Catering per plate value", "base_value", "Plates served × per-plate rate; billed on max(actual, guaranteed).",
   {"en": ["per plate", "plates", "catering charges", "pax"], "hi_latn": ["plate rate", "prati plate", "bhoj"], "gu_latn": ["jamanvar", "plate"], "mr_latn": ["pangat", "plate"], "ta_latn": ["kalyana saapadu", "ilai"], "te_latn": ["vindu", "plate"], "kn_latn": ["oota plate"], "bn_latn": ["plate", "bhoj"], "pa_latn": ["plate"]},
   ["per plate", "plates", "catering", "guaranteed"], ["calc.per_unit", "calc.minimum_charge"], "max(actual_plates, guaranteed_pax) × per_plate_rate", "follows_principal", True, basis=F("plates"), rng={"INR_per_plate": [250, 3500]},
   rate=5, hsn="996334", itc="not_available", tnotes="Outdoor catering 5% no ITC; 18% with ITC at specified premises (verify).", conf="verify", roles=["role.service_provider", "role.contractor"]),
 c("extra_plates", "Extra plates over guarantee", "charge", "Plates beyond guaranteed number at same or reduced rate.",
   {"en": ["extra plates", "additional pax"], "hi_latn": ["extra plate", "upar ki plate"]}, ["extra plates"], ["calc.per_unit"], "(actual − guaranteed) × rate_extra", "follows_principal", True, rate=5),
 c("service_staff_charges", "Service staff / waiter charges (catering)", "charge", "Waiters, helpers, chefs supplied for event at per-person rate.",
   {"en": ["service staff", "waiters", "boys charge", "labour"], "hi_latn": ["waiter", "ladke", "majdoor", "halwai"], "gu_latn": ["maharaj", "piraswa wala"], "mr_latn": ["vadhpi"], "ta_latn": ["parimaaruvor"]},
   ["service staff", "waiters", "halwai"], ["calc.per_unit"], "staff × rate_per_staff", "follows_principal", True, rng={"INR_per_person": [500, 1500]}, rate=5),
 c("crockery_rental", "Crockery / cutlery / buffet set-up rental", "charge", "Silverware, chafing dishes, tables, counters rented with catering.",
   {"en": ["crockery", "cutlery", "chafing dish", "buffet setup"], "hi_latn": ["bartan", "crockery"], "ta_latn": ["paathiram"]}, ["crockery", "cutlery"], ["calc.flat", "calc.per_unit"], "flat or per plate", "follows_principal", True, rate=5),
 c("fuel_gas_charge", "Fuel / gas / bhatti charges", "charge", "LPG cylinders, coal for tandoor/bhatti at event.",
   {"en": ["gas", "fuel", "cylinder"], "hi_latn": ["bhatti", "gas", "koyla", "lakdi"]}, ["gas charges", "bhatti"], ["calc.actuals", "calc.flat"], "cylinders × rate", "follows_principal", True, rate=5),
 c("transport_catering", "Transport / vehicle (catering)", "charge", "Food and equipment transport to venue.",
   {"en": ["transport", "vehicle", "tempo"], "hi_latn": ["gaadi bhada", "tempo"]}, ["transport", "tempo"], ["calc.flat", "calc.per_distance"], "flat or per km", "follows_principal", True, rate=5),
 c("catering_advance", "Booking advance (catering/party)", "advance", "Advance on booking, adjusted in final bill; GST payable on advance for services at receipt.",
   {"en": ["advance", "booking amount", "token"], "hi_latn": ["advance", "bayana", "peshgi"], "gu_latn": ["upad", "bano"], "ta_latn": ["munpanam"]}, ["advance", "booking"], ["calc.flat", "calc.percent_of_base"], "commonly 25–50% of estimate", "follows_principal", False, conf="statutory"),
 c("cancellation_forfeit", "Cancellation / advance forfeiture", "charge", "Retained advance on cancellation of booking/party.",
   {"en": ["cancellation", "forfeited", "retention"]}, ["cancellation", "forfeit"], ["calc.percent_of_base", "calc.flat"], "per policy", "own_rate", True, rate=18,
   tnotes="Forfeiture for cancellation treated as consideration for tolerating an act; CBIC liquidated-damages circular (2024) clarified many forfeitures are not taxable — verify.", conf="verify"),
 c("breakage_damage", "Breakage / damage charge", "charge", "Glassware/crockery broken by guest.",
   {"en": ["breakage", "damage"], "hi_latn": ["toot phoot"]}, ["breakage", "damage"], ["calc.actuals"], "actual cost", "own_rate", True, rate=18, conf="verify"),
 c("valet_parking", "Valet parking", "charge", "Valet service fee (often separate service by agency).",
   {"en": ["valet", "parking"]}, ["valet", "parking"], ["calc.flat"], "flat", "own_rate", True, rate=18, conf="verify"),
 # discounts
 c("happy_hour_discount", "Happy hours / combo / BOGO discount", "discount", "Time-bound price cuts, 1+1 offers, combos; reduce taxable value if on invoice.",
   {"en": ["happy hours", "1+1", "BOGO", "combo discount", "flat off"]}, ["happy hours", "1+1", "BOGO", "combo"], ["calc.percent_of_line", "calc.flat"], "per offer rule", "follows_principal", True),
 c("restaurant_funded_discount", "Restaurant-funded promo discount (aggregator)", "discount", "Discount funded by restaurant on aggregator (e.g. '50% off up to ₹100'); reduces order value and commission base.",
   {"en": ["restaurant discount", "merchant funded", "promo", "offer by restaurant"]}, ["merchant discount", "promo"], ["calc.percent_of_subtotal", "calc.flat"], "min(pct × subtotal, cap)", "follows_principal", True),
 c("platform_funded_discount", "Platform-funded discount (Zomato/Swiggy/Dineout/EazyDiner)", "discount", "Discount borne by the platform — restaurant's value is undiscounted; platform pays difference.",
   {"en": ["platform discount", "Zomato Gold", "Swiggy One", "Dineout discount", "bank offer"]}, ["Gold", "Swiggy One", "Dineout", "EazyDiner"], ["calc.percent_of_subtotal"], "per platform", "follows_principal", False,
   tnotes="Third-party-funded discount is not a reduction of the restaurant's taxable value (verify treatment per arrangement).", conf="verify"),
 c("complimentary_nc", "Complimentary / NC (no charge) items", "discount", "Items served free (owner's guest, compensation, staff meal) via NC KOT.",
   {"en": ["NC", "complimentary", "comp", "on the house", "FOC"], "hi_latn": ["muft", "free"]}, ["NC", "complimentary", "on house"], ["calc.percent_of_line"], "100% of line", "follows_principal", False,
   tnotes="Free supply — no GST on consideration; ITC not relevant (no ITC at 5%).", conf="common_practice"),
 c("loyalty_meal_voucher", "Meal card / voucher / loyalty redemption", "payment", "Pluxee (Sodexo), Zeta, gift vouchers, loyalty points as tender; not a discount when voucher is a payment instrument.",
   {"en": ["Sodexo", "Pluxee", "meal card", "voucher", "Zeta", "Ticket Restaurant"]}, ["Sodexo", "Pluxee", "meal voucher"], ["calc.flat"], "tender amount", "not_applicable", False),
 # aggregator settlement
 c("aggregator_commission", "Aggregator commission", "deduction", "Commission charged by ECO on order value (excl. GST); invoiced to restaurant at 18%.",
   {"en": ["commission", "platform commission", "service fee", "marketplace fee"]}, ["commission", "service fee"], ["calc.percent_of_base"], "commissionable_value × pct (typically 15–30%)", "own_rate", False,
   rng={"pct": [15, 30]}, rate=18, hsn="9985", itc="available_if_eligible", tnotes="Restaurants at 5% cannot use ITC; cost grossed up.", conf="common_practice", roles=["role.ecommerce_operator"]),
 c("payment_gateway_fee", "Payment gateway / collection fee (aggregator)", "deduction", "% of customer payable charged by ECO for collection.",
   {"en": ["PG fee", "payment gateway", "collection charges", "payment mechanism fee"]}, ["PG fee", "payment gateway"], ["calc.percent_of_base"], "customer_payable × pct (≈1.5–2.5%)", "own_rate", False, rate=18, conf="common_practice"),
 c("aggregator_ads_fee", "Ads / visibility / onboarding fees (aggregator)", "deduction", "Sponsored listing, CPC ads, photoshoot, onboarding.",
   {"en": ["ads", "CPC", "sponsored listing", "boost", "onboarding fee"]}, ["ads", "CPC", "sponsored"], ["calc.actuals"], "actual spend", "own_rate", False, rate=18),
 c("eco_9_5_gst", "GST paid by ECO under sec 9(5) (restaurant service)", "tax", "For restaurant services through ECO, the ECO collects and pays 5% GST; restaurant shows it as ECO-liable supply and does not pay it.",
   {"en": ["GST paid by Zomato", "GST paid by Swiggy", "taxes (paid by ECO)", "9(5)", "restaurant packaging charges GST"]}, ["9(5)", "paid by Swiggy", "paid by Zomato"], ["calc.percent_of_base"], "(order value + packing) × 5%", "own_rate", False, rate=5,
   tnotes="Not deducted from restaurant payout (ECO retains it for remittance); GST TCS sec 52 not applicable to these supplies.", conf="statutory"),
 c("tds_194o_eco", "TDS by ECO (194O / IT Act 2025 sec 393)", "tax_withholding", "0.1% income-tax TDS by e-commerce operator on gross sales value.",
   {"en": ["TDS 194O", "TDS u/s 194O", "TDS 0.1%"]}, ["194O", "TDS"], ["calc.percent_of_base"], "gross_amount × 0.1% (it_1961 194O; it_2025 393 — e-commerce entry, verify sl. no.)", "not_applicable", False, rate=None, conf="statutory"),
 # liquor
 c("liquor_value", "Liquor served (bar)", "base_value", "Beer, wine, spirits sold by peg/bottle in licensed bar; outside GST — billed on separate bill with state VAT/sales tax.",
   {"en": ["bar", "liquor", "beer", "whisky", "peg", "pint", "wine", "BOT"], "hi_latn": ["sharab", "daaru", "peg", "botal", "beer"], "pa_latn": ["daru", "peg", "patiala peg"], "ta_latn": ["sarakku", "bar"], "te_latn": ["mandu"], "kn_latn": ["madya", "enne"], "ml_latn": ["madyam", "kallu"], "bn_latn": ["mod", "bar"], "mr_latn": ["daru", "permit room"], "gu_latn": ["daru"]},
   ["bar", "liquor", "peg", "beer", "BOT"], ["calc.per_volume", "calc.per_unit"], "pegs × rate | bottles × rate", "non_gst", True, hsn="2208", tnotes="Alcoholic liquor for human consumption outside GST; state VAT/sales tax applies.", conf="statutory", states="all"),
 c("vat_on_liquor", "VAT / sales tax on liquor served", "tax", "State VAT on liquor sold in bars/permit rooms; rate and base (MRP vs sale price) vary by state.",
   {"en": ["VAT", "VAT on liquor", "sales tax", "VAT @"], "mr_latn": ["VAT"]}, ["VAT", "sales tax"], ["calc.percent_of_base"], "liquor_value × state_vat_pct", "non_gst", False,
   regex=["(?i)vat\\s*@?\\s*\\d+(\\.\\d+)?\\s*%"], tnotes="State-specific (verify rates).", conf="verify"),
 c("food_in_bar_gst", "GST on food in bar-restaurant (separate bill)", "tax", "Food portion of bar bill taxed under GST (5% or 18% specified premises).",
   {"en": ["CGST", "SGST", "GST on food"]}, ["CGST 2.5%", "SGST 2.5%"], ["calc.percent_of_base"], "food_value × 5% (or 18%)", "own_rate", False, rate=5, conf="statutory"),
 # sweets
 c("sweets_by_weight", "Sweets / namkeen by weight", "base_value", "Per-kg rate × net weight (excluding box). Sweets/namkeen 5%; per-piece sale for Bengali sweets.",
   {"en": ["sweets", "mithai", "namkeen", "per kg", "farsan"], "hi_latn": ["mithai", "namkeen", "barfi", "laddu", "kaju katli", "peda"], "gu_latn": ["mithai", "farsan", "penda"], "mr_latn": ["mithai", "pedhe", "chivda"], "bn_latn": ["mishti", "rosogolla", "sandesh"], "ta_latn": ["inippu", "kaaram", "mysorepak"], "te_latn": ["sweetlu", "mithai", "pootharekulu"], "kn_latn": ["sihi", "khara"], "pa_latn": ["mithai", "pinni"], "ml_latn": ["madhuram", "halwa"]},
   ["mithai", "sweets", "namkeen", "per kg"], ["calc.per_weight", "calc.per_piece"], "net_weight_kg × rate_per_kg", "own_rate", True, basis=F("net_weight_kg"), rate=5, hsn="2106 90", conf="statutory", roles=["role.manufacturer", "role.retailer"]),
 c("sweet_box_charge", "Sweet box / gift pack charge", "charge", "Box/gift pack charged separately; weight excluded from net weight of sweets (Legal Metrology).",
   {"en": ["box", "gift box", "packing box", "dabba"], "hi_latn": ["dibba", "dabba", "box"], "bn_latn": ["baksho"], "gu_latn": ["dabbo"]}, ["box charge", "dabba"], ["calc.per_piece"], "boxes × rate", "follows_principal", True, rate=5,
   tnotes="Composite with sweets (5%); weighing box with sweets attracts Legal Metrology penalty.", conf="statutory"),
 c("bakery_goods_value", "Bakery goods (bread, cakes, pastries, cookies)", "base_value", "Bread/pizza bread 0%; cakes, pastries, biscuits, rusk 5% (GST 2.0); custom cakes per kg.",
   {"en": ["bread", "cake", "pastry", "cookies", "rusk", "puff"], "hi_latn": ["double roti", "pav", "cake", "khari", "toast"], "mr_latn": ["pav", "khari"], "ta_latn": ["bun", "rotti"], "ml_latn": ["bun", "puffs"], "bn_latn": ["pauruti"]},
   ["bread", "cake", "pastry", "per kg cake"], ["calc.per_piece", "calc.per_weight"], "qty × rate", "own_rate", True, hsn="1905", tnotes="Bread 0%; cakes/pastry 5% (verify).", conf="verify"),
 c("ice_cream_parlour", "Ice cream (parlour / scoop)", "base_value", "Pre-made ice cream sold by scoop/cup — supply of goods (5% after GST 2.0), not restaurant service.",
   {"en": ["ice cream", "scoop", "sundae", "kulfi"], "hi_latn": ["kulfi", "ice cream", "falooda"]}, ["ice cream", "scoop", "sundae"], ["calc.per_unit"], "scoops × rate", "own_rate", True, rate=5, hsn="2105", conf="verify"),
 # canteen
 c("canteen_meal_count", "Canteen meal count value (monthly)", "base_value", "Meals by type × rate for the month under canteen contract.",
   {"en": ["meals", "lunch", "breakfast", "tea", "snacks", "canteen"], "hi_latn": ["khana", "nashta", "chai"], "mr_latn": ["jevan", "nashta"]}, ["canteen", "meal count", "per meal"], ["calc.per_unit"], "Σ meals_type × rate_type", "follows_principal", True, rate=5, hsn="996333", conf="verify"),
 c("employer_subsidy_recovery", "Employer subsidy / employee recovery split", "adjustment", "Canteen invoice split: employer share paid to operator; employee share recovered via payroll or coupons.",
   {"en": ["employee share", "subsidy", "company share", "coupon recovery"]}, ["employee recovery", "subsidy"], ["calc.percent_of_base"], "meal_rate × employer_pct", "follows_principal", True,
   tnotes="Employer recovery from employees for canteen not a supply where provided under statutory obligation (CBIC clarification 2022/2023 — verify).", conf="verify"),
 c("mess_subscription", "Mess / tiffin subscription", "base_value", "Monthly per-meal subscription with absent-day deduction.",
   {"en": ["mess bill", "tiffin", "monthly meals"], "hi_latn": ["mess", "dabba", "tiffin"], "mr_latn": ["khanaval", "dabba"], "ta_latn": ["mess"], "te_latn": ["mess"], "bn_latn": ["mess"]},
   ["mess", "tiffin", "khanaval"], ["calc.per_unit", "calc.per_time"], "(days − absent) × meals_per_day × rate", "follows_principal", True, rate=5, scales=["scale.nano", "scale.micro", "scale.small"]),
 c("food_court_card", "Food court card recharge / refund", "deposit", "Prepaid card loaded at food court; consumption at counters; unused balance refunded (less card fee).",
   {"en": ["card recharge", "food court card", "card refund", "card deposit"]}, ["card recharge", "food court"], ["calc.flat"], "load amount", "not_applicable", False),
 c("bottled_water_above_mrp", "Bottled water / beverage priced above MRP (served)", "base_value", "Restaurants/hotels may charge above MRP for packaged water consumed on premises (SC 2018, FHRAI v UoI — verify).",
   {"en": ["mineral water", "packaged water", "Himalayan", "bottled water"]}, ["mineral water", "packaged water"], ["calc.per_unit"], "qty × menu rate", "follows_principal", True, rate=5, conf="verify"),
 c("dhaba_chitthi_total", "Dhaba chitthi total (informal)", "base_value", "Total of handwritten tally (rotis, dal, sabzi, chai) — no tax; often only total written.",
   {"en": ["total", "bill", "hisaab"], "hi_latn": ["hisaab", "kul", "jod", "parchi", "chitthi"], "pa_latn": ["hisaab", "parchi"], "ta_latn": ["kanakku"], "te_latn": ["lekka"], "kn_latn": ["lekka"], "bn_latn": ["hisab"], "mr_latn": ["hishob"], "gu_latn": ["hisab"]},
   ["hisaab", "chitthi", "parchi", "total"], ["calc.per_unit"], "Σ qty × rate", "not_applicable", True, tnotes="Unregistered below threshold — no GST. If registered, 5% applies.", scales=["scale.nano"], conf="common_practice"),
 c("udhar_khata", "Udhar / khata (credit to regulars)", "adjustment", "Truck drivers/regulars eat on credit; settled weekly/monthly; written in register.",
   {"en": ["credit", "due", "khata"], "hi_latn": ["udhar", "udhaar", "khata", "baki"], "pa_latn": ["udhar"], "ta_latn": ["kadan"], "te_latn": ["appu"], "bn_latn": ["dhaar", "baki"], "mr_latn": ["udhari"], "gu_latn": ["udhar"]},
   ["udhar", "khata", "baki"], ["calc.flat"], "running balance", "not_applicable", False),
 c("legacy_service_tax_vat", "Legacy pre-GST restaurant taxes (service tax on 40% abatement, VAT on food, SBC/KKC)", "tax", "Pre-July 2017 restaurant bills showed VAT on food (state) + service tax on 40% of bill (6% effective) + Swachh Bharat cess + Krishi Kalyan cess.",
   {"en": ["service tax", "VAT", "SBC", "KKC", "Swachh Bharat cess", "Krishi Kalyan cess"]}, ["service tax", "SBC", "KKC"], ["calc.percent_of_base"], "service_tax = 15% × 40% × bill; VAT = state rate × food", "not_applicable", False, conf="statutory", edge=["Only for historic bills before 1 Jul 2017."]),
 c("kerala_flood_cess_legacy", "Kerala flood cess (legacy, 1%)", "tax", "1% cess on intra-state B2C supplies in Kerala, Aug 2019 – Jul 2021.",
   {"en": ["flood cess", "KFC"], "ml_latn": ["prakriti durantha cess"]}, ["flood cess"], ["calc.percent_of_base"], "taxable_value × 1%", "not_applicable", False, states=["state.KL"], conf="verify", edge=["Only historic Kerala bills."]),
 c("entertainment_levy", "Local entertainment / amusement levy (live music, DJ, events)", "tax", "Some local bodies levy entertainment tax on events/admission beyond GST.",
   {"en": ["entertainment tax", "amusement tax", "ET"]}, ["entertainment tax", "amusement tax"], ["calc.percent_of_base"], "admission × local rate", "non_gst", False, conf="verify"),
]

UNIV = ["chg.round_off", "chg.cgst", "chg.sgst", "chg.utgst", "chg.igst", "chg.service_charge", "chg.tips_gratuity", "chg.packing_material", "chg.carry_bag",
        "chg.delivery_charge", "chg.platform_fee", "chg.convenience_fee", "chg.coupon_discount", "chg.loyalty_redemption", "chg.festive_offer_discount",
        "chg.special_discount", "chg.cash_discount", "chg.card_surcharge", "chg.advance_adjusted", "chg.tds_income_tax", "chg.gst_tcs", "chg.mrp",
        "chg.tax_inclusive_adjustment", "chg.compensation_cess_legacy", "chg.previous_balance", "chg.security_deposit_deduction", "chg.dharmada_charity"]

COMP_ORDER = [
 {"step": 1, "name": "Line amounts", "formula": "qty × rate (portion-specific); NC lines = 0", "output": "line_amount"},
 {"step": 2, "name": "Split by regime", "formula": "GST lines (food, non-alc beverages, packing) | VAT lines (liquor) | goods lines at own HSN rate (sealed aerated 40%, sweets 5%, bread 0%)", "output": "gst_subtotal, vat_subtotal"},
 {"step": 3, "name": "Discounts", "formula": "gst_subtotal − line/bill discounts funded by restaurant (platform-funded discounts do not reduce value)", "output": "net_food"},
 {"step": 4, "name": "Service charge (only if voluntary)", "formula": "net_food × sc_pct", "output": "sc"},
 {"step": 5, "name": "Taxable value", "formula": "net_food + sc + packing + own delivery", "output": "taxable"},
 {"step": 6, "name": "GST", "formula": "taxable × 5% (2.5 CGST + 2.5 SGST/UTGST) | 18% in specified premises | 0 for composition (bill of supply) | ECO orders: ECO pays under 9(5)", "output": "gst"},
 {"step": 7, "name": "Tax-inclusive menu (QSR)", "formula": "taxable = Σ menu_price / 1.05; gst = Σ menu_price − taxable", "output": "taxable, gst"},
 {"step": 8, "name": "Liquor bill", "formula": "liquor_value + VAT(state %) on separate bill number", "output": "liquor_bill_total"},
 {"step": 9, "name": "Total", "formula": "taxable + gst (+ tips outside) → round to rupee", "output": "grand_total"},
 {"step": 10, "name": "Aggregator payout", "formula": "order_value(after restaurant discount) + packing − commission − PG fee − ads − 18% GST on fees − TDS 0.1% ± adjustments; GST 5% retained by ECO for 9(5)", "output": "payout"},
 {"step": 11, "name": "Catering", "formula": "max(actual, guaranteed) × plate_rate + extras + live counters + staff + crockery + transport; GST 5%; − advance (GST already paid on advance)", "output": "balance_due"},
]

DOCS = [
 {"doc": "doc.restaurant_bill", "when": "every dine-in/takeaway sale (tax invoice if registered regular)", "mandatory": True},
 {"doc": "doc.tax_invoice", "when": "registered regular restaurant; B2B corporate bills with customer GSTIN", "mandatory": True},
 {"doc": "doc.bill_of_supply", "when": "composition restaurant (legend mandatory) or exempt supplies", "mandatory": True},
 {"doc": "doc.pos_receipt", "when": "QSR/food court counter receipts", "mandatory": False},
 {"doc": "doc.estimate_kacha_bill", "when": "dhaba chitthi / pre-bill shown before settlement", "mandatory": False},
 {"doc": "doc.cash_memo", "when": "unregistered eateries, sweet shops", "mandatory": False},
 {"doc": "doc.e_invoice_irn", "when": "B2B invoices by restaurants/caterers with AATO > ₹5 cr; dynamic QR on B2C if AATO > ₹500 cr", "mandatory": True},
 {"doc": "doc.marketplace_settlement", "when": "weekly aggregator payout statement", "mandatory": False},
 {"doc": "doc.quotation", "when": "catering/party menu quote", "mandatory": False},
 {"doc": "doc.receipt_voucher", "when": "catering/party booking advance (GST on advance for services)", "mandatory": True},
 {"doc": "doc.credit_note", "when": "post-bill discount, cancelled order refunds", "mandatory": False},
 {"doc": "doc.excise_permit", "when": "bar licence / permit for liquor service; liquor bill separate", "mandatory": True},
 {"doc": "doc.hotel_folio", "when": "restaurant bill posted to room", "mandatory": False},
 {"doc": "doc.ledger_khata", "when": "dhaba/tiffin udhar register", "mandatory": False},
 {"doc": "doc.tds_certificate", "when": "TDS 194C by corporate clients on catering/canteen; 194O by ECO", "mandatory": False},
 {"doc": "doc.running_account_bill", "when": "monthly canteen contract invoice", "mandatory": False},
]

TAXES = [
 {"tax": "tax.gst.cgst", "when": "intra-state restaurant/catering/canteen supply (2.5% or 9%)", "notes": ""},
 {"tax": "tax.gst.sgst", "when": "intra-state (states with legislature)", "notes": ""},
 {"tax": "tax.gst.utgst", "when": "Chandigarh, Ladakh, Lakshadweep, A&N, DNH&DD", "notes": ""},
 {"tax": "tax.gst.igst", "when": "rare: catering for event in another state where supplier unregistered there — place of supply rules for events (verify)", "notes": ""},
 {"tax": "tax.gst.tcs_sec52", "when": "NOT on restaurant services via ECO (9(5)); applies to packaged goods sold via quick-commerce/marketplace", "notes": ""},
 {"tax": "tax.it.tds", "when": "194C on catering/canteen contracts by companies (it_2025 sec 393 — verify sl. no.); 194O 0.1% by ECO", "notes": ""},
 {"tax": "tax.vat.state_liquor", "when": "liquor served in bars/permit rooms", "notes": "state rates vary (verify)"},
 {"tax": "tax.excise.state_liquor", "when": "embedded in liquor purchase cost; bar licence fees", "notes": ""},
 {"tax": "tax.state.entertainment_local", "when": "events/live entertainment admissions in some municipalities", "notes": "verify"},
 {"tax": "tax.local.trade_licence", "when": "municipal health/trade licence for eating houses", "notes": ""},
 {"tax": "tax.gst.compensation_cess", "when": "legacy only: aerated drinks pre-22 Sep 2025 (12%)", "notes": "abolished"},
]

COMPL = [
 {"id": f"comp.{V}.fssai_on_bill", "name": "FSSAI licence/registration number on bill", "applies_when": "all food businesses", "detail": "FSSAI directed FBOs to print licence/registration number on cash memo/bill/invoice from 1 Oct 2021 (verify direction reference).", "confidence": "verify"},
 {"id": f"comp.{V}.ccpa_service_charge", "name": "CCPA guidelines on service charge (4 Jul 2022)", "applies_when": "hotels and restaurants", "detail": "No automatic/default service charge; not under any other name; cannot deny entry/service for refusal; not added to bill and GST levied on total. Delhi HC (2025) upheld — check appeals.", "confidence": "verify"},
 {"id": f"comp.{V}.composition_legend", "name": "Composition restaurant legend and 5% rate", "applies_when": "turnover ≤ ₹1.5 cr (₹75 L special category)", "detail": "Bill of supply with 'composition taxable person, not eligible to collect tax on supplies'; 5% (2.5+2.5) on turnover; no ITC.", "confidence": "statutory"},
 {"id": f"comp.{V}.specified_premises", "name": "Specified premises test (18% with ITC)", "applies_when": "restaurants in hotels", "detail": "Premises where any unit's value of supply exceeded ₹7,500/day in preceding FY, or hotel declares (from 1 Apr 2025). Else 5% no ITC.", "confidence": "verify"},
 {"id": f"comp.{V}.eco_9_5", "name": "Sec 9(5) ECO liability for restaurant services", "applies_when": "orders via Swiggy/Zomato/ONDC apps", "detail": "Since 1 Jan 2022 ECO pays GST on restaurant services through it; restaurant reports in GSTR-1 table for ECO supplies.", "confidence": "statutory"},
 {"id": f"comp.{V}.legal_metrology", "name": "Legal Metrology — net weight, MRP, box tare", "applies_when": "sweets/bakery by weight; packaged goods", "detail": "Box weight cannot be included in net weight of sweets; stamped scales; packaged goods MRP labels.", "confidence": "statutory"},
 {"id": f"comp.{V}.loose_sweets_bb", "name": "Best-before date on loose sweets display", "applies_when": "sweet shops", "detail": "FSSAI direction effective 1 Oct 2020: 'best before' date on trays/containers of non-packaged sweets.", "confidence": "verify"},
 {"id": f"comp.{V}.menu_labelling", "name": "Calorie and veg/non-veg display (chains)", "applies_when": "FBOs with ≥10 outlets / central licence", "detail": "FSS (Labelling & Display) Regulations 2020: calorie values on menu, allergen info, veg/non-veg logos.", "confidence": "statutory"},
 {"id": f"comp.{V}.bar_licence", "name": "Bar / permit room licence & separate liquor billing", "applies_when": "liquor served", "detail": "State excise licence (names differ: FL-3, CL-9, L-17, Form E, PR); liquor on separate bill with VAT; prohibition states (GJ, BR, NL, MZ, LD restricted).", "confidence": "statutory"},
 {"id": f"comp.{V}.einvoice", "name": "E-invoice / B2C dynamic QR", "applies_when": "AATO > ₹5 cr (B2B), > ₹500 cr (B2C QR)", "detail": "Corporate lunch bills with buyer GSTIN need IRN above threshold.", "confidence": "statutory"},
 {"id": f"comp.{V}.cotpa", "name": "COTPA — no smoking/hookah", "applies_when": "restaurants with smoking areas/hookah", "detail": "Designated smoking areas only for ≥30 covers; several states ban hookah bars.", "confidence": "verify"},
 {"id": f"comp.{V}.shop_establishment", "name": "Shop & Establishment, health trade licence, fire NOC, eating-house licence", "applies_when": "all eateries", "detail": "Municipal and police eating-house licences in certain cities (verify).", "confidence": "verify"},
]

SCALE = {
 "scale.nano": "Dhaba/chai tapri/tiffin/juice stall: verbal or chitthi totals ('roti 8 × 10'), half/full plates, UPI QR, no GST registration, udhar register for truckers; tiffin mess monthly card with absent days.",
 "scale.micro": "Neighbourhood restaurant/sweet shop on composition (5% bill of supply) or regular 5%; billing app (Petpooja/Vyapar) printing KOT and bill, FSSAI no. printed, aggregator listing.",
 "scale.small": "Multi-cuisine restaurant/bar with POS, KOT/BOT printers, separate liquor bill under VAT, voluntary service charge disputes, aggregator payouts reconciliation, caterers with quotations and advances.",
 "scale.medium": "City chain (3–20 outlets), central kitchen transfers (branch transfer of semi-finished goods — no ITC means cost), loyalty apps, corporate catering contracts with TDS, e-invoice for B2B.",
 "scale.large": "National QSR/casual dining chains and contract caterers (Sodexo-type): tax-inclusive pricing back-calculation, dynamic QR, franchise royalty invoicing, centralised GST across states.",
 "scale.enterprise_listed": "Listed QSR franchisees (Jubilant FoodWorks, Devyani, Sapphire, Westlife, Barbeque Nation, Restaurant Brands Asia): ERP-POS integration, 9(5) ECO reconciliation, segment and SSSG reporting, ESG.",
}

ROLES = {
 "role.retailer": "Restaurant/eatery selling to consumers (dine-in, takeaway) — B2C bills.",
 "role.service_provider": "Caterer/canteen contractor billing per plate/meal to clients.",
 "role.franchisee": "Runs branded outlet; pays royalty/marketing fee (18%) to franchisor; consumer bill in franchisee's GSTIN.",
 "role.franchisor": "Brand owner invoicing royalties; may supply sauces/ingredients from central kitchen (goods at own rates).",
 "role.ecommerce_operator": "Aggregator issuing customer invoices on behalf of restaurant and paying GST under 9(5).",
 "role.manufacturer": "Sweet/bakery/namkeen maker selling goods by weight (5%) and wholesale to retailers.",
 "role.contractor": "Industrial canteen contractor with monthly running bills and TDS 194C.",
 "role.institutional_supplier": "Supplies meals to schools (mid-day meal — exempt), hospitals, railways.",
}

STATES = [
 {"state": "state.KA", "detail": "Darshinis/self-service udupi joints with token billing; 'by-two coffee'; bars under CL-9 licence with liquor billed separately; Bengaluru pubs charge cover; MRP liquor retail via MSIL/CL-2.", "terms": ["darshini", "by two", "oota", "token"], "confidence": "regional_practice"},
 {"state": "state.TN", "detail": "'Meals' (unlimited) on banana leaf priced per meal; tiffin centres; parcel charges; TASMAC-attached bars run by contractors (liquor via TASMAC); 'military hotel' = non-veg eatery.", "terms": ["meals", "tiffin", "parcel", "military hotel", "saapadu"], "confidence": "regional_practice"},
 {"state": "state.KL", "detail": "'Hotel' means eatery; porotta-beef; toddy shops under state excise (toddy outside GST); bars (FL-3) and beer-wine parlours; Kerala flood cess 1% Aug 2019–Jul 2021 on legacy bills.", "terms": ["hotel", "chaya kada", "toddy shop", "oonu"], "confidence": "verify"},
 {"state": "state.MH", "detail": "Permit rooms/bars (FL-III) with VAT on liquor billed separately (rate revised in recent years — verify); Irani cafés, udupi, misal/vada pav stalls; khanaval/dabba (Mumbai dabbawala) monthly; Mumbai restaurant service-charge disputes.", "terms": ["permit room", "khanaval", "cutting chai", "dabba"], "confidence": "verify"},
 {"state": "state.DL", "detail": "Service-charge litigation (NRAI/FHRAI vs CCPA) in Delhi HC; bars under L-17/L-19 licences with VAT on liquor (verify rate); dhabas at Murthal (HR) serve Delhi traffic.", "terms": ["service charge", "L-17"], "confidence": "verify"},
 {"state": "state.GA", "detail": "Beach shacks with seasonal licences (Oct–May); liquor cheaper and served widely, VAT on liquor billed separately; fish thali.", "terms": ["shack", "fish thali"], "confidence": "regional_practice"},
 {"state": "state.WB", "detail": "Pice hotels (pay per item, rice refills priced), cabin restaurants, mishti shops selling per piece; bars with liquor under state excise.", "terms": ["pice hotel", "mishti", "cabin"], "confidence": "regional_practice"},
 {"state": "state.PB", "detail": "GT-road dhabas with tandoor, per-roti and half/full plate pricing; Amritsari kulcha; langar (free, no bill); truckers on udhar.", "terms": ["dhaba", "tandoori roti", "adhi plate", "langar"], "confidence": "regional_practice"},
 {"state": "state.HR", "detail": "Murthal paratha dhabas (large, registered, 5% GST); NH-44 food plazas.", "terms": ["parantha", "makkhan"], "confidence": "regional_practice"},
 {"state": "state.RJ", "detail": "Mishthan bhandars billing sweets and namkeen per kg with box; Rajasthani thali; catering for weddings (halwai teams) at per-plate rates.", "terms": ["mishthan bhandar", "halwai", "kachori"], "confidence": "regional_practice"},
 {"state": "state.GJ", "detail": "Prohibition — no liquor in restaurants; liquor only through permit shops (health permit, tourists); GIFT City wine-and-dine relaxation (verify scope). Unlimited Gujarati thali; farsan shops per kg.", "terms": ["thali", "farsan", "jaman", "permit"], "confidence": "verify"},
 {"state": "state.BR", "detail": "Total prohibition since 2016 — no bar bills; dhabas and sweet shops (khaja, tilkut); many eateries below threshold.", "terms": ["litti chokha", "khaja"], "confidence": "statutory"},
 {"state": "state.TS", "detail": "Irani cafés (chai + Osmania biscuit), biryani houses, haleem season during Ramzan (5% restaurant service).", "terms": ["Irani chai", "haleem", "biryani"], "confidence": "regional_practice"},
 {"state": "state.AP", "detail": "Messes with unlimited meals per plate; state liquor retail policy changes affect bar pricing (verify).", "terms": ["mess", "meals", "bhojanam"], "confidence": "regional_practice"},
 {"state": "state.UP", "detail": "Mithai/chaat shops, Lucknow kebab houses; bills often in Hindi; wedding catering per plate.", "terms": ["mithai", "chaat", "halwai"], "confidence": "regional_practice"},
 {"state": "state.MP", "detail": "Indore Sarafa night market and 56 Dukan — nano stalls, UPI; poha-jalebi breakfast per plate.", "terms": ["poha", "jalebi", "sarafa"], "confidence": "regional_practice"},
 {"state": "state.OD", "detail": "'Hotel' eateries with Odia thali; Puri temple Mahaprasad (outside commercial billing).", "terms": ["hotel", "thali"], "confidence": "regional_practice"},
 {"state": "state.AS", "detail": "Tea stalls and dhabas; local rice-beer outside commercial billing; bars under state excise.", "terms": ["cha dukan"], "confidence": "verify"},
 {"state": "state.JK", "detail": "Wazwan catering priced per trami (shared platter, typically 4 persons) with waza (chef) team charges.", "terms": ["wazwan", "trami", "waza"], "confidence": "regional_practice"},
 {"state": "state.HP", "detail": "Seasonal tourist dhabas, Maggi points; UTGST n/a (state).", "terms": ["dhaba"], "confidence": "regional_practice"},
 {"state": "state.UK", "detail": "Char Dham route dhabas with seasonal pricing; dry zones near certain temples (verify).", "terms": ["dhaba"], "confidence": "verify"},
 {"state": "state.PY", "detail": "Lower liquor prices; French-style cafés; restaurant bars billed under Puducherry excise/VAT.", "terms": [], "confidence": "verify"},
 {"state": "state.CH", "detail": "UT — CGST + UTGST on restaurant bills.", "terms": ["UTGST"], "confidence": "statutory"},
 {"state": "state.NL", "detail": "Nagaland Liquor Total Prohibition Act — no legal bar billing.", "terms": [], "confidence": "statutory"},
 {"state": "state.MZ", "detail": "Prohibition re-imposed (2019 Act) — no bar bills.", "terms": [], "confidence": "verify"},
 {"state": "state.LD", "detail": "Liquor restricted to specific tourist island(s); UTGST.", "terms": [], "confidence": "verify"},
]

REG = [
 {"term": "chitthi", "lang": "hi_latn", "means": C("dhaba_chitthi_total")},
 {"term": "parchi", "lang": "hi_latn", "means": C("dhaba_chitthi_total")},
 {"term": "hisaab", "lang": "hi_latn", "means": C("dhaba_chitthi_total")},
 {"term": "udhar", "lang": "hi_latn", "means": C("udhar_khata")},
 {"term": "adhi plate", "lang": "pa_latn", "means": F("portion")},
 {"term": "half", "lang": "en", "means": F("portion")},
 {"term": "parcel", "lang": "hi_latn", "means": C("packing_charges")},
 {"term": "S.C.", "lang": "en", "means": C("service_charge_voluntary")},
 {"term": "baksheesh", "lang": "hi_latn", "means": C("tips_gratuity")},
 {"term": "KOT", "lang": "en", "means": F("kot_no")},
 {"term": "BOT", "lang": "en", "means": F("kot_no")},
 {"term": "NC", "lang": "en", "means": C("complimentary_nc")},
 {"term": "meals", "lang": "ta_latn", "means": C("thali_buffet_per_cover")},
 {"term": "saapadu", "lang": "ta_latn", "means": C("thali_buffet_per_cover")},
 {"term": "thali", "lang": "hi_latn", "means": C("thali_buffet_per_cover")},
 {"term": "khanaval", "lang": "mr_latn", "means": C("mess_subscription")},
 {"term": "mishti", "lang": "bn_latn", "means": C("sweets_by_weight")},
 {"term": "farsan", "lang": "gu_latn", "means": C("sweets_by_weight")},
 {"term": "dibba", "lang": "hi_latn", "means": C("sweet_box_charge")},
 {"term": "halwai", "lang": "hi_latn", "means": C("service_staff_charges")},
 {"term": "maharaj", "lang": "gu_latn", "means": C("service_staff_charges")},
 {"term": "bhatti", "lang": "hi_latn", "means": C("fuel_gas_charge")},
 {"term": "bayana", "lang": "hi_latn", "means": C("catering_advance")},
 {"term": "pangat", "lang": "mr_latn", "means": C("per_plate_catering")},
 {"term": "trami", "lang": "ur_latn", "means": C("per_plate_catering")},
 {"term": "permit room", "lang": "en", "means": C("liquor_value")},
 {"term": "peg", "lang": "hi_latn", "means": F("peg_ml")},
 {"term": "pice hotel", "lang": "bn_latn", "means": f"vert.{V}.dhaba_nano_eatery"},
 {"term": "darshini", "lang": "kn_latn", "means": f"vert.{V}.qsr_chain"},
 {"term": "military hotel", "lang": "ta_latn", "means": f"vert.{V}.standalone_restaurant"},
]

DET = {
 "strong": ["KOT", "table no", "covers/pax", "steward/captain", "CGST 2.5% + SGST 2.5% on food", "SAC 996331", "FSSAI Lic No on bill", "service charge", "Swiggy/Zomato order id", "GST paid by ECO u/s 9(5)", "per plate + guaranteed pax", "BOT + VAT on liquor"],
 "medium": ["half/full", "thali", "parcel charges", "dine in/takeaway", "mithai per kg", "buffet"],
 "weak": ["total", "qty", "rate"],
 "hsn_prefixes": ["9963", "996331", "996332", "996333", "996334", "996337", "2106", "1905", "1806", "2105", "2202"],
 "units": ["unit.cover", "unit.person", "unit.piece", "unit.kilogram", "unit.gram", "unit.millilitre", "unit.bottle", "unit.month"],
 "negative": ["room night", "check-in/check-out", "fat%/SNF", "quintal", "arhat", "HUID", "e-way bill vehicle no"],
}

VAL = [
 {"id": f"rule.{V}.line_amount", "check": "amount = qty × rate (±₹0.01); NC lines amount 0", "severity": "error"},
 {"id": f"rule.{V}.gst_5pct", "check": "standalone restaurant: CGST = SGST = 2.5% × taxable (±₹0.01 per line or ±₹0.05 on total); 9%+9% only if specified premises flag", "severity": "error"},
 {"id": f"rule.{V}.no_gst_composition", "check": "composition legend present → no CGST/SGST lines; bill of supply", "severity": "error"},
 {"id": f"rule.{V}.liquor_not_gst", "check": "no GST on liquor lines; liquor appears on separate bill/section with VAT", "severity": "error"},
 {"id": f"rule.{V}.sc_in_taxable", "check": "if service charge present: taxable value includes it and GST computed on (food + SC)", "severity": "warn"},
 {"id": f"rule.{V}.sc_default", "check": "service charge pre-printed/mandatory → flag CCPA non-compliance", "severity": "info"},
 {"id": f"rule.{V}.fssai_present", "check": "FSSAI number (14 digits) present on bill", "severity": "warn"},
 {"id": f"rule.{V}.tax_inclusive", "check": "tax-inclusive menu: taxable = gross/1.05 (±₹0.05), CGST = SGST = (gross − taxable)/2", "severity": "warn"},
 {"id": f"rule.{V}.eco_no_gst_restaurant", "check": "aggregator orders: restaurant's own GST return should not show output tax for 9(5) orders; payout statement must not deduct the 5% GST", "severity": "warn"},
 {"id": f"rule.{V}.payout", "check": "payout = order value + packing − commission − PG − ads − GST@18% on fees − TDS (±₹1)", "severity": "error"},
 {"id": f"rule.{V}.catering_min", "check": "billed plates ≥ guaranteed pax; amount = billed plates × rate", "severity": "error"},
 {"id": f"rule.{V}.sweets_net_wt", "check": "net weight excludes box tare; amount = net_kg × rate/kg (±₹0.5)", "severity": "warn"},
 {"id": f"rule.{V}.post_gst2_rates", "check": "bills ≥ 22 Sep 2025: aerated drinks 40%, ice cream/cakes/namkeen 5%; older 12/18/28% rates indicate legacy date", "severity": "warn"},
]

# ---------------- examples ----------------
EX = []
def lines_from(items, rate_key="rate"):
    out = []; t = 0
    for it in items:
        n, q, r = it[0], it[1], it[2]
        a = r2(q * r); t += a
        out.append({"item": n, "qty": q, "rate": r, "amount": a})
    return out, r2(t)

# R1 Bengaluru fine dine, regular 5%, voluntary SC 5%
items = [("Tomato dhaniya shorba", 2, 220.0), ("Paneer tikka", 1, 395.0), ("Murgh malai tikka", 1, 445.0), ("Dal makhani (full)", 1, 365.0), ("Butter naan", 4, 75.0), ("Jeera rice", 1, 245.0), ("Fresh lime soda", 2, 135.0), ("Gulab jamun (2 pc)", 2, 145.0)]
L, sub = lines_from(items)
disc = r2(sub * 0.10)
net = r2(sub - disc)
sc = r2(net * 0.05)
taxable = r2(net + sc)
cg = r2(taxable * 0.025)
tot = r2(taxable + 2 * cg)
EX.append({"title": "Fine-dine standalone restaurant bill (regular, 5% no ITC), Bengaluru", "scale": "scale.small", "state": "state.KA",
  "header": {"bill_no": "BLR1-2627-008841", "table": "T12", "covers": 4, "steward": "Ravi", "kot_nos": "K-551, K-557, K-563", "order_type": "dine_in", "fssai_no": "112XXXXXXXXXXX", "gstin": "29XXXXXXXXXX1Z5", "sac": "996331"},
  "lines": L,
  "totals": {"subtotal": sub, "card_member_discount_10pct": disc, "net_food": net, "service_charge_5pct_voluntary": sc, "taxable_value": taxable, "cgst_2_5": cg, "sgst_2_5": cg, "grand_total_exact": tot, "round_off": r2(round(tot) - tot), "grand_total": round(tot)},
  "notes": "Service charge printed as optional and accepted by guest (CCPA guidelines); GST computed on food + SC. No ITC for restaurant at 5%."})

# R2 Punjab dhaba nano chitthi
items = [("Tandoori roti", 8, 10.0), ("Dal fry (half)", 1, 90.0), ("Mix sabzi", 1, 110.0), ("Chai", 3, 15.0), ("Lassi (glass)", 1, 50.0)]
L, sub = lines_from(items)
EX.append({"title": "Highway dhaba chitthi (nano, unregistered), near Ludhiana", "scale": "scale.nano", "state": "state.PB",
  "header": {"doc": "handwritten parchi, no bill no.", "table": "khaat 3", "customer": "truck driver (regular)"},
  "lines": L, "totals": {"total": sub, "paid": 0, "udhar_added_to_khata": sub},
  "notes": "Below registration threshold — no GST, no FSSAI no. printed. Parchi often shows only 'roti 8 – 80, dal – 90, sabzi – 110, chai 3 – 45, lassi – 50, total 375'."})

# R3 Mumbai aggregator order + payout
items = [("Chicken biryani (full)", 1, 380.0), ("Veg kolhapuri", 1, 240.0), ("Butter roti", 2, 40.0)]
L, sub = lines_from(items)
rdisc = 60.0
ov = r2(sub - rdisc)
pack = 30.0
val = r2(ov + pack)
gst_eco = r2(val * 0.05)
cust_pay_rest_part = r2(val + gst_eco)
comm = r2(val * 0.22)
pg = r2(cust_pay_rest_part * 0.0184)
gst_fees = r2((comm + pg) * 0.18)
tds = r2(val * 0.001)
payout = r2(val - comm - pg - gst_fees - tds)
EX.append({"title": "Aggregator delivery order and restaurant payout (sec 9(5)), Mumbai", "scale": "scale.micro", "state": "state.MH",
  "header": {"aggregator": "Zomato/Swiggy-type ECO", "order_id": "ORD-7781XXXX", "order_type": "aggregator", "restaurant_gstin": "27XXXXXXXXXX1Z1", "fssai_no": "115XXXXXXXXXXX"},
  "lines": L,
  "totals": {"item_total": sub, "restaurant_funded_discount": rdisc, "order_value": ov, "packaging_charges": pack, "restaurant_supply_value": val, "gst_5pct_paid_by_eco_9_5": gst_eco,
             "customer_pays_for_food_incl_gst": cust_pay_rest_part,
             "payout_statement": {"commission_22pct": comm, "pg_fee_1_84pct": pg, "gst_18pct_on_fees": gst_fees, "tds_194O_0_1pct": tds, "net_payout": payout}},
  "notes": f"Customer also pays ECO's own delivery/platform fees (ECO's supply, 18 pct). Restaurant does not pay the ₹{gst_eco:.2f} GST; no GST TCS on 9(5) orders. TDS 194O = it_2025 sec 393 (verify)."})

# R4 Goa hotel restaurant, specified premises 18% + separate liquor bill VAT illustrative 20%
items = [("Goan fish curry rice", 2, 650.0), ("Prawn rawa fry", 1, 795.0), ("Bebinca", 2, 325.0), ("Fresh lime soda", 2, 225.0)]
L, sub = lines_from(items)
cg = r2(sub * 0.09); tot = r2(sub + 2 * cg)
liq = [("Kingfisher pint 650 ml", 2, 350.0), ("Single malt 60 ml", 2, 650.0)]
LL, lsub = lines_from(liq)
vat = r2(lsub * 0.20); ltot = r2(lsub + vat)
EX.append({"title": "Hotel restaurant in specified premises (18% with ITC) + separate bar bill under VAT, Goa", "scale": "scale.large", "state": "state.GA",
  "header": {"food_bill_no": "GOA-F-112093", "bar_bill_no": "GOA-B-045512", "room_no": "1208 (post to room)", "covers": 2, "specified_premises": True, "sac": "996332"},
  "lines": L + [{"separator": "--- separate liquor bill (outside GST) ---"}] + LL,
  "totals": {"food_taxable": sub, "cgst_9": cg, "sgst_9": cg, "food_bill_total": tot, "liquor_value": lsub, "vat_on_liquor_20pct_illustrative": vat, "liquor_bill_total": ltot, "posted_to_folio": r2(tot + ltot)},
  "notes": "18% applies because hotel's room value exceeded ₹7,500/night in the preceding FY (specified premises). Liquor VAT rate illustrative — verify Goa rate and base."})

# R5 Lucknow sweet shop, tax-inclusive per-kg
sw = [("Kaju katli", 0.500, 1200.0), ("Motichoor laddu", 1.000, 560.0), ("Namkeen (navratan)", 0.250, 320.0)]
L = []; gross = 0
for n, kg, rate in sw:
    a = r2(kg * rate); gross += a
    L.append({"item": n, "net_weight_kg": kg, "rate_per_kg_incl_gst": rate, "amount": a, "hsn": "2106 90", "gst_pct": 5})
box = 2 * 20.0
L.append({"item": "Gift box", "qty": 2, "rate": 20.0, "amount": box, "gst_pct": 5})
gross = r2(gross + box)
taxable = r2(gross / 1.05); gst = r2(gross - taxable); cg = r2(gst / 2); sg = r2(gst - cg)
EX.append({"title": "Sweet shop tax-inclusive bill by net weight, Lucknow", "scale": "scale.micro", "state": "state.UP",
  "header": {"bill_no": "MB/2627/04512", "gstin": "09XXXXXXXXXX1Z3", "fssai_no": "127XXXXXXXXXXX", "note": "Rates inclusive of GST; box weight (≈40 g each) excluded from net weight"},
  "lines": L,
  "totals": {"gross_incl_gst": gross, "taxable_value": taxable, "cgst_2_5": cg, "sgst_2_5": sg, "grand_total": gross},
  "notes": "Back-calculated: taxable = gross/1.05. Weighing sweets with box is a Legal Metrology offence."})

# R6 Jaipur outdoor caterer
plates_guar = 400; plates_actual = 435; rate = 650.0
pv = r2(plates_guar * rate); ev = r2((plates_actual - plates_guar) * rate)
live = 15000.0; staff = r2(20 * 800.0); transport = 5000.0
taxable = r2(pv + ev + live + staff + transport)
cg = r2(taxable * 0.025); tot = r2(taxable + 2 * cg)
adv = 100000.0
EX.append({"title": "Wedding outdoor catering final bill (per plate, 5% no ITC), Jaipur", "scale": "scale.small", "state": "state.RJ",
  "header": {"invoice_no": "JC/26-27/118", "event": "Wedding reception, 2026-12-05, private farmhouse", "guaranteed_pax": plates_guar, "actual_plates": plates_actual, "sac": "996334"},
  "lines": [{"item": "Veg dinner (guaranteed plates)", "qty": plates_guar, "rate": rate, "amount": pv}, {"item": "Extra plates", "qty": plates_actual - plates_guar, "rate": rate, "amount": ev},
            {"item": "Live counters (jalebi-rabri, chaat)", "qty": 1, "rate": live, "amount": live}, {"item": "Service staff", "qty": 20, "rate": 800.0, "amount": staff}, {"item": "Transport", "qty": 1, "rate": transport, "amount": transport}],
  "totals": {"taxable_value": taxable, "cgst_2_5": cg, "sgst_2_5": cg, "invoice_total": tot, "advance_received_gst_paid_on_receipt": adv, "balance_due_exact": r2(tot - adv), "round_off": r2(round(tot - adv) - (tot - adv)), "balance_due": round(tot - adv)},
  "notes": "Composite supply of outdoor catering at 5% without ITC (not at specified premises). Advance invoice/receipt voucher issued earlier; final invoice shows full value with advance adjusted."})

# R7 Pune industrial canteen monthly
meals = [("Breakfast", 22 * 150, 32.0), ("Lunch", 22 * 180, 68.0), ("Tea/snacks", 22 * 300, 12.0)]
L, sub = lines_from(meals)
cg = r2(sub * 0.025); tot = r2(sub + 2 * cg); tds = r2(sub * 0.02)
EX.append({"title": "Industrial canteen contractor monthly invoice, Pune (Chakan)", "scale": "scale.medium", "state": "state.MH",
  "header": {"invoice_no": "CAN/2627/11/031", "client": "Auto-component factory (GSTIN 27…)", "period": "Nov 2026 (22 working days)", "sac": "996333"},
  "lines": L,
  "totals": {"taxable_value": sub, "cgst_2_5": cg, "sgst_2_5": cg, "invoice_total": tot, "tds_194C_2pct_on_value_excl_gst": tds, "net_receivable": r2(tot - tds)},
  "notes": "Canteen at 5% (verify); client's ITC on canteen blocked unless statutorily obligated (Factories Act canteen). TDS 194C on value excluding GST (it_2025 sec 393 — verify)."})

EDGE = [
 "Two bills for same table: food bill (GST) and bar bill (VAT); totals must not be merged when validating tax.",
 "Hotel restaurant crossing ₹7,500 test changes rate from 5% to 18% for the whole FY — same menu, different tax.",
 "Service charge removed on request: reprinted bill with same KOTs and new bill no.; treat earlier as cancelled.",
 "Aggregator orders: restaurant's POS may still show 5% GST lines though ECO pays — avoid double-counting in the restaurant's output tax.",
 "Sealed cold drink served at table priced above MRP: taxed as restaurant service 5% (composite) by many POS; AARs differ — goods at 40% possible.",
 "Ice-cream parlour vs dessert café: pre-made ice cream scoop = goods (5%, ITC available); sundae assembled and served at table may be restaurant service (5%, no ITC).",
 "Cinema F&B bundled with ticket is composite supply at ticket rate; sold separately at 5% (verify).",
 "Composition restaurant also selling packaged sweets: single composition rate on turnover (5%) — cannot charge GST on bill.",
 "Dhaba bill with no item lines (only total): detection must rely on context (roti/dal words, plate counts).",
 "Catering advance: GST paid on advance; final invoice nets advance — tax on advance must not be charged twice.",
 "Weddings at banquet hall with in-house catering bundled with hall rent: composite supply — principal supply decides rate (often 18%) (verify).",
 "Tips added on card slip after bill print: tip not part of taxable value; POS totals differ from bill total.",
 "Happy-hour liquor discounts are on the VAT bill, not the GST bill.",
 "Tax-inclusive menu with paise rounding: per-line back-calculation vs total back-calculation differs by a few paise.",
]

obj = {
 "id": f"vert.{V}", "name": "Food, beverage and restaurants", "sector": "services",
 "summary": "Restaurants, cafés, QSR chains, cloud kitchens and aggregator orders, dhabas and nano eateries, sweet shops/bakeries/ice-cream parlours, caterers and canteens. Restaurant service is 5% without ITC (18% with ITC inside specified premises); composition restaurants 5% on turnover; ECO pays GST on aggregator orders (sec 9(5)); liquor is outside GST and billed separately with state VAT. Goods sold by weight (sweets, namkeen, cakes, ice cream) are 5%, bread/roti 0%, aerated drinks 40%.",
 "subsegments": SUB,
 "typical_roles": ["role.retailer", "role.service_provider", "role.franchisee", "role.franchisor", "role.manufacturer", "role.contractor", "role.institutional_supplier", "role.ecommerce_operator"],
 "typical_channels": ["chan.walk_in_counter", "chan.b2c_retail", "chan.marketplace", "chan.quick_commerce", "chan.d2c_website", "chan.tele_order", "chan.institutional", "chan.horeca", "chan.subscription", "chan.b2b_credit", "chan.csd_canteen"],
 "hsn_sac": HSN,
 "billing_models": ["bm.per_piece", "bm.per_head", "bm.package", "bm.weight_based", "bm.mrp_based", "bm.subscription", "bm.running_account", "bm.contract_rate", "bm.commission", "bm.prepaid_recharge"],
 "header_fields": HDR, "line_item_fields": LINE, "charge_elements": CH, "uses_universal_charges": UNIV,
 "computation_order": COMP_ORDER, "documents": DOCS, "taxes": TAXES, "compliance": COMPL,
 "scale_variations": SCALE, "role_variations": ROLES, "state_variations": STATES, "regional_terms": REG,
 "detection_signals": DET, "validation_rules": VAL, "example_invoices": EX, "edge_cases": EDGE,
 "related_verticals": ["vert.hotels_hospitality", "vert.liquor_alcobev", "vert.dairy_poultry_fisheries_meat", "vert.fmcg_distribution", "vert.kirana_general_retail", "vert.ecommerce_marketplace_seller", "vert.advertising_media_events", "vert.manpower_security_facility", "vert.tobacco_pan_masala"],
 "sources_to_verify": ["CBIC GST 2.0 rate notifications (Sep 2025) for restaurant, catering, canteen, sweets, bakery, ice cream, beverages", "Specified premises definition amendment effective 1 Apr 2025",
   "CCPA guidelines on service charge (4 Jul 2022) and Delhi HC 2025 judgment/appeal status", "FSSAI direction on licence number on bills (2021) and best-before for loose sweets (2020)",
   "CBIC circular on ice-cream parlours (2021)", "CBIC clarification on cinema F&B (55th GST Council, Dec 2024)", "State VAT rates on liquor served in bars (MH, DL, GA, KA, TN, PY)",
   "Supreme Court FHRAI v Union of India (2018) on MRP for water in hotels/restaurants", "Income-tax Act 2025 sec 393 table entries for 194C/194O equivalents"],
}
write(obj)
