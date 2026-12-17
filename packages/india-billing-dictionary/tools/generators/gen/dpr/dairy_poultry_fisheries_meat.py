from dprlib import *
V = "dairy_poultry_fisheries_meat"
def F(k): return f"fld.{V}.{k}"
def C(k): return f"chg.{V}.{k}"
def c(key, name, kind, desc, aliases, kw, methods, formula, gst, in_tv=True, **kw2):
    return ch(V, key, name, kind, desc, aliases, kw, methods, formula, gst, in_tv, **kw2)
def f(key, name, t, aliases=None, **kw2):
    return fd(V, key, name, t, aliases, **kw2)

SUB = [
 {"id": f"vert.{V}.milk_collection_coop", "name": "Village milk collection (cooperative society / private collection centre / BMC)",
  "notes": "Farmer pours milk twice a day (morning/evening shift) at a village dairy cooperative society (DCS, 'dudh mandali', 'sankalan kendra') or private dairy's collection centre. Milk is weighed/measured, sampled for fat and SNF (Milkotester/ultrasonic analyser, lactometer CLR), and priced from a rate chart. Payment every 7/10/15 days (fortnightly common) by bank/DBT with deductions.",
  "billing_specifics": ["Per-shift slip (paavti/receipt) printed by Automatic Milk Collection System (AMCS/DPMCU) with qty, fat, SNF/CLR, rate, amount",
    "Fortnightly/10-day 'milk bill' or 'payment statement' to member: total kg/litre, avg fat, avg SNF, kg fat, kg SNF, gross amount, deductions, net",
    "Two-axis rate chart (fat % × SNF %) or kg-fat (+ kg-SNF) component pricing; cow and buffalo charts differ",
    "Deductions: cattle feed (dan), mineral mixture, AI/vet charges, loan EMI, insurance premium, share capital, advance, previous dues",
    "Annual price difference/bonus ('bhav fer', 'antim bhav', dividend) paid after union's year-end",
    "State incentive (₹ per litre DBT) may be shown as a separate credit line",
    "No GST on milk procurement (fresh milk exempt; farmer unregistered; no RCM)"]},
 {"id": f"vert.{V}.dairy_processing_wholesale", "name": "Dairy plant / union / private dairy — sale to distributors, HoReCa, institutions",
  "notes": "Processed pouch milk, curd, paneer, ghee, butter, cheese, flavoured milk, ice cream, milk powder sold to super-stockists/distributors/agents with mixed-rate tax invoices.",
  "billing_specifics": ["Same invoice carries exempt (milk, loose curd), 0% (UHT milk, pre-packaged paneer), and 5% (ghee, butter, cheese, milk powder, flavoured milk, ice cream) lines",
    "Crate deposit/crate return tracking; leakage/damage (leak packets) credit; route/indent based daily billing",
    "Advance payment (cash-before-indent) model for milk agents; distributor margin per litre built into price",
    "E-invoice applies to unions/companies above ₹5 cr AATO; e-way bill mostly not needed for exempt milk (exempt goods) but needed for taxable lines over limit"]},
 {"id": f"vert.{V}.milk_retail_booth_doodhwala", "name": "Milk booth / parlour / doodhwala doorstep delivery",
  "notes": "Booth agents (Mother Dairy, Nandini, Aavin, Sudha, Verka booths) earn margin/commission per litre; doodhwalas deliver loose milk daily with a monthly card (hisaab).",
  "billing_specifics": ["Monthly milk card: day-wise ticks, litres per day, 'naga' (skipped days), rate per litre, monthly total", "Booth: MRP-based sale; agent margin ₹/litre or % from dairy; crate deposit", "Token/smart-card milk (Delhi Mother Dairy bulk vending)", "Subscription apps (Country Delight, Akshayakalpa) bill monthly with wallet top-ups"]},
 {"id": f"vert.{V}.poultry_broiler_layer", "name": "Poultry — broilers, layers, hatcheries, integrators",
  "notes": "Live birds sold per kg (broiler) at daily rate; eggs per piece/tray/100 (NECC zone rate); day-old chicks per piece; integrator–grower contract farming pays growing charges per kg live weight with FCR and mortality incentives.",
  "billing_specifics": ["Broiler sale: no. of birds, gross crate weight, empty crate tare, net live weight, rate/kg", "Egg sale per 100 / per tray of 30; NECC daily price; breakage allowance", "Integrator–grower settlement ('GC bill'): chicks placed, mortality, birds lifted, live kg, feed kg, FCR, production cost, growing charge rate, incentives/penalties", "Live birds, eggs, chicks, poultry feed exempt from GST; rearing service exempt (verify)"]},
 {"id": f"vert.{V}.fisheries_harbour", "name": "Fisheries — harbour auction, fish mandi, aquaculture, seafood export",
  "notes": "Catch auctioned at landing centre/harbour by auctioneer/commission agent per basket/box/lot; boat owner gets a 'patti' net of commission, ice, diesel advance and harbour fees; crew paid share (lay system). Aquaculture shrimp sold per count (pieces/kg) to processors.",
  "billing_specifics": ["Lot-wise auction slip: species, boxes/baskets, kg, bid rate", "Settlement to boat owner: gross − auction commission − ice − loading − harbour/landing fee − diesel/ration advance", "Shrimp sale by count grade (e.g. 40 count = 40 pcs/kg) with count-based price", "Fresh/chilled/frozen fish exempt (frozen not pre-packaged — verify); dried/salted fish 5% (verify)"]},
 {"id": f"vert.{V}.meat_shop_slaughter", "name": "Meat & chicken shops, slaughterhouses, meat processors/exporters",
  "notes": "Retail mutton/chicken/fish shops sell per kg with cutting choices; municipal slaughterhouse levies per-animal fee; exporters (buffalo meat) bill per MT frozen cartons.",
  "billing_specifics": ["Chicken: live rate vs dressed (with skin) vs skinless rate; dressing/cutting charge sometimes separate", "Mutton: curry cut, keema, chops, liver ('kaleji'), paya per piece", "Fresh meat exempt; frozen pre-packaged & labelled meat 5% (verify)", "Municipal slaughter fee per animal; meat inspection stamp"]},
 {"id": f"vert.{V}.cattle_feed_inputs", "name": "Cattle/poultry/fish feed, veterinary and AI services billed inside dairy system",
  "notes": "Unions sell cattle feed and mineral mixture to members through DCS, recovered from milk bills.",
  "billing_specifics": ["Cattle feed (2309) exempt; mineral mixture/feed supplements may be taxable (verify)", "AI per insemination charge; vet visit fee — recovered from milk bill"]},
]

HSN = [
 {"code": "0401", "description": "Fresh milk, pasteurised milk (not concentrated, no sugar), incl. pouch milk", "gst_rate_pct": 0, "notes": "Exempt (nil-rated schedule).", "confidence": "statutory"},
 {"code": "0401", "description": "UHT milk", "gst_rate_pct": 0, "notes": "Reduced from 5% to 0% under GST 2.0 (22 Sep 2025).", "confidence": "verify"},
 {"code": "0402", "description": "Milk powder, condensed milk (concentrated / sweetened)", "gst_rate_pct": 5, "notes": "Condensed milk moved 12%→5% under GST 2.0.", "confidence": "verify"},
 {"code": "0403", "description": "Curd, lassi, buttermilk, dahi — loose (not pre-packaged & labelled)", "gst_rate_pct": 0, "notes": "Exempt.", "confidence": "statutory"},
 {"code": "0403", "description": "Curd, lassi, buttermilk — pre-packaged and labelled", "gst_rate_pct": 5, "notes": "5% since 18 Jul 2022; confirm whether GST 2.0 changed it.", "confidence": "verify"},
 {"code": "0404", "description": "Whey, whey powder", "gst_rate_pct": 5, "notes": "", "confidence": "verify"},
 {"code": "0405", "description": "Butter, ghee, butter oil, dairy spreads", "gst_rate_pct": 5, "notes": "12%→5% under GST 2.0.", "confidence": "statutory"},
 {"code": "0406", "description": "Cheese", "gst_rate_pct": 5, "notes": "12%→5% under GST 2.0.", "confidence": "statutory"},
 {"code": "0406", "description": "Chena / paneer — pre-packaged and labelled", "gst_rate_pct": 0, "notes": "5%→0% under GST 2.0; loose paneer always exempt.", "confidence": "statutory"},
 {"code": "0404/0406", "description": "Khoa / mawa", "gst_rate_pct": 5, "notes": "Classification and rate vary by AAR; loose khoa may be exempt as chena-like product.", "confidence": "verify"},
 {"code": "2202 99 30", "description": "Flavoured milk / milk-based beverages", "gst_rate_pct": 5, "notes": "12%→5% under GST 2.0.", "confidence": "verify"},
 {"code": "2105", "description": "Ice cream and edible ice", "gst_rate_pct": 5, "notes": "18%→5% under GST 2.0.", "confidence": "verify"},
 {"code": "0407", "description": "Birds' eggs, in shell, fresh/preserved/cooked", "gst_rate_pct": 0, "notes": "Exempt.", "confidence": "statutory"},
 {"code": "0408", "description": "Egg yolk / egg powder (not in shell)", "gst_rate_pct": 5, "notes": "", "confidence": "verify"},
 {"code": "0105", "description": "Live poultry (fowls, ducks, turkeys), day-old chicks", "gst_rate_pct": 0, "notes": "Live animals exempt.", "confidence": "statutory"},
 {"code": "0102/0103/0104", "description": "Live cattle, buffalo, sheep, goats", "gst_rate_pct": 0, "notes": "Exempt.", "confidence": "statutory"},
 {"code": "0201-0208", "description": "Meat and edible offal, fresh or chilled", "gst_rate_pct": 0, "notes": "Exempt.", "confidence": "statutory"},
 {"code": "0201-0208", "description": "Meat, frozen, pre-packaged and labelled", "gst_rate_pct": 5, "notes": "Frozen not pre-packaged: exempt. Check post-2022 'pre-packaged and labelled' definition (Legal Metrology ≤25 kg).", "confidence": "verify"},
 {"code": "0210", "description": "Meat salted, dried, smoked (pre-packaged)", "gst_rate_pct": 5, "notes": "", "confidence": "verify"},
 {"code": "0301", "description": "Live fish, fish seed, fingerlings, prawn/shrimp seed", "gst_rate_pct": 0, "notes": "Exempt.", "confidence": "statutory"},
 {"code": "0302/0306/0307", "description": "Fish, crustaceans, molluscs — fresh or chilled", "gst_rate_pct": 0, "notes": "Exempt.", "confidence": "statutory"},
 {"code": "0303/0304", "description": "Frozen fish, fish fillets (not pre-packaged)", "gst_rate_pct": 0, "notes": "Frozen pre-packaged & labelled: 5%.", "confidence": "verify"},
 {"code": "0305", "description": "Fish dried, salted, smoked; fish meal for human use", "gst_rate_pct": 5, "notes": "Dried fish not pre-packaged — exemption position differs; confirm.", "confidence": "verify"},
 {"code": "1601/1602", "description": "Sausages, prepared/preserved meat", "gst_rate_pct": 5, "notes": "12%→5% under GST 2.0.", "confidence": "verify"},
 {"code": "1604/1605", "description": "Prepared/preserved fish, canned tuna, prawn products", "gst_rate_pct": 5, "notes": "12%→5% under GST 2.0.", "confidence": "verify"},
 {"code": "2309", "description": "Cattle feed, poultry feed, aquatic feed (incl. oil cake, bran used as feed)", "gst_rate_pct": 0, "notes": "Exempt; feed supplements/premixes may be 18%/5% — verify.", "confidence": "statutory"},
 {"code": "2301", "description": "Fish meal, meat meal (for feed)", "gst_rate_pct": 0, "notes": "Exempt when for animal feed (verify).", "confidence": "verify"},
 {"code": "0511", "description": "Bovine semen; animal products n.e.s.", "gst_rate_pct": 0, "notes": "Bovine semen exempt.", "confidence": "verify"},
 {"code": "4101/4102", "description": "Raw hides and skins (byproduct of slaughter)", "gst_rate_pct": 5, "notes": "", "confidence": "verify"},
 {"code": "2201 90 10", "description": "Ice (for fish preservation)", "gst_rate_pct": 18, "notes": "Rate after GST 2.0 to be confirmed.", "confidence": "verify"},
 {"code": "SAC 9986", "description": "Support services to animal husbandry — rearing of animals (integrator growing charges), AI, vet", "gst_rate_pct": 0, "notes": "Rearing of all life forms of animals except horses exempt; veterinary clinical services exempt (healthcare).", "confidence": "verify"},
 {"code": "SAC 9988", "description": "Job work — slaughtering, milk processing, poultry dressing on owner's material", "gst_rate_pct": 5, "notes": "Food job work 5%; slaughtering of animals exempt (verify).", "confidence": "verify"},
 {"code": "SAC 9961/9962", "description": "Commission agent / auctioneer services for milk, fish, livestock", "gst_rate_pct": 0, "notes": "Exempt if agricultural produce (milk, eggs qualify as produce of rearing animals; captured fish status unclear). Otherwise 18%.", "confidence": "verify"},
]

HDR = [
 f("society_code", "Society / collection centre code", "code", {"en": ["DCS code", "society no", "centre code", "MCC code", "BMC code"], "hi_latn": ["mandali kod", "kendra kramank"], "gu_latn": ["mandali nambar"]}, examples=["GJ-ANA-0412", "BMC-27"]),
 f("member_code", "Member / farmer / supplier code", "code", {"en": ["member no", "producer code", "supplier code", "farmer ID", "M. No."], "hi_latn": ["sadasya kramank", "sabhasad"], "mr_latn": ["sabhasad kramank"], "gu_latn": ["sabhasad naṁ", "sabhasad nambar"], "ta_latn": ["uruppinar en"], "kn_latn": ["sadasyara sankhye"]}, required=True),
 f("bill_period_from", "Payment cycle from", "date", {"en": ["period from", "from date", "cycle start"], "hi_latn": ["dinank se"]}),
 f("bill_period_to", "Payment cycle to", "date", {"en": ["period to", "to date"], "hi_latn": ["dinank tak"]}, validation="cycle is 7/10/15 days or a calendar fortnight"),
 f("cycle_type", "Payment cycle", "enum", {"en": ["pay cycle", "fortnight", "pakhwada", "dashak"]}, enum=["weekly", "10_day", "fortnightly", "monthly"]),
 f("milk_type", "Milk type / species", "enum", {"en": ["cow/buffalo", "C/B", "animal"], "hi": ["गाय", "भैंस"], "hi_latn": ["gay", "bhains", "bhens"], "mr_latn": ["gai", "mhais"], "gu_latn": ["gay", "bhens"], "ta_latn": ["pasu", "erumai"], "te_latn": ["aavu", "gede"], "kn_latn": ["hasu", "emme"], "pa_latn": ["gaan", "majh"]}, enum=["cow", "buffalo", "mixed", "goat", "camel"]),
 f("rate_chart_id", "Rate chart / price list effective date", "string", {"en": ["rate chart no", "price chart", "bhav patrak", "rate w.e.f."]}),
 f("union_name", "Milk union / dairy name", "string", {"en": ["union", "sangh", "dairy", "milk federation"]}),
 f("bank_account_last4", "Farmer bank account (masked) / DBT", "string", {"en": ["A/c no", "bank", "DBT"]}),
 f("fssai_no", "FSSAI licence / registration number", "code", {"en": ["FSSAI", "FSSAI Lic No", "FSSAI Reg"]}, validation="14 digits", required=False),
 f("route_no", "Milk route / vehicle route", "code", {"en": ["route", "route no", "tanker route", "van no"]}),
 f("harbour_name", "Harbour / landing centre / fish market", "string", {"en": ["harbour", "jetty", "landing centre", "fish market"], "ml_latn": ["harbour", "kadappuram"], "ta_latn": ["thurai mugam"], "bn_latn": ["machh arat", "ghat"]}),
 f("boat_reg_no", "Boat / vessel registration number", "code", {"en": ["boat no", "vessel no", "IND-KL-..."]}, examples=["IND-KL-02-MM-1234"]),
 f("batch_flock_no", "Flock / batch number (poultry)", "code", {"en": ["batch no", "flock no", "lot no", "shed no"]}),
 f("placement_date", "Chick placement date", "date", {"en": ["placement date", "DOC in date", "chick in"]}),
 f("lifting_date", "Bird lifting / harvest date", "date", {"en": ["lifting date", "sale date", "harvest date"]}),
 f("slaughter_licence_no", "Slaughterhouse / meat shop licence number", "code", {"en": ["slaughter licence", "meat shop licence", "municipal licence no"]}),
 f("price_zone", "Egg/broiler price zone (NECC zone, market)", "string", {"en": ["NECC zone", "zone", "market rate"]}, examples=["Namakkal", "Barwala", "Hyderabad"]),
]

LINE = [
 f("shift", "Shift (morning/evening)", "enum", {"en": ["shift", "M/E", "AM/PM", "session"], "hi": ["सुबह", "शाम"], "hi_latn": ["subah", "sham", "savere"], "mr_latn": ["sakal", "sandhyakal"], "gu_latn": ["savar", "sanj"], "ta_latn": ["kaalai", "maalai"], "te_latn": ["udayam", "saayantram"], "kn_latn": ["beligge", "sanje"], "bn_latn": ["sakal", "bikal"]}, enum=["M", "E"], required=True),
 f("collection_date", "Collection date", "date", {"en": ["date", "dt"]}, required=True),
 f("milk_qty_litre", "Milk quantity (litre)", "quantity", {"en": ["qty", "litre", "ltr", "L"], "hi_latn": ["matra", "litar"], "ta_latn": ["alavu"], "kn_latn": ["pramana"]}, unit="unit.litre"),
 f("milk_qty_kg", "Milk quantity (kg)", "quantity", {"en": ["weight", "kg", "wt"]}, unit="unit.kilogram", validation="kg ≈ litre × 1.028–1.032 (density); societies using weighing scale bill in kg"),
 f("fat_pct", "Fat %", "percent", {"en": ["fat", "FAT%", "F"], "hi": ["फैट", "चिकनाई"], "hi_latn": ["phat", "fat", "chiknai"], "mr_latn": ["phat", "snigdhansh"], "gu_latn": ["fat"], "ta_latn": ["kozhuppu"], "te_latn": ["venna shatam", "fat"], "kn_latn": ["kobbu"]}, required=True, validation="cow 3.0–6.0, buffalo 5.0–10.0; FSSAI minimums vary by state"),
 f("snf_pct", "SNF % (solids-not-fat)", "percent", {"en": ["SNF", "S.N.F.", "solids not fat"], "hi_latn": ["esenef", "snf"], "ta_latn": ["kozhuppu illa thinmam"]}, validation="typical 7.5–9.5; SNF = CLR/4 + 0.21×fat + 0.36 (ISI formula, verify) ±0.1"),
 f("clr", "Corrected lactometer reading (CLR)", "number", {"en": ["CLR", "LR", "lacto", "degree", "density"], "hi_latn": ["degree", "digree", "lacto"], "mr_latn": ["degree"]}, validation="typical 24–32 (cow), 28–34 (buffalo) at 27°C"),
 f("water_pct", "Added water %", "percent", {"en": ["water", "added water", "AW%"]}, validation="> 0 triggers rejection/penalty"),
 f("kg_fat", "Kg fat", "quantity", {"en": ["kg fat", "fat kg", "KGF"], "gu_latn": ["fat kilo"]}, unit="unit.kilogram", validation="kg_fat = milk_kg × fat_pct/100 (±0.001)"),
 f("kg_snf", "Kg SNF", "quantity", {"en": ["kg SNF", "KGS"]}, unit="unit.kilogram", validation="kg_snf = milk_kg × snf_pct/100"),
 f("rate_per_litre", "Rate per litre / kg", "money", {"en": ["rate", "bhav", "price/L", "rate/kg"], "hi_latn": ["bhav", "dar", "rate"], "mr_latn": ["dar", "bhav"], "gu_latn": ["bhav"], "ta_latn": ["vilai"], "te_latn": ["dhara"], "kn_latn": ["dara", "bele"], "bn_latn": ["dam", "dor"]}, required=True),
 f("rate_per_kg_fat", "Rate per kg fat", "money", {"en": ["kg fat rate", "fat rate", "rate/kg fat"], "gu_latn": ["fat no bhav"]}),
 f("rate_per_kg_snf", "Rate per kg SNF", "money", {"en": ["SNF rate", "rate/kg SNF"]}),
 f("line_amount", "Amount", "money", {"en": ["amount", "amt", "rs"], "hi_latn": ["rakam", "rashi"], "mr_latn": ["rakkam"], "gu_latn": ["rakam"], "ta_latn": ["thogai"], "te_latn": ["motham"], "kn_latn": ["motta"]}, required=True),
 f("species", "Species / item (fish, meat, bird)", "string", {"en": ["item", "variety", "species"], "bn_latn": ["maachh", "ilish", "rui", "katla"], "ml_latn": ["mathi", "ayala", "chemmeen"], "ta_latn": ["vanjaram", "sankara", "era"], "mr_latn": ["paplet", "surmai", "bangda", "kolambi"]}),
 f("no_of_birds", "Number of birds", "quantity", {"en": ["birds", "nos", "count", "pcs"], "hi_latn": ["murgi sankhya", "nag"]}, unit="unit.piece"),
 f("gross_weight_kg", "Gross weight incl. crates/baskets", "quantity", {"en": ["gross wt", "G.Wt", "total wt"]}, unit="unit.kilogram"),
 f("tare_weight_kg", "Tare (empty crate / basket / box / ice)", "quantity", {"en": ["tare", "crate wt", "empty", "less crate", "box wt"], "hi_latn": ["khali crate", "bardana"]}, unit="unit.kilogram"),
 f("net_live_weight_kg", "Net live weight", "quantity", {"en": ["net wt", "live wt", "N.Wt"]}, unit="unit.kilogram", validation="gross − tare (±0.05 kg per crate)"),
 f("avg_bird_weight_kg", "Average bird weight", "number", {"en": ["avg wt", "ABW", "average body weight"]}, validation="net_live_weight / birds; broiler 1.8–2.6 kg"),
 f("fcr", "Feed conversion ratio", "number", {"en": ["FCR", "feed conversion"]}, validation="feed_kg / live_kg; broiler 1.45–1.90"),
 f("mortality_pct", "Mortality %", "percent", {"en": ["mortality", "mort%", "deaths"], "ta_latn": ["irappu"]}, validation="(placed − lifted − shortage)/placed × 100"),
 f("egg_count", "Egg count / trays", "quantity", {"en": ["eggs", "trays", "per 100", "dozen"], "hi_latn": ["anda", "ande", "tray"], "ta_latn": ["muttai"], "te_latn": ["guddu", "kodi guddu"], "kn_latn": ["motte"], "bn_latn": ["dim"], "ml_latn": ["mutta"], "mr_latn": ["anda", "andi"]}, unit="unit.piece", validation="tray = 30 eggs"),
 f("count_grade", "Shrimp/prawn count grade (pieces per kg)", "string", {"en": ["count", "cnt", "pcs/kg", "U/10"]}, examples=["30", "40", "60", "100"]),
 f("boxes_baskets", "Boxes / baskets / crates / lots", "quantity", {"en": ["box", "basket", "crate", "tub", "lot", "peti"], "ml_latn": ["kotta", "petti"], "ta_latn": ["koodai", "petti"], "bn_latn": ["jhuri", "jhaka", "peti"], "mr_latn": ["topli", "patila"]}, unit="unit.box"),
 f("cut_type", "Meat cut / dressing type", "enum", {"en": ["cut", "type", "skinless", "with skin", "curry cut", "boneless", "keema"], "hi_latn": ["bina khaal", "khal sahit", "kima", "boti", "chaanp", "kaleji", "paya"], "ta_latn": ["kari", "elumbu illa"], "te_latn": ["mamsam", "boneless"]}, enum=["live", "with_skin", "skinless", "curry_cut", "boneless", "keema", "offal", "whole_dressed"]),
 f("gst_rate_line", "GST rate on line", "percent", {"en": ["GST%", "tax%"]}, enum=["0", "5", "18"]),
 f("hsn_line", "HSN code", "code", {"en": ["HSN"]}),
 f("mrp_per_unit", "MRP per pack", "money", {"en": ["MRP"]}),
 f("crates_issued_returned", "Crates issued / returned", "quantity", {"en": ["crates out", "crates in", "crate balance", "trays issued"]}, unit="unit.piece"),
 f("feed_qty_kg", "Feed issued/consumed (kg/bags)", "quantity", {"en": ["feed", "dana", "dan bags", "feed bags"], "hi_latn": ["dana", "khal", "pashu aahar"], "gu_latn": ["dan", "khan"], "mr_latn": ["pashukhadya", "pend"], "ta_latn": ["theevanam"], "kn_latn": ["pashu ahara"]}, unit="unit.kilogram"),
]

CH = [
 # base values
 c("milk_value", "Milk value (gross milk amount)", "base_value", "Value of milk supplied in the cycle: Σ over shifts of qty × rate(fat, SNF).",
   {"en": ["milk amount", "gross amount", "dudh rakam", "total amount", "payable"], "hi": ["दूध राशि", "दूध रकम"], "hi_latn": ["doodh rakam", "dudh rashi", "kul rakam"], "gu": ["દૂધ રકમ"], "gu_latn": ["dudh rakam", "dudh na paisa"], "mr": ["दूध बिल रक्कम"], "mr_latn": ["dudh bill rakkam"], "pa_latn": ["dudh di rakam"], "ta": ["பால் தொகை"], "ta_latn": ["paal thogai"], "te_latn": ["paala motham", "paalu dabbulu"], "kn_latn": ["haalina motta", "haalu bill"], "bn_latn": ["dudher dam"], "ml_latn": ["paal vila"]},
   ["milk amount", "gross amount", "dudh", "total ltr", "avg fat"], ["calc.formula", "calc.per_volume", "calc.per_weight"],
   "Σ shift_qty × rate(fat,snf)  |  kg_fat × rate_per_kg_fat + kg_snf × rate_per_kg_snf", "exempt", True,
   regex=["(?i)milk\\s*(amt|amount|value)", "(?i)\\bavg\\.?\\s*fat\\b"], co=[F("fat_pct"), F("snf_pct"), F("member_code")], basis=F("milk_qty_litre"),
   rng={"INR_per_litre_cow": [30, 45], "INR_per_litre_buffalo": [45, 70], "INR_per_kg_fat": [700, 950]},
   hsn="0401", itc="not_applicable", tnotes="Purchase of fresh milk from farmers — exempt, no RCM, no GST on bill.", conf="statutory",
   roles=["role.farmer_producer", "role.cooperative_society"], ledger="Purchases — Milk", side="dr", printed=["gross amount", "total amount"]),
 c("fat_value", "Fat value (kg fat × fat rate)", "base_value", "Component pricing: kilograms of fat × rupees per kg fat. Gujarat/Punjab unions publish price as ₹ per kg fat.",
   {"en": ["fat value", "kg fat amount", "fat amt"], "gu_latn": ["fat kimat", "fat na bhav"], "pa_latn": ["fat da mul"], "hi_latn": ["fat mulya"]},
   ["kg fat", "fat rate", "rate/kg fat"], ["calc.per_weight"], "kg_fat × rate_per_kg_fat", "exempt", True,
   regex=["(?i)kg\\.?\\s*fat", "(?i)rs\\.?\\s*/\\s*kg\\s*fat"], co=[F("kg_fat"), F("rate_per_kg_fat")], basis=F("kg_fat"), rng={"INR_per_kg_fat": [700, 950]}, conf="regional_practice", states=["state.GJ", "state.PB", "state.HR", "state.RJ", "state.MP"]),
 c("snf_value", "SNF value (kg SNF × SNF rate)", "base_value", "Second axis of two-axis pricing: kg SNF × ₹/kg SNF (NDDB-recommended 2-axis; ratio fat:SNF price often ~ 60:40 or 2:1 per kg).",
   {"en": ["SNF value", "kg SNF amount"], "hi_latn": ["snf mulya"]}, ["kg snf", "snf rate"], ["calc.per_weight"], "kg_snf × rate_per_kg_snf", "exempt", True,
   co=[F("kg_snf"), F("rate_per_kg_snf")], basis=F("kg_snf"), rng={"INR_per_kg_snf": [200, 450]}, conf="verify"),
 c("rate_chart_rate", "Rate from two-axis chart (base + fat/SNF steps)", "base_value", "Per-litre rate read from a fat × SNF matrix: base rate at reference quality (e.g. cow 3.5/8.5) ± step per 0.1 fat and per 0.1 SNF. Below-minimum SNF often carries a steeper cut.",
   {"en": ["rate chart", "bhav chart", "price chart", "rate as per chart"], "hi_latn": ["bhav patrak", "dar talika"], "mr_latn": ["dar patrak", "dudh dar"], "ta_latn": ["vilai pattiyal"], "kn_latn": ["dara pattike"], "te_latn": ["dhara patti"]},
   ["rate chart", "3.5/8.5", "base rate", "6.0/9.0"], ["calc.formula", "calc.tiered"],
   "rate = base + (fat − fat_ref)/0.1 × fat_step + (snf − snf_ref)/0.1 × snf_step", "exempt", True,
   regex=["(?i)\\b3\\.5\\s*/\\s*8\\.5\\b", "(?i)\\b6\\.0?\\s*/\\s*9\\.0?\\b"], rng={"fat_step_INR_per_0.1": [0.2, 0.6], "snf_step_INR_per_0.1": [0.2, 1.0]}, conf="regional_practice",
   edge=["Maharashtra govt notifies minimum cow milk price at 3.5/8.5 reference; chart steps vary per dairy (verify current notified price)."]),
 c("dairy_product_value", "Dairy product sale value (pouch milk, ghee, paneer, butter…)", "base_value", "Taxable/exempt value of processed dairy goods on a sale invoice; rate per line by HSN.",
   {"en": ["ghee", "butter", "paneer", "curd", "dahi", "milk pouch", "lassi", "chaas", "cheese"], "hi_latn": ["ghee", "makkhan", "paneer", "dahi", "chhachh", "matha"], "gu_latn": ["ghee", "makhan", "dahi", "chhash"], "mr_latn": ["tup", "loni", "dahi", "tak"], "ta_latn": ["nei", "vennai", "thayir", "mor"], "te_latn": ["neyyi", "venna", "perugu", "majjiga"], "kn_latn": ["tuppa", "benne", "mosaru", "majjige"], "ml_latn": ["neyyu", "vennai", "thairu", "moru"], "bn_latn": ["ghee", "makhon", "doi", "ghol"], "pa_latn": ["ghyo", "makhan", "dahi", "lassi"]},
   ["ghee", "butter", "paneer", "dahi", "curd", "lassi", "UHT"], ["calc.per_unit", "calc.per_weight", "calc.back_calculated_from_mrp"], "qty × rate (rate = MRP − distributor/retailer margin, ex-GST)", "own_rate", True,
   hsn="0401-0406, 2105, 2202", tnotes="0% milk/UHT/paneer; 5% ghee/butter/cheese/milk powder/flavoured milk/ice cream; pre-packaged curd 5% (verify).", conf="statutory", roles=["role.manufacturer", "role.cooperative_society", "role.distributor", "role.retailer"]),
 c("live_bird_value", "Live bird value (net live kg × rate)", "base_value", "Broiler/desi birds sold live per kg at the day's rate (trader/paper rate, e.g. 'Hyderabad live').",
   {"en": ["live rate", "broiler live", "live wt amount", "farm rate"], "hi_latn": ["zinda murga", "live bhav", "jinda"], "te_latn": ["live kodi rate", "bratuku kodi"], "ta_latn": ["uyir kozhi", "pannai vilai"], "mr_latn": ["jivant kombdi"], "bn_latn": ["jyanto murgi"], "kn_latn": ["jeevantha koli"]},
   ["live", "broiler", "birds", "crate"], ["calc.per_weight"], "net_live_weight_kg × rate_per_kg", "exempt", True,
   co=[F("no_of_birds"), F("net_live_weight_kg")], basis=F("net_live_weight_kg"), rng={"INR_per_kg_live": [70, 160]}, hsn="0105", conf="statutory"),
 c("egg_value", "Egg value (per 100 / tray / dozen)", "base_value", "Eggs priced per 100 off the NECC zone rate (± trader margin); retail per tray (30) or dozen or piece.",
   {"en": ["eggs", "per 100", "tray", "NECC rate"], "hi_latn": ["ande", "anda", "sau ande"], "ta_latn": ["muttai"], "te_latn": ["kodi gudlu"], "kn_latn": ["motte"], "bn_latn": ["dim"], "mr_latn": ["andi"], "ml_latn": ["mutta"], "gu_latn": ["inda"]},
   ["eggs", "tray", "NECC", "per 100"], ["calc.per_piece", "calc.per_unit"], "eggs/100 × rate_per_100  |  trays × rate_per_tray", "exempt", True,
   regex=["(?i)necc", "(?i)per\\s*100\\s*eggs?"], basis=F("egg_count"), rng={"INR_per_100": [400, 700]}, hsn="0407", conf="statutory"),
 c("fish_lot_value", "Fish lot / auction value", "base_value", "Highest bid per box/basket/kg for a lot at harbour or fish mandi.",
   {"en": ["lot amount", "bid", "auction value", "sale value"], "ml_latn": ["lelam thuka", "lelam"], "ta_latn": ["yelam thogai", "ellam"], "bn_latn": ["daak", "nilam"], "mr_latn": ["lilav"], "te_latn": ["velam"], "kn_latn": ["haraju"], "gu_latn": ["hraaj", "harraj"], "hi_latn": ["boli", "nilami"]},
   ["lot", "bid", "auction", "box", "basket"], ["calc.per_weight", "calc.per_container"], "boxes × rate_per_box  |  kg × rate_per_kg", "exempt", True, hsn="0302", conf="statutory", roles=["role.auctioneer", "role.commission_agent", "role.wholesaler"]),
 c("meat_value", "Meat / chicken retail value", "base_value", "Per-kg sale by cut; chicken quoted as live / with-skin / skinless rates.",
   {"en": ["mutton", "chicken", "skinless", "with skin", "boneless", "keema", "beef", "pork"], "hi_latn": ["gosht", "murga", "bakra", "bade ka", "chhote ka", "kima", "kaleji"], "ur_latn": ["gosht", "qeema"], "ta_latn": ["aatu kari", "kozhi kari", "maatu kari"], "te_latn": ["mamsam", "kodi koora", "mutton"], "kn_latn": ["mamsa", "koli", "kuri mamsa"], "ml_latn": ["irachi", "kozhi", "pothu irachi"], "bn_latn": ["mangsho", "khasir mangsho", "murgir mangsho"], "mr_latn": ["mutton", "kombdi", "khima"], "pa_latn": ["meat", "murga"]},
   ["mutton", "chicken", "skinless", "keema", "kg"], ["calc.per_weight", "calc.per_piece"], "kg × rate_per_kg(cut)", "exempt", True,
   neg=["chicken biryani", "butter chicken", "tikka"], rng={"INR_per_kg_mutton": [600, 1100], "INR_per_kg_chicken_skinless": [200, 340]}, hsn="0207", tnotes="Fresh/chilled exempt; frozen pre-packaged labelled 5% (verify).", conf="statutory"),
 c("growing_charge", "Growing charges (integrator → grower)", "base_value", "Contract farming fee paid by integrator to grower per kg live weight lifted; integrator supplies chicks, feed, medicines; grower provides shed, labour, litter, power.",
   {"en": ["growing charges", "GC", "rearing charges", "grower payment", "GC rate"], "ta_latn": ["valarppu kooli", "GC"], "te_latn": ["penchina charges"], "hi_latn": ["palan shulk"], "mr_latn": ["sangopan khara"]},
   ["growing charge", "GC", "FCR", "production cost"], ["calc.per_weight", "calc.formula"], "live_kg_lifted × (base_gc + FCR incentive + mortality incentive − penalties)", "exempt", True,
   regex=["(?i)\\bG\\.?C\\.?\\s*(rate|amt|bill)", "(?i)production\\s*cost"], co=[F("fcr"), F("mortality_pct"), F("batch_flock_no")], basis=F("net_live_weight_kg"), rng={"INR_per_kg": [5, 12]},
   hsn="9986", itc="not_applicable", tnotes="Rearing of animals (other than horses) — exempt support service to animal husbandry (verify entry). TDS 194C applied by many integrators (verify).", conf="verify", roles=["role.principal", "role.job_worker"]),
 # incentives / credits
 c("fcr_incentive", "FCR incentive / penalty", "adjustment", "Bonus per kg when actual FCR beats standard; deduction when worse.",
   {"en": ["FCR incentive", "FCR bonus", "FCR penalty", "feed efficiency bonus"]}, ["FCR incentive", "FCR bonus"], ["calc.formula"], "(std_fcr − actual_fcr)/0.01 × incentive_per_0.01 × live_kg", "exempt", True, rng={"INR_per_kg_per_0.01": [0.05, 0.3]}, conf="regional_practice"),
 c("mortality_incentive", "Mortality incentive / excess mortality recovery", "adjustment", "Bonus if mortality below norm (e.g. < 5%); recovery at chick+feed cost for mortality above norm or missing birds (shortage).",
   {"en": ["mortality bonus", "excess mortality", "shortage birds recovery"], "ta_latn": ["irappu kazhivu"]}, ["mortality", "shortage birds"], ["calc.formula", "calc.per_piece"], "if mort% < norm: live_kg × bonus  else: (excess_birds × cost_per_bird)", "exempt", True, conf="regional_practice"),
 c("quality_incentive", "Quality / bonus incentive (milk)", "adjustment", "Extra paise per litre for clean milk, BMC chilling at village, low SCC, or high SNF; union bonus.",
   {"en": ["quality incentive", "bonus", "incentive", "chilling incentive"], "hi_latn": ["protsahan rashi", "bonus"], "gu_latn": ["protsahan"], "mr_latn": ["protsahan", "anudan"]},
   ["incentive", "bonus", "quality bonus"], ["calc.per_volume", "calc.flat"], "litres × incentive_per_litre", "exempt", True, rng={"INR_per_litre": [0.1, 2]}),
 c("state_milk_incentive", "State government milk incentive (DBT ₹/litre)", "adjustment", "State subsidy to dairy farmers per litre supplied to cooperatives (e.g. Karnataka, Rajasthan, Maharashtra, Tamil Nadu schemes); may be paid by DBT separately but often shown on statement.",
   {"en": ["govt incentive", "subsidy", "protsahan", "DBT incentive", "Ksheera incentive"], "kn_latn": ["protsaha dhana", "ksheera dhare"], "hi_latn": ["sarkari protsahan", "anudan"], "mr_latn": ["shasan anudan"], "ta_latn": ["arasu oodhavi thogai"]},
   ["incentive", "subsidy", "DBT", "per litre incentive"], ["calc.per_volume"], "eligible_litres × ₹/litre (cow milk min quality often required)", "outside_scope", False,
   rng={"INR_per_litre": [2, 7]}, tnotes="Government subsidy to farmer — not consideration for supply; not in sale value.", conf="verify", states=["state.KA", "state.RJ", "state.MH", "state.TN", "state.TS", "state.PB"]),
 c("price_difference_bonus", "Annual price difference / bonus ('bhav fer', dividend)", "adjustment", "Year-end additional price paid by DCS/union to members in proportion to milk value supplied (plus dividend on share capital).",
   {"en": ["price difference", "bonus", "dividend", "final price"], "gu": ["ભાવ ફેર"], "gu_latn": ["bhav fer", "bhav pher", "antim bhav"], "hi_latn": ["bhav antar", "lābhansh"], "mr_latn": ["dar farak", "rebet", "rebate"], "ta_latn": ["oodhiya vithiyasam", "bonus"]},
   ["bhav fer", "price difference", "dividend", "bonus"], ["calc.percent_of_base", "calc.per_weight"], "annual_milk_value × pct  |  annual_kg_fat × ₹/kg fat", "exempt", True, rng={"pct_of_annual_value": [2, 15]}, conf="regional_practice", states=["state.GJ", "state.MH", "state.RJ"]),
 # deductions in farmer bills
 c("cattle_feed_recovery", "Cattle feed recovery (dan / pashu aahar)", "deduction", "Value of cattle feed bags issued on credit to member, recovered from milk bill.",
   {"en": ["cattle feed", "feed", "dan", "Amul Dan", "Nandini feed"], "hi": ["पशु आहार", "दाना"], "hi_latn": ["pashu aahar", "dana", "khal", "binola khal"], "gu": ["દાણ"], "gu_latn": ["dan", "daan", "khan"], "mr_latn": ["pashukhadya", "pend", "sarki"], "pa_latn": ["feed", "khal", "wanda"], "ta_latn": ["theevanam", "kalnadai theevanam"], "te_latn": ["dana", "pasugrasam"], "kn_latn": ["pashu ahara", "hindi"], "bn_latn": ["gobadi khadya", "khol"], "ml_latn": ["kalitheetta"]},
   ["cattle feed", "dan", "feed", "bags"], ["calc.per_unit"], "bags × rate_per_bag", "not_applicable", False, co=[F("feed_qty_kg")], rng={"INR_per_50kg_bag": [1100, 1700]},
   tnotes="Feed itself exempt (2309); this line is recovery of a separate sale.", conf="common_practice"),
 c("mineral_mixture_recovery", "Mineral mixture / supplements recovery", "deduction", "Mineral mixture, calcium, bypass fat, deworming tablets issued by society, recovered.",
   {"en": ["mineral mixture", "calcium", "supplement", "bypass protein"], "hi_latn": ["khanij mishran"], "gu_latn": ["minral mixar"], "mr_latn": ["khanij mishran"]},
   ["mineral mixture", "calcium"], ["calc.per_unit"], "qty × rate", "not_applicable", False, tnotes="Underlying supply may be taxable (feed supplement 18%?) — verify.", conf="verify"),
 c("ai_vet_charges", "AI / veterinary / first-aid charges", "deduction", "Artificial insemination per attempt, vet visit fee, medicine — recovered from milk bill.",
   {"en": ["AI charges", "insemination", "vet", "doctor visit", "treatment"], "hi_latn": ["kritrim garbhadhan", "AI fees", "dawai", "doctor fees"], "gu_latn": ["bijdan", "AI fee"], "mr_latn": ["kritrim retan", "upchar"], "ta_latn": ["seyarkai karuvootal"], "kn_latn": ["kritaka garbha"]},
   ["AI", "insemination", "vet", "treatment"], ["calc.per_piece", "calc.flat"], "attempts × rate + medicine actuals", "not_applicable", False, rng={"INR_per_AI": [20, 300]}, tnotes="Veterinary services exempt; AI support service exempt (verify).", conf="verify"),
 c("loan_emi_recovery", "Loan / EMI recovery (cattle loan, KCC)", "deduction", "Installment of cattle purchase loan, bank KCC, society advance — deducted under tripartite arrangement.",
   {"en": ["loan", "EMI", "installment", "bank recovery", "KCC"], "hi_latn": ["karz", "rin", "kisht"], "gu_latn": ["lon hapto", "hafto"], "mr_latn": ["karj hapta", "hapta"], "ta_latn": ["kadan thavanai"], "te_latn": ["appu kistee"], "kn_latn": ["saala kantu"], "bn_latn": ["rin kisti"], "pa_latn": ["karza kisht"]},
   ["loan", "EMI", "installment", "hafto"], ["calc.flat"], "fixed EMI per cycle", "not_applicable", False),
 c("insurance_premium_recovery", "Cattle / member insurance premium", "deduction", "Cattle insurance or group insurance premium share recovered.",
   {"en": ["insurance", "premium", "cattle insurance", "pashu bima"], "hi_latn": ["pashu bima", "bima"], "gu_latn": ["vimo", "pashu vimo"], "mr_latn": ["vima"], "ta_latn": ["kaapeedu"], "kn_latn": ["vime"]},
   ["insurance", "premium", "bima", "vimo"], ["calc.flat", "calc.per_volume"], "flat per cycle or paise per litre", "not_applicable", False),
 c("share_capital_deduction", "Share capital / membership deduction", "deduction", "Paise per litre or flat towards share money in the cooperative until share target reached.",
   {"en": ["share", "share capital", "membership", "share money"], "hi_latn": ["ansh pooji", "share rakam"], "gu_latn": ["sher fal", "share"], "mr_latn": ["bhag bhandval"], "ta_latn": ["pangu thogai"]},
   ["share", "share capital"], ["calc.per_volume", "calc.flat"], "litres × paise or flat", "not_applicable", False, ledger="Members' share capital", side="cr"),
 c("society_fund_deduction", "Society development / welfare fund (paise per litre)", "deduction", "Village society development fund, welfare board contribution (e.g. Kerala Dairy Farmers Welfare Fund), building fund.",
   {"en": ["development fund", "welfare fund", "building fund", "kshemanidhi"], "ml_latn": ["kshema nidhi", "kshemanidhi"], "hi_latn": ["vikas nidhi", "kalyan kosh"], "gu_latn": ["vikas fand"]},
   ["welfare fund", "development fund", "kshemanidhi"], ["calc.per_volume", "calc.percent_of_base"], "litres × paise  |  milk_value × pct", "not_applicable", False, conf="verify", states=["state.KL", "state.GJ", "state.KA"]),
 c("advance_recovery", "Advance / previous dues recovery", "deduction", "Cash advance (upad), festival advance or overpaid amount recovered.",
   {"en": ["advance", "previous due", "adv recovery"], "hi_latn": ["upad", "agrim", "pichhla baki"], "gu_latn": ["upad", "agaau"], "mr_latn": ["uchal", "agau"], "ta_latn": ["munpanam"], "te_latn": ["advance", "baaki"], "kn_latn": ["mungada"], "bn_latn": ["agrim", "dadon"]},
   ["advance", "upad", "previous balance"], ["calc.flat"], "outstanding advance (fully or EMI)", "not_applicable", False),
 c("transport_route_deduction", "Transport / chilling charges deduction", "deduction", "Paise per litre deducted by private dairies/agents for carrying milk to chilling centre or BMC chilling costs.",
   {"en": ["transport", "chilling charge", "vahatuk", "route charge"], "hi_latn": ["bhada", "dhulai"], "mr_latn": ["vahatuk khara"], "kn_latn": ["sagane"]},
   ["transport", "chilling"], ["calc.per_volume"], "litres × paise_per_litre", "not_applicable", False, rng={"INR_per_litre": [0.2, 1.5]}),
 c("sour_rejected_milk", "Sour / curdled / rejected milk", "deduction", "Milk failing COB/alcohol test or adulteration test is rejected (zero value) or bought at low 'sour milk' rate.",
   {"en": ["rejected", "sour", "COB fail", "curdled", "khatta"], "hi_latn": ["khatta doodh", "fata doodh", "wapas"], "mr_latn": ["nasalel dudh", "aambat"], "ta_latn": ["pulippu paal"], "kn_latn": ["hulida haalu"], "gu_latn": ["khatu dudh"]},
   ["rejected", "sour", "COB"], ["calc.per_volume", "calc.manual"], "rejected_litres × (rate − sour_rate)", "not_applicable", False),
 c("adulteration_penalty", "Adulteration / added-water penalty", "deduction", "Fine or price cut when water, urea, starch, sugar or detergent found; may lead to suspension.",
   {"en": ["penalty", "adulteration fine", "water penalty"], "hi_latn": ["milavat jurmana", "dand", "pani milawat"], "gu_latn": ["dand"], "mr_latn": ["bhesal dand"]},
   ["penalty", "adulteration", "water"], ["calc.flat", "calc.per_volume"], "flat fine or litres × cut", "not_applicable", False),
 c("booth_margin", "Milk booth / agent margin (commission)", "discount", "Per-litre margin to booth/agent built into dealer price or paid as commission per litre/crate.",
   {"en": ["agent margin", "booth commission", "dealer margin", "commission per litre"], "hi_latn": ["commission", "margin", "kamishan"], "kn_latn": ["dalali"], "ta_latn": ["kazhivu", "commission"]},
   ["booth", "agent margin", "commission per litre"], ["calc.per_volume", "calc.percent_of_base"], "litres × ₹/litre  |  MRP × pct", "follows_principal", True,
   rng={"INR_per_litre": [1, 3.5]}, tnotes="If structured as commission for selling milk on dairy's behalf: agri-produce commission exemption may apply (verify); most dairies sell outright to agents (margin = discount).", conf="verify", roles=["role.retailer", "role.distributor"]),
 c("crate_deposit", "Crate / tray / can deposit", "deposit", "Refundable deposit per plastic crate, egg tray, milk can or fish box issued.",
   {"en": ["crate deposit", "tray deposit", "can deposit", "box deposit"], "hi_latn": ["crate jama", "jamanat"], "ta_latn": ["petti deposit"], "kn_latn": ["crate tevani"]},
   ["crate deposit", "tray deposit"], ["calc.per_piece"], "crates × deposit_per_crate", "outside_scope", False, rng={"INR_per_crate": [100, 400]}, tnotes="Refundable deposit is not consideration until forfeited (verify).", conf="verify"),
 c("leak_damage_credit", "Leak / damaged packet credit", "adjustment", "Credit to agent for leaking pouches/broken eggs/spoiled curd as per allowed % (e.g. 0.1–0.5%).",
   {"en": ["leakage", "leak packets", "damage", "breakage", "spoiled"], "hi_latn": ["leak", "tuta", "kharab"], "ta_latn": ["udaivu"], "kn_latn": ["sorike"]},
   ["leakage", "breakage", "damage credit"], ["calc.percent_of_base", "calc.per_piece"], "min(actual_leak, allowance_pct × qty) × rate", "follows_principal", True),
 # poultry specifics
 c("chick_value", "Day-old chick (DOC) value", "base_value", "Hatchery sale of chicks per piece; integrators charge chick cost into production cost.",
   {"en": ["DOC", "chicks", "day old chick", "chick rate"], "hi_latn": ["chooze", "chuja"], "ta_latn": ["kunju"], "te_latn": ["pilla"], "kn_latn": ["mari"], "bn_latn": ["chhana"]},
   ["DOC", "chicks", "chick rate"], ["calc.per_piece"], "chicks × rate_per_chick (+ free 2% extra chicks)", "exempt", True, rng={"INR_per_chick": [20, 55]}, hsn="0105", conf="statutory"),
 c("free_extra_chicks", "Free extra chicks / mortality cover", "informational", "Hatcheries supply 1–3% extra chicks free to cover transit mortality.",
   {"en": ["free chicks", "extra chicks", "2% free"]}, ["free", "extra chicks"], ["calc.percent_of_base"], "ordered × pct", "not_applicable", False),
 c("crate_tare_less", "Crate / basket tare deduction", "deduction", "Weight of empty crates/baskets/boxes and (for fish) ice deducted to arrive at net weight.",
   {"en": ["less crate", "tare", "empty crate", "box less", "ice less"], "hi_latn": ["khali crate kam", "tare", "barfi kam"], "ta_latn": ["petti kazhivu", "ice kazhivu"], "bn_latn": ["jhuri bad", "baraf bad"], "ml_latn": ["kotta kurachu"]},
   ["tare", "less crate", "empty"], ["calc.per_weight"], "crates × crate_wt (+ ice allowance kg)", "not_applicable", False, co=[F("gross_weight_kg"), F("tare_weight_kg")]),
 c("shrink_weight_loss", "Weight shrink / transit loss allowance", "deduction", "Broiler lifting: 1–2% shrink allowance for weighing at farm vs delivery; fish: ice melt/water allowance.",
   {"en": ["shrink", "shrinkage", "weight loss", "sukh"], "hi_latn": ["sukhi", "ghatti"], "ta_latn": ["edai kuraivu"]},
   ["shrink", "weight loss"], ["calc.percent_of_base"], "net_kg × shrink_pct", "not_applicable", False, rng={"pct": [0.5, 3]}),
 # fisheries
 c("auction_commission", "Auction / commission agent charges (fish, livestock)", "deduction", "Commission retained by auctioneer/commission agent (tharakan, arathdar) from boat owner/farmer sale proceeds.",
   {"en": ["commission", "auction charges", "tharagu", "lelam commission"], "ml_latn": ["tharakan commission", "lelam kooli", "tharagu"], "ta_latn": ["yelam kamishan", "tharagu"], "bn_latn": ["arat commission", "aratdari", "dasturi"], "mr_latn": ["dalali", "adat"], "te_latn": ["dalali", "commission"], "kn_latn": ["dalali"], "hi_latn": ["aadhat", "dalali", "commission"], "gu_latn": ["dalali"]},
   ["commission", "tharagu", "dalali", "auction charges"], ["calc.percent_of_base"], "gross_lot_value × commission_pct", "own_rate", False,
   rng={"pct": [3, 10]}, hsn="9961", tnotes="If the produce counts as 'agricultural produce', commission agent services exempt; captured fish may not qualify (rearing condition) → 18% (verify). Kerala regulates auctioneer fee by statute (verify %).", conf="verify", roles=["role.auctioneer", "role.commission_agent"], ledger="Commission paid", side="dr"),
 c("ice_charges", "Ice charges", "charge", "Ice blocks/flake ice per block or per tonne for preserving catch; recovered from boat owner or charged to buyer.",
   {"en": ["ice", "ice block", "flake ice"], "hi_latn": ["barf", "baraf"], "bn_latn": ["baraf"], "ml_latn": ["ice", "ais"], "ta_latn": ["ice katti", "panikatti"], "mr_latn": ["barf"], "te_latn": ["ice gadda"], "kn_latn": ["manjugadde"]},
   ["ice", "barf", "ice block"], ["calc.per_unit", "calc.per_weight"], "blocks × rate_per_block", "own_rate", True, rng={"INR_per_block_50kg": [40, 150]}, hsn="2201", tnotes="Ice is a taxable good (18%? verify after GST 2.0); when bundled into fish sale price, follows principal (exempt).", conf="verify"),
 c("harbour_landing_fee", "Harbour / landing / berthing fee", "charge", "Fishing harbour management society / port fee per boat landing or per box.",
   {"en": ["harbour fee", "landing fee", "berthing", "toll", "jetty fee"], "ml_latn": ["harbour fee"], "ta_latn": ["thurai kattanam"], "mr_latn": ["bandar shulk", "dhakka fee"], "bn_latn": ["ghat kharach"]},
   ["harbour fee", "landing fee", "berthing"], ["calc.flat", "calc.per_container"], "per boat landing or per box", "own_rate", False, rate=18, tnotes="Port/harbour services generally 18% unless levied as a sovereign fee by govt body (verify).", conf="verify"),
 c("diesel_ration_advance", "Diesel / ration advance (boat)", "deduction", "Agent's advance for diesel, ice, rations for the trip, recovered from catch value.",
   {"en": ["diesel advance", "ration", "trip advance"], "ml_latn": ["diesel munkoor"], "ta_latn": ["diesel munpanam"], "bn_latn": ["dadan", "dadon"], "mr_latn": ["diesel uchal"]},
   ["diesel", "ration", "advance"], ["calc.actuals"], "actual advances", "not_applicable", False),
 c("crew_share", "Crew share (lay system)", "informational", "After common expenses, net catch value split between owner and crew (e.g. 50:50 or 60:40) — internal settlement sheet.",
   {"en": ["crew share", "pangu", "share"], "ml_latn": ["pangu", "oohari"], "ta_latn": ["pangu"], "mr_latn": ["vata", "hissa"]},
   ["crew share", "pangu"], ["calc.percent_of_subtotal"], "(gross − common expenses) × crew_pct / crew_count", "not_applicable", False, conf="regional_practice"),
 c("loading_packing_fish", "Packing / boxing / loading (fish & meat)", "charge", "Thermocol box, gunny, ice-packing, loading to truck charged to buyer per box.",
   {"en": ["packing", "box charge", "thermocol", "loading"], "bn_latn": ["packing kharach", "kuli"], "ml_latn": ["packing kooli"], "ta_latn": ["packing kooli", "yetrukooli"]},
   ["packing", "thermocol box", "loading"], ["calc.per_container"], "boxes × rate", "follows_principal", True, tnotes="Composite with exempt fish supply when buyer pays seller; separate packing service may be taxable (verify)."),
 # meat
 c("slaughter_fee", "Slaughter / abattoir fee (municipal)", "charge", "Per-animal fee at municipal or licensed slaughterhouse; includes inspection stamp.",
   {"en": ["slaughter fee", "abattoir fee", "kamela fee", "kattal fee"], "hi_latn": ["katal fees", "kamela shulk", "zabah fee"], "ur_latn": ["zabiha fees"], "mr_latn": ["katalkhana shulk"], "ta_latn": ["aadu vettu kattanam"], "bn_latn": ["kosaikhana fee"]},
   ["slaughter fee", "abattoir", "per animal"], ["calc.per_piece"], "animals × fee_per_animal", "exempt", False, rng={"INR_per_goat": [10, 100], "INR_per_buffalo": [100, 500]},
   tnotes="Slaughtering of animals service exempt (verify); municipal fee as sovereign function outside scope.", conf="verify"),
 c("dressing_cutting_charge", "Dressing / cutting / cleaning charge", "charge", "Separate charge for cleaning/cutting live bird or fish bought by customer (e.g. ₹10–30/bird, fish cleaning per kg).",
   {"en": ["dressing", "cutting charge", "cleaning", "skinning"], "hi_latn": ["katai", "safai", "kataai"], "ta_latn": ["vettu kooli", "suttham"], "te_latn": ["katting"], "bn_latn": ["kata", "kutno"], "ml_latn": ["vetti tharunathu", "clean cheyyal"], "mr_latn": ["kapne", "saaf karne"]},
   ["cutting", "dressing", "cleaning"], ["calc.per_piece", "calc.per_weight"], "birds × ₹/bird  |  kg × ₹/kg", "follows_principal", True, tnotes="Composite with exempt fresh meat/fish supply in retail."),
 c("offal_byproduct_credit", "Offal / skin / byproduct credit", "adjustment", "Value of skin, offal, feathers retained by butcher/processor credited (or netted from dressing charge).",
   {"en": ["skin credit", "offal", "hide value", "feathers"], "hi_latn": ["khal", "chamda", "ojhri"]}, ["skin", "hide", "offal"], ["calc.per_piece"], "pieces × rate", "own_rate", True, hsn="4101", tnotes="Raw hides 5% (verify).", conf="verify"),
 c("cold_storage_freezing", "Freezing / cold storage charges", "charge", "Blast freezing, cold storage rent per kg/day for frozen fish/meat; separate service.",
   {"en": ["freezing", "cold storage", "blast freezing", "storage"], "hi_latn": ["cold store bhada"]}, ["cold storage", "freezing"], ["calc.per_weight", "calc.per_time"], "kg × days × rate", "own_rate", True,
   tnotes="Storage of agricultural produce exempt; frozen fish/meat storage may be 18% (verify).", conf="verify"),
 c("export_inspection_fee", "Export inspection / EIC / MPEDA / APEDA charges", "charge", "Pre-shipment inspection, health certificate, lab test fees for seafood/meat export.",
   {"en": ["EIC fee", "health certificate", "lab test", "MPEDA", "APEDA"]}, ["EIC", "health certificate", "MPEDA", "APEDA"], ["calc.flat", "calc.actuals"], "per consignment", "own_rate", True, rate=18, conf="verify", roles=["role.exporter"]),
 c("milk_testing_charge", "Milk/meat lab testing charge", "charge", "Third-party lab test (antibiotic residue, aflatoxin M1) recovered from supplier/vendor.",
   {"en": ["testing charge", "lab charges", "residue test"]}, ["testing", "lab"], ["calc.flat"], "per sample", "own_rate", True, rate=18, conf="verify"),
 c("doodhwala_naga_adjustment", "Doodhwala 'naga' (skipped day) adjustment", "adjustment", "Monthly milk card: days marked naga/absent are not billed; extra litres on festival days added.",
   {"en": ["naga", "absent", "extra", "skipped days"], "hi": ["नागा"], "hi_latn": ["naga", "nagha", "chhutti"], "mr_latn": ["khada"], "bn_latn": ["bandh"], "gu_latn": ["naga"]},
   ["naga", "extra milk", "monthly card"], ["calc.per_volume"], "(Σ daily litres − naga litres + extra) × rate", "exempt", True, conf="regional_practice"),
]

UNIV = ["chg.round_off", "chg.cash_discount", "chg.trade_discount", "chg.scheme_discount", "chg.freight_outward", "chg.loading", "chg.unloading",
        "chg.hamali_labour", "chg.weighment", "chg.packing_material", "chg.delivery_charge", "chg.advance_adjusted", "chg.previous_balance",
        "chg.deposit_refundable", "chg.empty_return_credit", "chg.damage_deduction", "chg.shortage_deduction", "chg.quality_deduction",
        "chg.brokerage_commission", "chg.testing_inspection", "chg.cgst", "chg.sgst", "chg.igst", "chg.tds_income_tax", "chg.late_payment_interest",
        "chg.mrp", "chg.carry_bag", "chg.compensation_cess_legacy"]

COMP_ORDER = [
 {"step": 1, "name": "Shift quantity", "formula": "litres measured OR kg weighed; kg = litres × 1.03 if conversion needed (density 1.028–1.032)", "output": "qty"},
 {"step": 2, "name": "Quality", "formula": "fat% from analyser; SNF% from analyser or SNF = CLR/4 + 0.21×fat + 0.36 (ISI; verify formula used by the dairy)", "output": "fat_pct, snf_pct"},
 {"step": 3, "name": "Rate", "formula": "Two-axis component: rate_per_kg = fat%/100 × ₹/kg fat + snf%/100 × ₹/kg SNF  |  Chart: base + (fat − ref_fat)/0.1 × fat_step + (snf − ref_snf)/0.1 × snf_step  |  kg-fat only: rate_per_kg = fat%/100 × ₹/kg fat", "output": "rate"},
 {"step": 4, "name": "Shift amount", "formula": "qty × rate (round to paise)", "output": "shift_amount"},
 {"step": 5, "name": "Cycle gross", "formula": "Σ shift_amount (+ quality incentive + state incentive if shown)", "output": "gross_milk_value"},
 {"step": 6, "name": "Deductions", "formula": "cattle feed + mineral mixture + AI/vet + loan EMI + insurance + share + welfare fund + advance + transport + penalties", "output": "total_deductions"},
 {"step": 7, "name": "Net payable", "formula": "gross_milk_value − total_deductions (round to rupee; negative → carried forward as dues)", "output": "net_payable"},
 {"step": 8, "name": "Poultry GC settlement", "formula": "live_kg = Σ net crate weights; FCR = feed_kg/live_kg; mort% = (placed − lifted)/placed×100; GC = live_kg × (base + FCR incentive + mortality incentive) − recoveries; TDS 194C (verify)", "output": "gc_net"},
 {"step": 9, "name": "Fish auction patti", "formula": "gross = Σ lot bids; net to boat = gross − commission% − ice − harbour fee − loading − diesel/ration advance", "output": "patti_net"},
 {"step": 10, "name": "Dairy product sale invoice", "formula": "line taxable = qty × rate − discount; GST per line rate (0/5); CGST=SGST=half intra-state, IGST inter-state; total + round-off", "output": "invoice_total"},
]

DOCS = [
 {"doc": "doc.cash_receipt", "when": "per-shift milk slip (AMCS printout) to farmer", "mandatory": False},
 {"doc": "doc.statement_of_account", "when": "10-day/fortnightly milk payment statement to member", "mandatory": True},
 {"doc": "doc.payment_voucher", "when": "DCS/union payment to farmer, GC payment to grower, patti payment to boat owner", "mandatory": True},
 {"doc": "doc.purchase_bill_urd", "when": "purchase from unregistered farmer/fisher (exempt goods) — internal record", "mandatory": False},
 {"doc": "doc.tax_invoice", "when": "sale of taxable dairy/meat/fish products (ghee, butter, frozen packaged) by registered seller", "mandatory": True},
 {"doc": "doc.bill_of_supply", "when": "sale of only exempt goods (milk, eggs, live birds, fresh fish/meat) by registered seller; or composition dealer", "mandatory": True},
 {"doc": "doc.invoice_cum_bill_of_supply", "when": "mixed taxable + exempt lines to unregistered buyer", "mandatory": False},
 {"doc": "doc.delivery_challan", "when": "milk tanker transfer to chilling centre/plant; stock to own depot", "mandatory": False},
 {"doc": "doc.weighbridge_slip", "when": "tanker/broiler truck weighment", "mandatory": False},
 {"doc": "doc.e_way_bill", "when": "taxable goods consignment > ₹50,000 (exempt goods like milk, fresh fish, eggs not required)", "mandatory": False},
 {"doc": "doc.e_invoice_irn", "when": "B2B taxable supplies by AATO > ₹5 cr (unions, integrators, processors)", "mandatory": True},
 {"doc": "doc.credit_note", "when": "leak/damage credit, rate difference, returns", "mandatory": False},
 {"doc": "doc.ledger_khata", "when": "doodhwala monthly card, meat shop credit customers, egg trader khata", "mandatory": False},
 {"doc": "doc.cash_memo", "when": "nano meat/chicken/fish shop sale", "mandatory": False},
 {"doc": "doc.estimate_kacha_bill", "when": "informal fish/chicken wholesale slips (kacha chitthi)", "mandatory": False},
 {"doc": "doc.export_invoice", "when": "seafood/buffalo meat/egg powder export", "mandatory": True},
 {"doc": "doc.shipping_bill", "when": "exports", "mandatory": True},
 {"doc": "doc.test_certificate", "when": "EIC health certificate, lab reports for export/institutional supply", "mandatory": False},
 {"doc": "doc.tds_certificate", "when": "TDS on growing charges/contract payments", "mandatory": False},
 {"doc": "doc.receipt_voucher", "when": "advance from milk agents (cash-before-indent)", "mandatory": False},
]

TAXES = [
 {"tax": "tax.gst.cgst", "when": "intra-state taxable dairy/meat products (5% → 2.5+2.5)", "notes": "Milk, eggs, fresh meat/fish, live animals exempt"},
 {"tax": "tax.gst.sgst", "when": "intra-state taxable supplies", "notes": ""},
 {"tax": "tax.gst.igst", "when": "inter-state taxable supplies (e.g. ghee from GJ to MH)", "notes": ""},
 {"tax": "tax.gst.utgst", "when": "supplies within UTs without legislature", "notes": ""},
 {"tax": "tax.gst.compensation_cess", "when": "never on these goods; only appears on legacy invoices for aerated milk beverages (pre-2025)", "notes": "Abolished; legacy only"},
 {"tax": "tax.it.tds", "when": "194C on growing charges/transport/contract milk collection (it_2025 sec 393 contractor entry — verify sl. no.); 194Q 0.1% on large purchases (it_2025 sec 393 — verify)", "notes": "Payments to farmers for milk are purchase of goods — TDS only under 194Q thresholds"},
 {"tax": "tax.it.tcs", "when": "rare; 206C not applicable to milk/meat. Note: cooperative society cash payments to farmers above limits governed by sec 269ST/40A(3) exceptions (verify)", "notes": ""},
 {"tax": "tax.state.mandi_fee", "when": "some states levy APMC market fee on livestock, fish, eggs or poultry in notified markets (e.g. fish mandi in some states)", "notes": "verify per state"},
 {"tax": "tax.local.trade_licence", "when": "municipal trade licence for meat/fish shops, dairies", "notes": ""},
]

COMPL = [
 {"id": f"comp.{V}.fssai", "name": "FSSAI licence / registration", "applies_when": "every food business: registration ≤ ₹12 L turnover; state licence; central licence for large dairies (> 2 lakh L/day? verify) and meat processing/export", "detail": "Licence number to be printed on bills/invoices (FSSAI direction effective 1 Oct 2021 — verify).", "confidence": "statutory"},
 {"id": f"comp.{V}.fssai_milk_standards", "name": "FSSAI milk composition standards", "applies_when": "milk procurement and sale", "detail": "Minimum fat and SNF by milk class and by state (e.g. buffalo milk fat 5–6%, cow 3.2–4%, SNF 8.5–9%) under FSS (Food Products Standards) Regulations — verify state table.", "confidence": "verify"},
 {"id": f"comp.{V}.coop_act", "name": "State Cooperative Societies Act / MSCS Act", "applies_when": "DCS, district unions, federations", "detail": "Bye-laws govern share capital deductions, bonus distribution, audit.", "confidence": "statutory"},
 {"id": f"comp.{V}.slaughter_licence", "name": "Slaughterhouse licence & FSSAI Schedule 4 hygiene", "applies_when": "abattoirs, meat shops", "detail": "Municipal licence; Prevention of Cruelty to Animals (Slaughter House) Rules 2001; state cattle-slaughter prohibition laws.", "confidence": "statutory"},
 {"id": f"comp.{V}.state_cattle_laws", "name": "State cow/bovine slaughter prohibition laws", "applies_when": "beef/buffalo trade", "detail": "Vary widely: complete ban on cow progeny (GJ, MH bull/bullock, MP, UP, KA 2020 Act, HR), permitted in KL, WB, NE states, Goa (via supply).", "confidence": "verify"},
 {"id": f"comp.{V}.apeda_mpeda", "name": "APEDA (meat) / MPEDA (seafood) registration, EIC approval", "applies_when": "exports", "detail": "Registered export units; EIC-approved processing plant; health certificates per consignment.", "confidence": "statutory"},
 {"id": f"comp.{V}.legal_metrology", "name": "Legal Metrology — verified weights/measures, packaged commodity labels", "applies_when": "milk measuring, meat/fish weighing; pre-packaged goods", "detail": "Stamped scales; MRP, net qty, manufacturer details on packs; milk measures verified.", "confidence": "statutory"},
 {"id": f"comp.{V}.marine_fishing_regulation", "name": "State Marine Fishing Regulation Acts / fish auction laws", "applies_when": "harbour auctions, boats", "detail": "Boat registration/licence; monsoon fishing ban (61 days on east and west coasts); Kerala fish auction & quality law fixes auctioneer fee (verify).", "confidence": "verify"},
 {"id": f"comp.{V}.einvoice", "name": "E-invoice for B2B taxable supplies above AATO ₹5 cr", "applies_when": "unions, integrators, processors", "detail": "Exempt-only supplies need no IRN (bill of supply) — check portal behaviour for mixed invoices.", "confidence": "statutory"},
]

SCALE = {
 "scale.nano": "Doodhwala with 5–20 households: monthly milk card (date grid, litres, naga), rate per litre, cash/UPI; roadside chicken/mutton shop with kacha slip or no bill; fisherwoman selling per pile ('kooru'/'vaata') or per kg on a balance; backyard egg seller per piece. No GST registration (exempt goods anyway), no FSSAI licence beyond basic registration (often missing).",
 "scale.micro": "Village dairy society (DCS) with 100–500 members using AMCS/DPMCU printing shift slips and 10-day/fortnightly payment registers; small broiler grower under integrator; meat shop with FSSAI registration and handwritten cash memo; fish wholesaler (commission agent) issuing kacha patti.",
 "scale.small": "Private milk chilling centre / BMC operator billing dairy per tanker with fat/SNF settlement; poultry trader moving 2–5 t live birds/day with crate-weight slips; seafood pre-processing shed; dairy distributor for Nandini/Amul with mixed-rate tax invoices, crate ledger.",
 "scale.medium": "District milk union plant (1–5 lakh L/day), regional integrator (Suguna-type branch), seafood processor/exporter, licensed abattoir: ERP billing, e-invoice, TDS, route accounting, FSSAI central licence.",
 "scale.large": "State federations (KMF, Aavin, Milma, Verka) and large private dairies (Heritage, Hatsun, Parag, Dodla): SAP, union-to-federation transfer pricing, dynamic farmer price revisions, DBT incentive integration, export of milk powder/ghee.",
 "scale.enterprise_listed": "Listed dairy/poultry/seafood cos (e.g. Hatsun Agro, Heritage Foods, Dodla, Parag Milk Foods, Venky's, Avanti Feeds, Apex Frozen): mobile-app farmer payments, e-invoice + e-way bill automation, segment reporting, ESG disclosures, B2C apps for subscription milk.",
}

ROLES = {
 "role.farmer_producer": "Pours milk/sells birds/fish; receives statements (not invoices); unregistered; payments by DBT/bank.",
 "role.cooperative_society": "DCS buys from members, sells to district union at union rate + margin (society commission ~₹0.5–1.5/L); issues member statements; union pays DCS fortnightly.",
 "role.manufacturer": "Dairy plant/processor: buys raw milk, sells processed products with HSN-wise GST; meat/seafood processor billing frozen cartons.",
 "role.distributor": "Dairy distributor/super-stockist: buys from dairy at dealer price, sells to booths/retailers; crate and leak ledger.",
 "role.retailer": "Booth/parlour/meat shop/fish stall: MRP-based or per-kg sale, mostly B2C cash.",
 "role.principal": "Poultry integrator owning birds; pays growing charges to grower (role.job_worker), sells live birds to traders.",
 "role.job_worker": "Contract grower rearing integrator's flock for growing charges.",
 "role.auctioneer": "Harbour/fish mandi auctioneer; issues auction slips and settlement patti; retains commission.",
 "role.commission_agent": "Fish/egg/poultry arhatiya; may advance diesel/ration; commission %.",
 "role.wholesaler": "Egg/broiler/fish wholesaler; bills retailers per 100/tray/kg with credit.",
 "role.exporter": "Seafood/buffalo meat/egg powder exporters: LUT, export invoices, shipping bills, EIC certificates.",
}

STATES = [
 {"state": "state.GJ", "detail": "Amul model (GCMMF + 18 district unions, ~18,000 village dudh mandalis). Price per kg fat (buffalo & cow, separate) announced by district union (e.g. Banas, Sabar, Amul-Anand); 10-day payments; year-end 'bhav fer' price difference; cattle feed 'Amul Dan'/'Banas Dan' recovered from bill. Veraval/Porbandar fishing harbours, Gujarati 'machhi'.", "terms": ["dudh mandali", "bhav fer", "dan", "fat no bhav", "sabhasad"], "confidence": "regional_practice"},
 {"state": "state.KA", "detail": "KMF (Nandini) with 16 district unions; two-axis fat/SNF pricing; state milk incentive (₹ per litre DBT to farmers supplying DCS — amount revised periodically, verify); Nandini booths and parlours; Mangaluru/Malpe fish harbours; Karnataka cattle slaughter law 2020.", "terms": ["haalu utpadakara sahakara sangha", "protsaha dhana", "Nandini", "haalu"], "confidence": "verify"},
 {"state": "state.TN", "detail": "Aavin (TNCMPF) and district unions; procurement price fixed by state per litre for cow/buffalo at reference fat/SNF with chart; private dairies (Hatsun/Arokya). Namakkal: layer egg hub, NECC Namakkal rate drives South India egg prices; Palladam/Coimbatore: broiler integration (Suguna, Shanthi). Kasimedu/Thoothukudi harbours, 'yelam'.", "terms": ["paal kootturavu sangam", "Aavin", "muttai", "yelam", "valarppu kooli"], "confidence": "regional_practice"},
 {"state": "state.KL", "detail": "Milma (KCMMF) with three regional unions (TRCMPU, ERCMPU, MRCMPU); farmers contribute to Kerala Dairy Farmers Welfare Fund (kshemanidhi) — deducted on bill (verify rate). Fish auctions at harbours (Neendakara, Munambam, Kochi) via 'tharakan' commission agents; Kerala fish auction & quality management law regulates auction fee (verify %). Beef widely sold per kg; chicken largely from TN.", "terms": ["Milma", "kshemanidhi", "tharakan", "lelam", "irachi"], "confidence": "verify"},
 {"state": "state.PB", "detail": "Verka (Milkfed Punjab); price per kg fat for buffalo/cow; large private dairies; Ludhiana layer belt; Punjab dairy farmers sell to 'dodhi' (milk vendors on bikes) who sell to halwais.", "terms": ["Verka", "dodhi", "majh", "gaan"], "confidence": "regional_practice"},
 {"state": "state.HR", "detail": "Vita (HDDCF); Barwala (Panchkula) egg hub with NECC Barwala rate; Murrah buffalo milk premium.", "terms": ["Vita", "Barwala rate"], "confidence": "regional_practice"},
 {"state": "state.RJ", "detail": "Saras (RCDF); Mukhyamantri Dugdh Utpadak Sambal Yojana incentive per litre to coop suppliers (amount verify); camel and goat milk niche; mandi fee on livestock fairs (pashu mela) — verify.", "terms": ["Saras", "sambal yojana", "pashu aahar"], "confidence": "verify"},
 {"state": "state.MH", "detail": "Mahanand (state), Gokul (Kolhapur), Warana, Rajarambapu, Chitale and many private dairies; state notifies minimum cow milk procurement price at 3.5% fat / 8.5% SNF with per-litre subsidy to coop-supplying farmers at times (verify current scheme); 10-day payments ('dahavada'). Sassoon Dock, Ratnagiri fish auctions (Koli community). Bull/bullock slaughter banned (2015 amendment).", "terms": ["dudh sanstha", "dar patrak", "3.5/8.5", "dahavada", "kolambi"], "confidence": "verify"},
 {"state": "state.UP", "detail": "Parag (PCDF) plus large private and unorganised 'dudhiya' trade; largest buffalo meat export cluster (Aligarh, Unnao, Rampur) — APEDA-registered abattoirs; strict action on unlicensed slaughterhouses since 2017.", "terms": ["dudhiya", "Parag", "bade ka gosht", "buffalo meat"], "confidence": "regional_practice"},
 {"state": "state.MP", "detail": "Sanchi (MPCDF), kg-fat based pricing in several unions; Indore/Bhopal unions.", "terms": ["Sanchi"], "confidence": "regional_practice"},
 {"state": "state.BR", "detail": "Sudha (COMFED) model — strong village coop network; fortnightly payments; fish largely from AP; no APMC since 2006 so no mandi fee on fish/egg.", "terms": ["Sudha", "COMFED", "machhli"], "confidence": "regional_practice"},
 {"state": "state.AP", "detail": "Vijaya (APDDCF), Sangam, Visakha; Amul via state partnership; private Heritage, Dodla; aquaculture shrimp (Bhimavaram, Nellore) sold by count to processors; Visakhapatnam harbour.", "terms": ["Vijaya", "Sangam", "palu", "royyalu", "count"], "confidence": "regional_practice"},
 {"state": "state.TS", "detail": "Vijaya Telangana (TSDDCF), Karimnagar dairy, Mulkanoor women's dairy; Hyderabad broiler hub (daily 'paper rate' / live rate by traders' association) — chicken shops show live/skin/skinless boards.", "terms": ["Vijaya", "live rate", "skinless", "kodi"], "confidence": "regional_practice"},
 {"state": "state.WB", "detail": "Banglar Dairy / district unions, Mother Dairy Calcutta; Howrah wholesale fish market and Kolkata 'machh arat' with aratdars on commission; ilish season pricing per kg by size; broiler integrators (Arambagh).", "terms": ["machh arat", "aratdar", "dadon", "ilish", "murgir mangsho"], "confidence": "regional_practice"},
 {"state": "state.OD", "detail": "Omfed; Paradip/Balasore fishing; chilika prawn.", "terms": ["Omfed", "machha"], "confidence": "regional_practice"},
 {"state": "state.DL", "detail": "Mother Dairy booths and token (bulk vending) milk; agent margin per litre; Ghazipur slaughterhouse and fish/poultry market (municipal fees).", "terms": ["token milk", "booth", "Ghazipur mandi"], "confidence": "regional_practice"},
 {"state": "state.HP", "detail": "HP Milkfed; hill DCS with low volumes; fat-based pricing.", "terms": ["Milkfed"], "confidence": "verify"},
 {"state": "state.UK", "detail": "Aanchal (UCDF); hill collection with transport subsidy.", "terms": ["Aanchal"], "confidence": "verify"},
 {"state": "state.AS", "detail": "Purabi (WAMUL); fish heavily imported from AP; Guwahati fish markets on commission.", "terms": ["Purabi", "maas"], "confidence": "verify"},
 {"state": "state.JH", "detail": "Medha (JMF).", "terms": ["Medha"], "confidence": "verify"},
 {"state": "state.CG", "detail": "Devbhog (CGCDF).", "terms": ["Devbhog"], "confidence": "verify"},
 {"state": "state.JK", "detail": "JKMPCL (Snowcap) and private; mutton/wazwan demand; sheep/goat trade per animal.", "terms": ["Snowcap", "wazwan"], "confidence": "verify"},
 {"state": "state.GA", "detail": "Goa Dairy; Malim/Cutbona jetty fish auctions; beef supply from Karnataka.", "terms": ["Goa Dairy"], "confidence": "verify"},
 {"state": "state.SK", "detail": "Sikkim Milk Union; organic state.", "terms": [], "confidence": "verify"},
 {"state": "state.TR", "detail": "Gomati union; fish imported from AP/Bangladesh.", "terms": [], "confidence": "verify"},
]

REG_TERMS = [
 {"term": "dudh mandali", "lang": "gu_latn", "means": f"vert.{V}.milk_collection_coop"},
 {"term": "sankalan kendra", "lang": "hi_latn", "means": f"vert.{V}.milk_collection_coop"},
 {"term": "bhav fer", "lang": "gu_latn", "means": C("price_difference_bonus")},
 {"term": "dan", "lang": "gu_latn", "means": C("cattle_feed_recovery")},
 {"term": "pashu aahar", "lang": "hi_latn", "means": C("cattle_feed_recovery")},
 {"term": "pend", "lang": "mr_latn", "means": C("cattle_feed_recovery")},
 {"term": "phat", "lang": "hi_latn", "means": F("fat_pct")},
 {"term": "kozhuppu", "lang": "ta_latn", "means": F("fat_pct")},
 {"term": "degree", "lang": "hi_latn", "means": F("clr")},
 {"term": "naga", "lang": "hi_latn", "means": C("doodhwala_naga_adjustment")},
 {"term": "upad", "lang": "gu_latn", "means": C("advance_recovery")},
 {"term": "hafto", "lang": "gu_latn", "means": C("loan_emi_recovery")},
 {"term": "kshemanidhi", "lang": "ml_latn", "means": C("society_fund_deduction")},
 {"term": "tharakan", "lang": "ml_latn", "means": C("auction_commission")},
 {"term": "lelam", "lang": "ml_latn", "means": C("fish_lot_value")},
 {"term": "yelam", "lang": "ta_latn", "means": C("fish_lot_value")},
 {"term": "aratdar", "lang": "bn_latn", "means": C("auction_commission")},
 {"term": "dadon", "lang": "bn_latn", "means": C("diesel_ration_advance")},
 {"term": "pangu", "lang": "ml_latn", "means": C("crew_share")},
 {"term": "GC", "lang": "en", "means": C("growing_charge")},
 {"term": "valarppu kooli", "lang": "ta_latn", "means": C("growing_charge")},
 {"term": "zinda murga", "lang": "hi_latn", "means": C("live_bird_value")},
 {"term": "bade ka", "lang": "hi_latn", "means": C("meat_value")},
 {"term": "kaleji", "lang": "hi_latn", "means": C("meat_value")},
 {"term": "katai", "lang": "hi_latn", "means": C("dressing_cutting_charge")},
 {"term": "kamela", "lang": "hi_latn", "means": C("slaughter_fee")},
 {"term": "muttai", "lang": "ta_latn", "means": C("egg_value")},
 {"term": "dim", "lang": "bn_latn", "means": C("egg_value")},
 {"term": "barf", "lang": "hi_latn", "means": C("ice_charges")},
 {"term": "chhash", "lang": "gu_latn", "means": C("dairy_product_value")},
 {"term": "majjige", "lang": "kn_latn", "means": C("dairy_product_value")},
 {"term": "tup", "lang": "mr_latn", "means": C("dairy_product_value")},
 {"term": "dodhi", "lang": "pa_latn", "means": f"vert.{V}.milk_retail_booth_doodhwala"},
]

DET = {
 "strong": ["fat% + SNF% columns", "kg fat", "CLR", "member code + shift M/E", "milk bill / payment statement", "growing charges + FCR", "NECC rate", "live wt + crate tare + birds", "auction lot + commission + ice (fish)", "skinless/with skin rate", "cattle feed (dan) deduction"],
 "medium": ["litres", "per 100 eggs", "tray", "mortality", "harbour", "slaughter fee", "paneer/ghee/curd lines with HSN 0401–0406"],
 "weak": ["kg", "rate", "milk"],
 "hsn_prefixes": ["0401", "0402", "0403", "0404", "0405", "0406", "0407", "0408", "0102", "0103", "0104", "0105", "0201", "0202", "0203", "0204", "0207", "0210", "0301", "0302", "0303", "0304", "0305", "0306", "0307", "1601", "1602", "1604", "1605", "2105", "2309", "9986"],
 "units": ["unit.litre", "unit.kilogram", "unit.piece", "unit.dozen", "unit.box", "unit.bag", "unit.can", "unit.metric_ton", "unit.quintal"],
 "negative": ["quintal of wheat", "arhat on paddy", "biryani", "butter chicken (restaurant menu)", "KOT", "table no", "covers", "room no"],
}

VAL = [
 {"id": f"rule.{V}.two_axis_rate", "check": "rate_per_kg_milk = fat_pct/100 × rate_per_kg_fat + snf_pct/100 × rate_per_kg_snf (±₹0.02); per litre = per kg × 1.03 if chart is in litres (state the factor)", "severity": "error"},
 {"id": f"rule.{V}.chart_rate", "check": "chart rate = base + round((fat − ref_fat)/0.1) × fat_step + round((snf − ref_snf)/0.1) × snf_step (±₹0.01)", "severity": "warn"},
 {"id": f"rule.{V}.kg_fat", "check": "kg_fat = milk_kg × fat_pct/100 (±0.001 kg); kg_snf likewise", "severity": "error"},
 {"id": f"rule.{V}.shift_amount", "check": "shift amount = qty × rate (±₹0.01)", "severity": "error"},
 {"id": f"rule.{V}.snf_from_clr", "check": "if CLR given: |snf − (CLR/4 + 0.21×fat + 0.36)| ≤ 0.15 (formula varies by dairy; verify)", "severity": "warn"},
 {"id": f"rule.{V}.fat_range", "check": "cow fat 2.5–7.0, buffalo fat 4.5–12.0, SNF 6.5–10.5; outside → likely data error", "severity": "warn"},
 {"id": f"rule.{V}.net_payable", "check": "net payable = gross milk value + incentives − Σ deductions (±₹1 for round-off)", "severity": "error"},
 {"id": f"rule.{V}.net_live_wt", "check": "net live weight = gross − crates × crate_tare (±0.1 kg per crate); avg bird wt 1.2–3.5 kg", "severity": "error"},
 {"id": f"rule.{V}.fcr", "check": "FCR = feed_kg / live_kg (±0.005); 1.3 ≤ FCR ≤ 2.2", "severity": "warn"},
 {"id": f"rule.{V}.mortality", "check": "mortality% = (placed − lifted)/placed × 100 (±0.05)", "severity": "error"},
 {"id": f"rule.{V}.egg_tray", "check": "eggs = trays × 30 (or stated tray size); amount = eggs/100 × rate_per_100", "severity": "warn"},
 {"id": f"rule.{V}.exempt_no_gst", "check": "No GST on lines with HSN 0401 (fresh/UHT milk), 0407 eggs, 0105 live poultry, 0302 fresh fish, fresh meat 0201–0208, loose curd/paneer, 2309 feed; flag if GST charged", "severity": "error"},
 {"id": f"rule.{V}.ghee_rate", "check": "Ghee/butter/cheese invoices dated ≥ 22 Sep 2025 at 5%; 12% indicates pre-GST-2.0 invoice", "severity": "warn"},
 {"id": f"rule.{V}.commission_pct", "check": "auction commission 2–12% of gross lot value; patti net = gross − Σ deductions", "severity": "warn"},
]

# ---------------- Examples (computed) ----------------
EX = []
# Ex1: Gujarat DCS 10-day buffalo milk bill, kg-fat pricing
kg_qty = [6.2, 5.8, 6.4, 6.0, 6.3, 5.9, 6.1, 6.0, 6.5, 6.2, 5.7, 6.1, 6.3, 5.8, 6.2, 6.0, 6.4, 5.9, 6.1, 6.0]
fats = [6.9, 7.2, 6.8, 7.1, 7.0, 7.3, 6.7, 7.0, 6.9, 7.2, 7.1, 7.0, 6.8, 7.4, 6.9, 7.1, 7.0, 7.2, 6.8, 7.0]
fat_rate = 830.0
lines = []; tot_kg = 0; tot_kgfat = 0; gross = 0
for i, (q, fa) in enumerate(zip(kg_qty, fats)):
    kgf = round(q * fa / 100, 3)
    rate = r2(fa / 100 * fat_rate)
    amt = r2(q * rate)
    lines.append({"date": f"2026-11-{1 + i//2:02d}", "shift": "M" if i % 2 == 0 else "E", "milk_qty_kg": q, "fat_pct": fa, "kg_fat": kgf, "rate_per_kg": rate, "amount": amt})
    tot_kg += q; tot_kgfat += kgf; gross += amt
tot_kg = round(tot_kg, 2); tot_kgfat = round(tot_kgfat, 3); gross = r2(gross)
ded = {"cattle_feed_2_bags_x_1460": 2920.0, "mineral_mixture_1kg": 120.0, "ai_charge": 50.0, "loan_emi": 1000.0, "share_capital_0.10_per_kg": r2(tot_kg * 0.10)}
tded = r2(sum(ded.values()))
net = gross - tded
EX.append({"title": "Village dudh mandali 10-day buffalo milk bill (kg-fat pricing), Anand district", "scale": "scale.micro", "state": "state.GJ",
  "header": {"society": "Shri XYZ Dudh Utpadak Sahakari Mandali Ltd", "member_code": "0147", "milk_type": "buffalo", "period": "2026-11-01 to 2026-11-10", "rate_basis": "₹830 per kg fat (buffalo), rate per kg milk = fat%/100 × 830"},
  "lines": lines,
  "totals": {"total_milk_kg": tot_kg, "total_kg_fat": tot_kgfat, "avg_fat_pct": round(tot_kgfat / tot_kg * 100, 2), "gross_milk_value": gross, "deductions": ded, "total_deductions": tded, "net_payable_exact": r2(net), "round_off": r2(round(net) - net), "net_paid_by_bank": round(net)},
  "notes": "Per-shift rate rounded to paise then × qty. No GST anywhere (fresh milk exempt; recoveries are separate transactions). Union pays DCS; DCS pays members."})

# Ex2: Maharashtra private collection centre, cow milk, chart pricing 3.5/8.5 base 35.00, ±0.30 per 0.1 fat, ±0.40 per 0.1 SNF (illustrative)
base, fstep, sstep = 35.00, 0.30, 0.40
data = [(8.5, 3.8, 8.4), (7.9, 3.6, 8.5), (8.2, 3.9, 8.6), (8.0, 3.5, 8.3), (8.6, 4.0, 8.5), (7.8, 3.7, 8.4)]
lines = []; gross = 0; lit = 0
for i, (q, fa, sn) in enumerate(data):
    rate = r2(base + round((fa - 3.5) / 0.1) * fstep + round((sn - 8.5) / 0.1) * sstep)
    amt = r2(q * rate)
    lines.append({"date": f"2026-12-{1 + i//2:02d}", "shift": "M" if i % 2 == 0 else "E", "milk_qty_litre": q, "fat_pct": fa, "snf_pct": sn, "rate_per_litre": rate, "amount": amt})
    gross += amt; lit += q
gross = r2(gross); lit = round(lit, 2)
transport = r2(lit * 0.50); feed = 0.0; adv = 300.0
net = r2(gross - transport - adv)
EX.append({"title": "Private dairy collection centre, cow milk 3-day slip summary (two-axis chart), Ahilyanagar", "scale": "scale.nano", "state": "state.MH",
  "header": {"centre": "Collection centre of a private dairy", "member_code": "M-2291", "milk_type": "cow", "chart": "base ₹35.00 at 3.5/8.5; ±₹0.30 per 0.1 fat; ±₹0.40 per 0.1 SNF (illustrative; verify actual dairy chart)"},
  "lines": lines,
  "totals": {"total_litres": lit, "gross": gross, "transport_0.50_per_litre": transport, "advance_recovered": adv, "net_payable": net},
  "notes": "Rate = 35 + steps; e.g. 3.8/8.4 → 35 + 3×0.30 − 1×0.40 = 35.50. Payment in 10-day cycle; state subsidy (if any) paid separately by DBT."})

# Ex3: TN poultry integrator GC settlement
placed = 5000; lifted = 4810; live_kg = 10582.0; feed_kg = 17460.0
fcr = round(feed_kg / live_kg, 3); mort = round((placed - lifted) / placed * 100, 2)
std_fcr = 1.70; base_gc = 7.00
fcr_inc_per_kg = r2(max(0, round((std_fcr - fcr) / 0.01)) * 0.10)
mort_inc_per_kg = 0.25 if mort < 5 else 0.0
gc_rate = r2(base_gc + fcr_inc_per_kg + mort_inc_per_kg)
gc_amt = r2(live_kg * gc_rate)
tds = r2(gc_amt * 0.01)
litter_adv = 5000.0
net = r2(gc_amt - tds - litter_adv)
EX.append({"title": "Broiler integrator growing-charge (GC) settlement, Palladam", "scale": "scale.medium", "state": "state.TN",
  "header": {"integrator": "Regional poultry integrator (principal)", "grower": "Contract grower (job worker)", "batch": "PLD-2611-073", "placement": "2026-10-20", "lifting": "2026-11-28 to 2026-11-30"},
  "lines": [{"item": "Chicks placed", "qty": placed}, {"item": "Birds lifted", "qty": lifted}, {"item": "Live weight lifted (kg)", "qty": live_kg}, {"item": "Feed consumed (kg)", "qty": feed_kg},
            {"item": "FCR", "value": fcr}, {"item": "Mortality %", "value": mort}, {"item": "Avg body weight (kg)", "value": round(live_kg / lifted, 3)},
            {"item": "Base GC ₹/kg", "value": base_gc}, {"item": "FCR incentive ₹/kg (₹0.10 per 0.01 better than 1.70)", "value": fcr_inc_per_kg}, {"item": "Mortality incentive ₹/kg (mort < 5%)", "value": mort_inc_per_kg}],
  "totals": {"gc_rate_per_kg": gc_rate, "gross_growing_charges": gc_amt, "tds_194C_1pct_individual": tds, "litter_advance_recovered": litter_adv, "net_payable": net},
  "notes": "Growing charges exempt from GST as rearing of animals (verify). TDS 194C (it_2025 sec 393 contractor entry — verify). Scheme rates illustrative."})

# Ex4: nano chicken shop Hyderabad
items = [("Chicken skinless curry cut", 1.5, 280.0), ("Chicken liver", 0.25, 200.0), ("Eggs (6 pcs)", 6, 7.0)]
lines = []; t = 0
for n, q, r in items:
    a = r2(q * r); t += a; lines.append({"item": n, "qty": q, "rate": r, "amount": a})
t = r2(t)
EX.append({"title": "Chicken centre counter slip (nano, no GST), Hyderabad", "scale": "scale.nano", "state": "state.TS",
  "header": {"doc": "kacha slip / no bill", "board_rates": "Live ₹150, With skin ₹240, Skinless ₹280 per kg"},
  "lines": lines, "totals": {"total": t, "paid_upi": t},
  "notes": "Unregistered (fresh chicken, eggs exempt). Customer's live bird dressed: weight drops ~30–35% live→skinless; shops price skinless higher to cover yield."})

# Ex5: Kerala harbour auction patti
lots = [("Mathi (oil sardine)", 40, 1600.0), ("Ayala (mackerel)", 18, 3200.0), ("Chemmeen (prawn) small", 6, 7800.0)]
lines = []; g = 0
for n, boxes, rate in lots:
    a = r2(boxes * rate); g += a; lines.append({"species": n, "boxes": boxes, "rate_per_box": rate, "amount": a})
g = r2(g)
comm = r2(g * 0.05); ice = r2(30 * 90.0); harbour = 500.0; diesel = 18000.0; loading = r2(64 * 15.0)
net = r2(g - comm - ice - harbour - diesel - loading)
EX.append({"title": "Fishing harbour auction settlement (patti) to boat owner, Kollam", "scale": "scale.small", "state": "state.KL",
  "header": {"harbour": "Neendakara", "boat": "IND-KL-02-MM-XXXX", "auctioneer": "Licensed auctioneer (tharakan)", "date": "2026-12-12"},
  "lines": lines,
  "totals": {"gross_auction_value": g, "auction_commission_5pct": comm, "ice_30_blocks_x_90": ice, "harbour_fee": harbour, "loading_64_boxes_x_15": loading, "diesel_ration_advance": diesel, "net_to_boat_owner": net},
  "notes": "Fish exempt. Commission % illustrative — Kerala law caps auctioneer fee (verify). Owner–crew share computed on net after common expenses."})

# Ex6: Karnataka dairy distributor tax invoice to hotel
prod = [("Toned milk 1 L pouch", "0401", 120, 44.0, 0), ("Pre-packaged paneer 1 kg", "0406", 10, 380.0, 0), ("Ghee 1 L pouch", "0405", 12, 560.0, 5),
        ("Butter 500 g", "0405", 8, 265.0, 5), ("Curd 1 kg pouch (pre-packaged)", "0403", 30, 52.0, 5)]
lines = []; taxable = 0; exempt = 0; cg = 0
for n, h, q, r, g_ in prod:
    v = r2(q * r)
    tax = r2(v * g_ / 200)
    lines.append({"item": n, "hsn": h, "qty": q, "rate": r, "value": v, "gst_pct": g_, "cgst": tax, "sgst": tax})
    if g_: taxable += v; cg += tax
    else: exempt += v
taxable = r2(taxable); exempt = r2(exempt); cg = r2(cg)
tot = r2(taxable + exempt + 2 * cg)
EX.append({"title": "Dairy distributor invoice-cum-bill of supply to restaurant (mixed 0%/5%), Bengaluru", "scale": "scale.small", "state": "state.KA",
  "header": {"seller": "Authorised dairy distributor (regular GSTIN 29…)", "buyer": "Restaurant (GSTIN 29…)", "doc": "doc.tax_invoice with exempt lines", "place_of_supply": "Karnataka (29)"},
  "lines": lines,
  "totals": {"exempt_value": exempt, "taxable_value_5pct": taxable, "cgst_2_5": cg, "sgst_2_5": cg, "invoice_total_exact": tot, "round_off": r2(round(tot) - tot), "invoice_total": round(tot)},
  "notes": "Milk and pre-packaged paneer 0%; ghee/butter 5%; pre-packaged curd 5% assumed (verify). Crate deposit tracked separately. Restaurant gets no ITC (5% restaurant scheme)."})

EDGE = [
 "Same fat/SNF can price differently by milk type: cow chart vs buffalo chart; mixed milk billed on cow chart at many societies.",
 "Litre vs kg: societies measuring by volume but paying per kg-fat convert with 1.03 (or 1.032); mismatched factor produces ~0.3% errors — detect the factor.",
 "SNF printed but computed from CLR with different formulas (ISI, Richmond, dairy-specific constants); validation must allow ±0.15.",
 "Negative net milk bill when cattle-feed recovery exceeds milk value — carried forward as 'baki'; statement shows previous balance.",
 "State incentive shown on statement but paid by government directly — do not add twice to net payable.",
 "Pre-packaged paneer became 0% only from 22 Sep 2025; older invoices at 5% are correct for their date.",
 "Curd/lassi: loose exempt, pre-packaged labelled 5% (verify GST 2.0); a 'dahi' line taxed at 5% may be correct.",
 "Integrator–grower contract: if structured as sale of chicks/feed to grower and buy-back of birds (not rearing service), the transaction is goods (exempt) both ways; TDS position differs.",
 "Fish auctions: commission sometimes deducted from buyer side (buyer pays bid + commission) rather than from boat owner — detect which party bears it.",
 "Meat shops: 'live rate' vs 'dressed rate' on same slip; customer's live bird weighed then dressed — amount uses live weight × live rate + cutting charge.",
 "Frozen chicken in branded pouch (5%) vs fresh chilled tray (exempt) from same company — HSN 0207 with different GST.",
 "Ice cream sold by dairy (5% goods) vs parlour serving sundaes (restaurant service 5% no ITC) — same rate, different ITC rules.",
 "Egg trader invoices per 100 but retail per tray of 30 or dozen; rate conversion needed.",
 "Monsoon fishing ban (61 days) — no landings; aquaculture and imports fill gap; patti absent.",
]

obj = {
 "id": f"vert.{V}", "name": "Dairy, poultry, fisheries and meat", "sector": "mixed",
 "summary": "Covers the animal-protein chain: village milk collection priced on fat/SNF with fortnightly member bills and deductions, dairy processing and distribution (mixed 0%/5% invoices), milk booths and doodhwalas, poultry (broiler/egg/hatchery, integrator–grower growing charges), fisheries (harbour auctions, commission agents, shrimp count pricing, exports) and meat (shops, slaughterhouses, exporters). Most primary produce is GST-exempt; processed dairy (ghee, butter, cheese, milk powder, flavoured milk, ice cream) is 5% after GST 2.0.",
 "subsegments": SUB,
 "typical_roles": ["role.farmer_producer", "role.cooperative_society", "role.manufacturer", "role.distributor", "role.retailer", "role.principal", "role.job_worker", "role.auctioneer", "role.commission_agent", "role.wholesaler", "role.exporter"],
 "typical_channels": ["chan.b2b_credit", "chan.b2c_retail", "chan.walk_in_counter", "chan.door_to_door", "chan.subscription", "chan.auction", "chan.horeca", "chan.institutional", "chan.export", "chan.van_sales", "chan.general_trade", "chan.modern_trade", "chan.quick_commerce"],
 "hsn_sac": HSN,
 "billing_models": ["bm.volume_based", "bm.weight_based", "bm.per_piece", "bm.commission", "bm.auction", "bm.running_account", "bm.subscription", "bm.contract_rate", "bm.mrp_based", "bm.job_work_conversion"],
 "header_fields": HDR, "line_item_fields": LINE, "charge_elements": CH, "uses_universal_charges": UNIV,
 "computation_order": COMP_ORDER, "documents": DOCS, "taxes": TAXES, "compliance": COMPL,
 "scale_variations": SCALE, "role_variations": ROLES, "state_variations": STATES, "regional_terms": REG_TERMS,
 "detection_signals": DET, "validation_rules": VAL, "example_invoices": EX, "edge_cases": EDGE,
 "related_verticals": ["vert.agri_mandi_apmc", "vert.agri_inputs", "vert.agro_processing", "vert.food_beverage_restaurants", "vert.warehousing_cold_storage_3pl", "vert.fmcg_distribution", "vert.kirana_general_retail", "vert.import_export_trade", "vert.road_transport_gta"],
 "sources_to_verify": ["CBIC rate notifications under GST 2.0 (22 Sep 2025) for UHT milk, paneer, curd/lassi, condensed milk, flavoured milk, ice cream, prepared meat/fish",
   "Exemption notification entries for rearing of animals, veterinary services, commission agents for agricultural produce, slaughtering",
   "FSSAI direction on printing licence number on invoices (2021)", "FSS (Food Products Standards) Regulations — milk fat/SNF state table",
   "State milk incentive schemes (Karnataka, Rajasthan, Maharashtra, Tamil Nadu) — current ₹/litre", "Kerala fish auction & quality management law — auctioneer fee cap",
   "NDDB two-axis pricing guidance; dairy-specific SNF formula", "Income-tax Act 2025 sec 393 table entries for 194C/194Q equivalents"],
}
write(obj)
