import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[4] / "tools/generators/gen/agrifork")); from agrilib import *
V = "agri_inputs"
def c(*a, **k): return ch(V, *a, **k)
def f(*a, **k): return fd(V, *a, **k)
F = lambda k: f"fld.{V}.{k}"
C = lambda k: f"chg.{V}.{k}"
DEALER_ROLES = ["role.dealer", "role.retailer", "role.sub_dealer", "role.cooperative_society"]

header_fields = [
  f("fertiliser_licence_no", "Fertiliser dealer registration / authorisation no.", "code", {"en": ["fert lic no", "FCO reg no", "authorisation letter no", "Form A1 reg"], "hi_latn": ["khad license", "urvarak panjiyan"], "mr_latn": ["khat parwana"]}, required=True, validation="Mandatory on every fertiliser cash/credit memo under Fertiliser (Control) Order 1985 (verify form name)", examples=["DAO/FERT/2023/LDH/0412"]),
  f("insecticide_licence_no", "Insecticide selling licence no.", "code", ["insecticide lic", "pesticide licence", "IL no"], validation="Required when pesticide lines present (Insecticides Act 1968 / Rules 1971)", examples=["INS/AMR/2022/118"]),
  f("seed_licence_no", "Seed dealer licence no.", "code", ["seed lic no", "beej licence"], validation="Required when seed lines present (Seed (Control) Order 1983)", examples=["SD/NGP/2021/0567"]),
  f("pos_receipt_no", "Fertiliser PoS / iFMS transaction no.", "code", {"en": ["PoS txn id", "iFMS ref", "DBT receipt", "sale txn no"], "hi_latn": ["machine parchi"]}, validation="Subsidised fertiliser retail sale must be through Aadhaar-authenticated PoS device; one txn per farmer per sale", examples=["2612160457783"]),
  f("farmer_name", "Farmer / buyer name", "string", {"en": ["kisan name", "buyer"], "hi": ["किसान का नाम"], "hi_latn": ["kisan ka naam"], "mr_latn": ["shetkari nav"], "ta_latn": ["vivasayi peyar"], "te_latn": ["raithu peru"], "kn_latn": ["raitha hesaru"], "pa_latn": ["kisan da naam"]}, required=True),
  f("farmer_aadhaar_masked", "Farmer Aadhaar (masked) / KCC / soil health card ref", "code", ["aadhaar", "UID", "XXXX-XXXX-1234"], validation="Only last 4 digits printed; full number never stored on invoice", examples=["XXXX-XXXX-4417"]),
  f("village", "Village / taluka", "string", {"en": ["village", "gaon", "tehsil"], "hi_latn": ["gram", "gaon"], "mr_latn": ["gav"], "te_latn": ["gramam"], "ta_latn": ["kiramam"]}),
  f("farmer_mobile", "Farmer mobile no.", "code", ["mob", "phone"]),
  f("crop_season", "Crop season", "enum", {"en": ["season", "kharif", "rabi", "zaid"], "hi_latn": ["fasal", "mausam"]}, enum=["kharif", "rabi", "zaid/summer", "perennial"]),
  f("crop", "Crop for which inputs bought", "string", ["crop", "fasal", "pik"], examples=["cotton", "paddy", "wheat", "soybean"]),
  f("land_area", "Land holding / area to be covered", "quantity", ["acre", "bigha", "ha", "area"], unit="unit.acre", validation="Used to sanity-check fertiliser quantity per acre (e.g. urea > 10 bags/acre is a diversion red flag)"),
  f("credit_due_date", "Udhaar due date (harvest settlement)", "date", {"en": ["due date", "payable after harvest"], "hi_latn": ["fasal par", "udhaar tak", "diwali tak", "holi tak"], "mr_latn": ["hangamashevati"], "gu_latn": ["paak aave tyare"]}),
  f("interest_rate_pm", "Interest rate on udhaar (per month)", "percent", {"en": ["interest", "int @ p.m."], "hi_latn": ["byaj", "sood", "rupaya saikda"], "pa_latn": ["viaj"], "mr_latn": ["vyaj"], "gu_latn": ["vyaj"], "te_latn": ["vaddi"], "ta_latn": ["vatti"], "kn_latn": ["baddi"]}, validation="Typically 1–3% p.m. (12–36% p.a.); rural 'rupaya saikda' = ₹1 per ₹100 per month = 1% p.m.", examples=["2"]),
  f("pacs_member_no", "PACS / cooperative member no.", "code", ["member no", "sabhasad kramank", "share no"]),
  f("kcc_no", "Kisan Credit Card ref", "code", ["KCC", "kisan card"]),
  f("scheme_application_id", "Subsidy scheme application / work order id", "code", ["PMKSY id", "MahaDBT appl no", "GGRC reg no", "work order"], validation="Micro-irrigation and machinery subsidy invoices carry scheme id"),
  f("farmer_category", "Farmer category for subsidy", "enum", ["SMF", "small/marginal", "SC/ST", "general", "women"], enum=["small_marginal", "other", "sc_st", "women"]),
  f("vehicle_chassis_no", "Tractor chassis no.", "code", ["chassis", "frame no", "VIN"]),
  f("vehicle_engine_no", "Tractor engine no.", "code", ["engine no", "eng no"]),
  f("financier", "Hypothecation / financier", "string", ["HP with", "hypothecated to", "financed by"]),
  f("principal_certificate_ref", "Source / principal certificate ref (O-form for fertilisers)", "code", ["O form", "principal certificate", "source of supply"], validation="Dealer must hold valid source certificate for each company whose product is sold (verify form designation per state)"),
]

line_fields = [
  f("product_name", "Product name", "string", {"en": ["item", "product", "particulars"], "hi_latn": ["maal", "vivran"]}, required=True, examples=["DAP 18-46-0", "Urea (neem coated)", "Chlorantraniliprole 18.5% SC"]),
  f("company_brand", "Manufacturer / brand", "string", ["company", "make", "brand"], examples=["IFFCO", "Chambal", "Coromandel", "UPL", "Mahyco"]),
  f("category", "Input category", "enum", ["fertiliser", "seed", "pesticide", "bio", "micronutrient", "machinery", "irrigation", "feed", "vet"], enum=["fertiliser", "seed", "pesticide_chemical", "bio_pesticide", "bio_fertiliser", "micronutrient", "organic_manure", "tractor", "farm_machinery", "implement", "micro_irrigation", "pipes_fittings", "cattle_feed", "feed_supplement", "vet_medicine", "hand_tool", "service"], required=True),
  f("fertiliser_grade", "Fertiliser grade (N-P-K-S)", "string", ["grade", "NPK", "10:26:26", "20:20:0:13"], validation="Regex (?:\\d{1,2}[-:]){2,3}\\d{1,2}", examples=["18-46-0", "10:26:26", "20:20:0:13", "0-0-60"]),
  f("nutrient_content", "Nutrient % (N/P2O5/K2O/S/Zn)", "string", ["N%", "P2O5", "K2O", "Zn 21%"]),
  f("bag_size", "Bag / pack size", "quantity", {"en": ["bag size", "pack", "45 kg", "50 kg"], "hi_latn": ["bori", "katta", "theli"], "mr_latn": ["goni", "pishvi"], "te_latn": ["basta"], "ta_latn": ["mootai"], "kn_latn": ["chila"], "bn_latn": ["bosta"]}, unit="unit.kilogram", validation="Urea 45 kg; DAP/MOP/NPK/SSP 50 kg (also 25 kg / 10 kg / 1 kg); nano urea/nano DAP 500 ml bottle", examples=["45", "50", "0.5"]),
  f("no_of_bags", "No. of bags / packs", "quantity", ["bags", "nos", "qty", "bori"], unit="unit.bag", required=True),
  f("quantity_total", "Total quantity (kg / L / ml)", "quantity", ["qty", "kg", "ltr", "ml"], unit="unit.kilogram", validation="= no_of_bags × bag_size"),
  f("uqc", "Unit (UQC)", "enum", ["BAG", "KGS", "LTR", "MLT", "NOS", "PAC", "BTL"], enum=["BAG", "KGS", "LTR", "MLT", "NOS", "PAC", "BTL", "SET"]),
  f("mrp_per_unit", "MRP per bag / pack", "money", {"en": ["MRP", "max retail price"], "hi_latn": ["chhapi kimat", "printed rate"]}, required=True, validation="Fertiliser: sale price must not exceed MRP printed on bag; urea MRP statutory (verify current)"),
  f("rate", "Selling rate per unit", "money", ["rate", "bhav", "dar"], required=True, validation="rate ≤ mrp_per_unit for MRP goods"),
  f("subsidy_per_unit", "Govt subsidy per bag (informational, PoS slip)", "money", ["subsidy", "GoI subsidy", "anudan", "sahayata"], validation="Never added to taxable value or to amount payable"),
  f("batch_no", "Batch / lot no.", "code", ["batch", "lot", "B.No"], required=True),
  f("mfg_date", "Manufacturing date", "date", ["mfd", "DOM", "mfg"]),
  f("expiry_date", "Expiry / validity date", "date", ["exp", "use before", "valid upto"], validation="Pesticide & seed lines: expiry_date ≥ invoice date (sale of expired stock prohibited)"),
  f("seed_variety", "Seed variety / hybrid name", "string", ["variety", "hybrid", "kism", "jaat", "vaan"], examples=["HD-3086", "Pusa Basmati 1509", "Rasi 659 BG-II", "JS 20-34"]),
  f("seed_class", "Seed class", "enum", ["certified", "TL", "foundation", "breeder"], enum=["breeder", "foundation", "certified", "truthfully_labelled"]),
  f("germination_pct", "Germination %", "percent", ["germination", "ankuran"], validation="≥ IMSCS minimum for crop (e.g. cotton 65%, wheat 85% — verify)"),
  f("physical_purity_pct", "Physical purity %", "percent", ["purity", "shuddhta"]),
  f("packet_weight_g", "Seed packet weight", "quantity", ["450 g", "475 g", "1 kg", "4 kg"], unit="unit.gram", examples=["475", "4000", "40000"]),
  f("cib_registration_no", "CIB&RC registration no. (pesticide)", "code", ["CIR no", "reg no", "CIB reg"], examples=["CIR-123456/2019-Chlorantraniliprole(SC)(4012)-1"]),
  f("active_ingredient", "Active ingredient & %", "string", ["a.i.", "technical", "18.5% SC", "71% WP"], examples=["Imidacloprid 17.8% SL", "Mancozeb 75% WP"]),
  f("formulation_type", "Formulation", "enum", ["EC", "WP", "SC", "SL", "WG", "GR", "DS", "CS"], enum=["EC", "WP", "SC", "SL", "WG", "WDG", "GR", "DS", "CS", "OD", "FS", "liquid", "powder"]),
  f("toxicity_label", "Toxicity triangle colour", "enum", ["red", "yellow", "blue", "green", "lal tikon"], enum=["red_extremely_toxic", "yellow_highly_toxic", "blue_moderately_toxic", "green_slightly_toxic"]),
  f("pack_size_ml", "Pesticide pack size", "quantity", ["100 ml", "250 ml", "500 ml", "1 L"], unit="unit.millilitre"),
  f("hsn", "HSN", "code", ["HSN", "HSN code"], required=True, validation="4 digits if AATO ≤ ₹5 cr else 6", examples=["3105", "3102", "1209", "3808", "8701", "8424", "2309"]),
  f("gst_rate", "GST rate %", "percent", ["GST %", "tax rate"], enum=["0", "5", "18"], validation="Fertiliser 5, seeds 0, chemical pesticide 18, bio-pesticide 5 (verify list), tractor 5, cattle feed 0"),
  f("taxable_value", "Taxable value", "money", ["taxable amt", "assessable value", "net amt"], required=True),
  f("tractor_model_hp", "Tractor model / HP", "string", ["model", "HP", "PTO HP"], examples=["Mahindra 575 DI XP Plus 47 HP", "Swaraj 744 FE"]),
  f("engine_chassis", "Engine & chassis nos. (line level for machines)", "string", ["engine no", "chassis no", "serial no"]),
  f("dripper_spec", "Dripper / lateral spec", "string", ["16 mm lateral", "4 lph", "inline", "online dripper", "spacing 1.2 x 0.6 m"]),
  f("area_covered_ha", "Area covered by MI system", "quantity", ["area ha", "hectare", "acre"], unit="unit.hectare", validation="Subsidy cost norm applied per ha by spacing"),
  f("bis_isi_mark", "BIS / ISI mark on MI components", "code", ["IS 13487", "IS 12786", "ISI"], validation="MI subsidy requires BIS-marked laterals/drippers (verify standards)"),
]

charges = [
  c("product_value", "Input product value", "base_value", "Value of fertiliser/seed/pesticide/machine at selling rate (≤ MRP).", {"en": ["amount", "value", "rate x qty"], "hi": ["रकम"], "hi_latn": ["rakam", "kimat", "maal ki keemat"], "mr_latn": ["rakkam", "kimmat"], "gu_latn": ["rakam", "kimat"], "pa_latn": ["raqam", "mull"], "ta_latn": ["thogai", "vilai"], "te_latn": ["motham", "dhara"], "kn_latn": ["motta", "bele"], "bn_latn": ["dam", "mulyo"]}, ["amount", "rate", "qty"], ["calc.per_unit", "calc.per_piece", "calc.back_calculated_from_mrp"], "no_of_bags * rate  |  qty_ml/1000 * rate_per_L", "follows_principal", basis=F("no_of_bags"), roles=DEALER_ROLES + ["role.distributor", "role.manufacturer"], ledger="Sales", side="cr"),
  c("mrp_back_calculation", "MRP-inclusive back calculation", "adjustment", "Fertiliser/pesticide sold at MRP inclusive of GST; taxable value = MRP/(1+rate). Dealer bills often show only MRP × bags.", {"en": ["incl. GST", "MRP inclusive", "tax included"], "hi_latn": ["GST sahit", "sab milake"]}, ["inclusive of gst", "incl. tax", "mrp inclusive"], ["calc.back_calculated_from_mrp"], "taxable = mrp_total / (1 + gst_rate/100); gst = mrp_total - taxable", "follows_principal", regex=["(?i)incl(usive)?\\.?\\s*(of\\s*)?(gst|tax)"], conf="statutory", tnotes="Value u/s 15 is the price actually paid; subsidy paid by GoI to manufacturer is excluded from value (sec 15(2)(e) excludes Central/State Govt subsidies).", printed=["only total printed", "split in footer"]),
  c("govt_subsidy_info", "Govt fertiliser subsidy (NBS / urea) shown on PoS slip", "informational", "Per-bag subsidy borne by Government of India shown on iFMS/PoS receipt so farmer knows real cost. Not collected, not taxable.", {"en": ["subsidy", "GoI subsidy", "subsidy borne by govt", "NBS subsidy"], "hi": ["सब्सिडी", "अनुदान"], "hi_latn": ["subsidy", "anudan", "sarkari chhoot"], "mr_latn": ["anudan"], "gu_latn": ["sahay"], "te_latn": ["rayiti"], "ta_latn": ["maniyam"], "kn_latn": ["sahayadhana"], "bn_latn": ["bhortuki"]}, ["subsidy", "borne by government", "nbs"], ["calc.per_unit"], "no_of_bags * subsidy_per_bag (from iFMS master)", "not_applicable", False, co=[F("pos_receipt_no")], neg=["subsidy claim from farmer"], conf="verify", tnotes="Excluded from value u/s 15(2)(e). Amounts change each season under NBS — never hard-code.", printed=["PoS slip footer"]),
  c("dealer_margin", "Dealer / retailer margin", "informational", "Margin between company invoice price and MRP; urea margin fixed by GoI per tonne (wholesaler + retailer), P&K margin set by company.", {"en": ["dealer margin", "retailer margin", "commission margin"], "hi_latn": ["dealer margin", "bachat", "kamishan"], "pa_latn": ["margin"]}, ["dealer margin", "retailer margin"], ["calc.per_weight", "calc.per_unit", "calc.percent_of_base"], "mrp_taxable - company_price_taxable (per bag)", "not_applicable", False, rng={"INR_per_MT_urea": [300, 400]}, conf="verify", tnotes="Not separately invoiced; urea dealer margin per tonne fixed by Department of Fertilizers (verify current figure).", roles=["role.dealer", "role.wholesaler", "role.retailer"]),
  c("neem_coating_info", "Neem coating component of urea MRP", "informational", "Urea MRP includes neem-coating charge; some bills split base urea MRP and neem-coating amount.", {"en": ["neem coating", "NCU", "neem coated urea"], "hi_latn": ["neem lepit urea"]}, ["neem coat", "ncu"], ["calc.per_unit"], "no_of_bags * neem_coating_per_bag", "follows_principal", conf="verify", tnotes="Part of urea price; 5% GST along with urea.", printed=["merged into MRP"]),
  c("rake_point_freight", "Freight from rake point / railhead to dealer godown", "charge", "Secondary freight from railway rake point to wholesaler/retailer godown; for subsidised fertiliser usually borne by company (freight subsidy) but small dealers often pay and recover.", {"en": ["freight", "rake freight", "secondary freight", "transport"], "hi_latn": ["bhada", "bhaada", "gaadi bhada", "rack se bhada"], "pa_latn": ["bhada", "kiraya"], "mr_latn": ["bhade", "gaadi bhade"], "gu_latn": ["bhadu"], "te_latn": ["kiraayi", "lorry kiraya"], "ta_latn": ["vaadagai", "lorry vaadagai"], "kn_latn": ["baadige"], "bn_latn": ["bhara"]}, ["freight", "rake", "bhada", "transport"], ["calc.per_weight", "calc.per_unit", "calc.flat"], "MT * rate_per_MT  |  bags * per_bag", "follows_principal", co=[F("no_of_bags")], rng={"INR_per_bag": [5, 25]}, tnotes="If charged by the seller on the invoice it is part of value (5% with fertiliser). Separate GTA bill → GTA rules.", conf="common_practice", roles=["role.wholesaler", "role.dealer", "role.distributor"]),
  c("rake_handling", "Rake unloading / handling at railhead", "charge", "Labour to unload wagons and stack bags at rake point; billed per bag.", {"en": ["rake handling", "unloading", "handling"], "hi_latn": ["palledari", "hamali", "utrai", "lebar"], "pa_latn": ["palledari", "mazdoori"], "mr_latn": ["hamali", "utrai"], "gu_latn": ["majuri", "hamali"], "te_latn": ["hamali", "coolie"], "ta_latn": ["kooli", "eraakku kooli"], "kn_latn": ["hamali", "kooli"], "bn_latn": ["mutia", "kuli"]}, ["handling", "palledari", "hamali", "unloading"], ["calc.per_unit"], "bags * rate_per_bag", "follows_principal", rng={"INR_per_bag": [2, 8]}, roles=["role.wholesaler", "role.dealer"]),
  c("loading_at_shop", "Loading into farmer's tractor/cart", "charge", "Per-bag loading at dealer shop; often free, sometimes ₹2–5 per bag.", {"en": ["loading"], "hi_latn": ["ladai", "chadhai", "bori chadhai"], "pa_latn": ["ladai"], "mr_latn": ["chadhai"], "gu_latn": ["chadamani"], "te_latn": ["ekkimpu"], "ta_latn": ["ettrukooli"]}, ["loading", "ladai", "chadhai"], ["calc.per_unit", "calc.flat"], "bags * rate", "follows_principal", rng={"INR_per_bag": [0, 5]}, scales=["scale.nano", "scale.micro", "scale.small"]),
  c("doorstep_delivery", "Delivery to farm / village", "charge", "Delivery of bags/feed to village by dealer tempo.", {"en": ["delivery", "door delivery"], "hi_latn": ["gaon tak pahuchai", "tempo bhada"], "mr_latn": ["pohoch"], "te_latn": ["delivery charges"]}, ["delivery", "tempo", "pahuchai"], ["calc.flat", "calc.per_distance", "calc.per_trip"], "flat per trip | km * rate", "follows_principal", tnotes="Composite with goods supplied (principal = goods rate).", conf="common_practice"),
  c("early_lifting_discount", "Early lifting / advance booking discount (P&K, seeds)", "discount", "Company scheme for lifting DAP/NPK or booking hybrid seed before season; given on invoice or as later credit note.", {"en": ["early lifting", "advance booking discount", "pre-season discount", "EL scheme"], "hi_latn": ["agrim booking chhoot", "pehle uthao"], "mr_latn": ["agrim nondani sut"]}, ["early lifting", "advance booking", "pre-season"], ["calc.per_unit", "calc.percent_of_base"], "bags * disc_per_bag  |  value * pct", "follows_principal", tnotes="Reduces value only if known at time of supply and on invoice, or via credit note with ITC reversal by recipient (sec 15(3)).", conf="statutory", roles=["role.manufacturer", "role.distributor", "role.dealer"]),
  c("udhaar_interest", "Interest on input credit till harvest", "charge", "Interest charged by krishi seva kendra / dealer on inputs sold on credit, settled after harvest. Often added in khata, not on GST invoice.", {"en": ["interest", "int.", "credit charges"], "hi": ["ब्याज"], "hi_latn": ["byaj", "biyaj", "sood", "sud", "vyaj"], "pa_latn": ["viaj", "sood"], "mr_latn": ["vyaj"], "gu_latn": ["vyaj"], "te_latn": ["vaddi"], "ta_latn": ["vatti"], "kn_latn": ["baddi"], "bn_latn": ["sud"], "mwr_latn": ["byaj"]}, ["interest", "byaj", "sood", "vyaj"], ["calc.formula", "calc.percent_of_base"], "principal * rate_pm/100 * months  (simple) | compound monthly in some khatas", "follows_principal", co=[F("credit_due_date"), F("interest_rate_pm")], rng={"pct_per_month": [1, 3]}, conf="verify", tnotes="Interest/late fee for delayed payment is part of value u/s 15(2)(d) and takes the rate of the goods (apportion across 0/5/18% lines). If structured as a separate loan, interest may be exempt — verify position. Many nano dealers never put it on a GST document.", scales=["scale.nano", "scale.micro", "scale.small"], ledger="Interest received / Sales", side="cr", edge=["Interest charged on mixed bill (seed 0% + fertiliser 5% + pesticide 18%) — proportionate split needed", "Moneylending licence issues if interest charged on cash loans, not inputs"]),
  c("produce_barter_credit", "Produce received against input dues (barter)", "payment", "Farmer gives cotton/soybean/paddy to dealer at harvest; value credited to his udhaar account.", {"en": ["produce adjusted", "by crop", "maal jama"], "hi_latn": ["fasal jama", "maal jama", "anaj de diya", "jins jama"], "mr_latn": ["maal jama", "kapus jama"], "gu_latn": ["maal jama"], "te_latn": ["pantatho jama"], "pa_latn": ["fasal jama"]}, ["jama", "by crop", "produce adjusted"], ["calc.per_weight"], "qtl * agreed_rate_per_qtl", "not_applicable", False, conf="regional_practice", tnotes="Dealer's purchase of produce is a separate supply (unprocessed produce exempt; may attract mandi fee if notified area — check APMC). Not a discount on the input invoice.", scales=["scale.nano", "scale.micro", "scale.small"], edge=["Dealer buys outside mandi yard — may need trader licence / market fee in APMC states"]),
  c("harvest_settlement_balance", "Previous season balance (khata carry-forward)", "adjustment", "Unpaid balance from previous season brought forward.", {"en": ["previous balance", "b/f", "old due"], "hi_latn": ["purana baki", "pichhla baki", "baki jama"], "mr_latn": ["magil baki"], "gu_latn": ["junu baki"], "te_latn": ["paata baaki"], "ta_latn": ["palaya baakki"], "pa_latn": ["purana baqaya"]}, ["previous balance", "baki", "b/f"], ["calc.manual"], "carried from ledger", "not_applicable", False),
  c("advance_booking_amount", "Advance booking deposit (seed/tractor/drip)", "advance", "Token advance for hybrid seed booking, tractor booking or MI system; adjusted on final bill.", {"en": ["booking amount", "token", "advance"], "hi_latn": ["agrim", "bayana", "advance"], "mr_latn": ["isaar", "agrim"], "gu_latn": ["bana"], "te_latn": ["advance", "bayana"]}, ["advance", "booking", "bayana", "token"], ["calc.flat"], "amount received", "follows_principal", False, conf="statutory", tnotes="Advance for goods: no GST at receipt (goods advance exempted from time-of-supply trigger); adjust on invoice."),
  c("pacs_share_deduction", "PACS share capital / thrift deduction", "deduction", "Cooperative society deducts share capital or thrift deposit when supplying inputs on loan.", {"en": ["share amount", "share capital", "thrift"], "hi_latn": ["sheyar rashi", "ansh poonji"], "mr_latn": ["bhag bhandwal"], "te_latn": ["vaata dhanam"], "kn_latn": ["shera hana"], "ta_latn": ["pangu thogai"]}, ["share", "thrift", "ansh"], ["calc.percent_of_base", "calc.flat"], "loan_amount * share_pct", "outside_scope", False, conf="regional_practice", roles=["role.cooperative_society"]),
  c("kcc_inkind_payment", "Paid via KCC in-kind / cooperative loan", "payment", "Input value debited to farmer's KCC/PACS loan account instead of cash.", {"en": ["KCC", "loan a/c", "in-kind loan"], "hi_latn": ["kisan card se", "karz khata", "vastu rin"], "mr_latn": ["pik karj"], "te_latn": ["pantarunam"]}, ["kcc", "in kind", "loan account"], ["calc.manual"], "invoice total debited to loan", "not_applicable", False, roles=["role.cooperative_society"]),
  c("seed_treatment_charge", "Seed treatment charge", "charge", "Dealer treats farmer's own or purchased seed with fungicide/insecticide per kg.", {"en": ["seed treatment", "beej upchar"], "hi_latn": ["beej upchar", "dawa lagai"], "mr_latn": ["beejprakriya"], "te_latn": ["vittana shuddhi"]}, ["seed treatment", "upchar"], ["calc.per_weight"], "kg_seed * rate_per_kg", "exempt", True, conf="verify", tnotes="If on farmer's own seed: support service to agriculture (likely exempt — verify). If chemical sold and applied on sold seed: composite, follows principal.", scales=["scale.nano", "scale.micro", "scale.small"]),
  c("soil_testing_fee", "Soil / water testing fee", "charge", "Soil sample testing at private or KVK lab.", {"en": ["soil testing", "soil analysis"], "hi_latn": ["mitti jaanch", "mrida parikshan"], "mr_latn": ["mati parikshan"], "te_latn": ["matti pariksha"], "ta_latn": ["mann parisothanai"], "kn_latn": ["mannu pariikshe"]}, ["soil test", "mitti jaanch"], ["calc.per_piece"], "samples * fee", "exempt", True, conf="statutory", hsn="9986", tnotes="Support services to agriculture (testing related to cultivation) — exempt."),
  c("sprayer_hire", "Sprayer / implement hire to farmer", "charge", "Knapsack/power sprayer or implement rented by day/acre (custom hiring centre).", {"en": ["sprayer rent", "hire", "custom hiring"], "hi_latn": ["pump kiraya", "kiraya", "bhada"], "mr_latn": ["bhade"], "te_latn": ["adde"], "ta_latn": ["vaadagai"], "kn_latn": ["baadige"], "pa_latn": ["kiraya"]}, ["hire", "rent", "kiraya", "per acre"], ["calc.per_time", "calc.per_area"], "days * rate | acres * rate", "exempt", True, conf="statutory", hsn="9986", tnotes="Renting/leasing of agro machinery with or without operator for agricultural operations — exempt.", roles=["role.rental_provider", "role.cooperative_society"]),
  c("drone_spraying", "Drone spraying service per acre", "charge", "Agri drone spraying (Kisan drone / Drone Didi) per acre, chemical by farmer or by operator.", {"en": ["drone spray", "per acre spray"], "hi_latn": ["drone chhidkav"], "mr_latn": ["drone favarni"], "te_latn": ["drone pichikari"]}, ["drone", "spray per acre"], ["calc.per_area"], "acres * rate_per_acre (+ chemical at its own rate if supplied)", "exempt", True, rng={"INR_per_acre": [300, 700]}, conf="verify", hsn="9986", tnotes="Agricultural operation directly related to production — likely exempt; chemical supplied is a separate 18% supply unless composite. Verify."),
  c("tractor_ex_showroom", "Tractor ex-showroom value", "base_value", "Tractor price excluding registration, insurance, accessories.", {"en": ["ex-showroom", "basic price", "tractor price"], "hi_latn": ["tractor ki keemat", "showroom rate"], "pa_latn": ["tractor da mull"]}, ["ex-showroom", "tractor", "hp"], ["calc.per_piece"], "1 * price", "own_rate", rate=5, hsn="8701", itc="available", conf="statutory", tnotes="Agricultural tractors (8701 other than road tractors for semi-trailers > 1800 cc) 5% under GST 2.0.", roles=["role.dealer", "role.manufacturer"]),
  c("tractor_rto_charges", "RTO registration charges (recovered)", "reimbursement", "Registration fee, road tax (where levied on agricultural tractors), number plate (HSRP) collected and paid to RTO.", {"en": ["RTO", "registration", "road tax", "HSRP"], "hi_latn": ["RTO kharcha", "registration", "number plate"], "pa_latn": ["RTO"], "mr_latn": ["RTO nondani"]}, ["rto", "registration", "road tax", "hsrp"], ["calc.actuals"], "actual RTO receipt", "not_applicable", False, conf="statutory", tnotes="Excluded from value only if pure-agent conditions (rule 33) met; handling margin on it is taxable 18%.", edge=["Many states exempt/lower road tax for agricultural (non-transport) tractors; commercial use (haulage) needs transport registration"]),
  c("tractor_insurance", "Tractor insurance premium (recovered)", "reimbursement", "Insurance premium collected on behalf of insurer.", {"en": ["insurance", "policy"], "hi_latn": ["bima"], "mr_latn": ["vima"], "te_latn": ["bheema"], "pa_latn": ["beema"]}, ["insurance", "bima", "policy"], ["calc.actuals"], "premium as per policy", "not_applicable", False, tnotes="Insurer charges 18% GST in its policy; dealer passes through as pure agent."),
  c("implement_value", "Implement / attachment value (rotavator, cultivator, trolley)", "base_value", "Agri implements sold with or separate from tractor.", {"en": ["rotavator", "cultivator", "plough", "harrow", "seed drill", "trolley", "thresher"], "hi_latn": ["rotavator", "kalti", "hal", "trali", "thresher"], "pa_latn": ["tavian", "kalti", "trali"], "mr_latn": ["nangar", "kulav", "trolley"], "te_latn": ["nagali", "guntaka"]}, ["rotavator", "cultivator", "plough", "trolley", "seed drill", "harrow", "thresher"], ["calc.per_piece"], "nos * rate", "own_rate", rate=5, hsn="8432/8433/8436/8716", conf="verify", tnotes="8432/8433/8436 machinery 5%. Agricultural self-loading/unloading trailers (8716 20) 5%; other trailers 18% — verify classification. Hand tools (8201) exempt."),
  c("accessories_value", "Tractor accessories (canopy, hitch, drawbar, bumper)", "charge", "Accessories fitted at sale.", {"en": ["accessories", "canopy", "hood", "hitch", "drawbar", "bumper", "tool kit"], "hi_latn": ["saaman", "chhatri", "hood"]}, ["accessories", "canopy", "hitch", "drawbar", "bumper"], ["calc.per_piece"], "nos * rate", "own_rate", rate=18, conf="verify", tnotes="Specified tractor parts were cut to 5% in GST 2.0; generic accessories 18%. When fitted and sold as one tractor, may be composite at 5% — verify classification per item."),
  c("handling_logistics_charge", "Dealer handling / logistics / PDI charge", "charge", "Handling, pre-delivery inspection, logistics charged by dealers.", {"en": ["handling", "logistics", "PDI"], "hi_latn": ["handling kharcha"]}, ["handling", "logistics", "pdi"], ["calc.flat"], "flat", "follows_principal", conf="verify", tnotes="Part of value of tractor if charged by supplier at time of sale (5%); many authorities treat as 18% when separately invoiced — verify."),
  c("finance_processing_fee", "Finance / hypothecation processing fee", "charge", "Loan processing, documentation, hypothecation entry fee.", {"en": ["processing fee", "file charge", "HP endorsement"], "hi_latn": ["file kharcha", "loan file"]}, ["processing fee", "file charge", "hypothecation"], ["calc.flat", "calc.percent_of_base"], "flat or pct of loan", "own_rate", rate=18, hsn="9971", conf="statutory"),
  c("mi_system_value", "Micro-irrigation (drip/sprinkler) system value", "base_value", "Complete drip/sprinkler system per BoQ: laterals, drippers, filters, venturi, mains, sub-mains, fittings.", {"en": ["drip system", "sprinkler set", "MI system", "BoQ"], "hi_latn": ["tapak sinchai", "fuvara", "drip set"], "mr_latn": ["thibak sinchan", "tushar sinchan"], "gu_latn": ["tapak piyat", "fuvara piyat"], "te_latn": ["bindu sedyam", "thumpara sedyam"], "ta_latn": ["sottu neer pasanam", "thelippu neer"], "kn_latn": ["hani neeravari", "tumtura neeravari"]}, ["drip", "sprinkler", "lateral", "dripper", "micro irrigation"], ["calc.per_area", "calc.per_piece"], "Σ BoQ items  |  ha * system_rate", "own_rate", rate=5, hsn="8424", itc="available", conf="verify", tnotes="Sprinklers/drip irrigation systems incl. laterals (8424 82) 5%. PVC pipes billed separately may be 18% (3917) — composite-supply argument depends on contract. Verify.", roles=["role.manufacturer", "role.dealer", "role.contractor"]),
  c("mi_pipes_fittings", "PVC/HDPE pipes & fittings billed separately", "charge", "Main/sub-main PVC pipes, HDPE, fittings outside the MI kit.", {"en": ["PVC pipe", "HDPE pipe", "fittings", "main line"], "hi_latn": ["pipe", "fitting"], "mr_latn": ["pipe"]}, ["pvc", "hdpe", "pipe", "fitting"], ["calc.per_length", "calc.per_piece"], "metres * rate", "own_rate", rate=18, hsn="3917", conf="verify"),
  c("mi_installation", "MI installation & commissioning", "charge", "Laying, fitting, trial run of drip system.", {"en": ["installation", "commissioning", "fitting charges"], "hi_latn": ["fitting kharcha"], "mr_latn": ["basavani"]}, ["installation", "commissioning", "fitting"], ["calc.per_area", "calc.flat"], "ha * rate", "follows_principal", conf="verify", tnotes="Composite supply with MI system → 5%; separate installation contract may be works contract/18% — verify."),
  c("mi_govt_subsidy", "Govt subsidy on MI (PMKSY / state top-up)", "payment", "Subsidy (e.g. 55% for small/marginal, 45% others under PMKSY-PDMC, plus state top-ups) on lower of actual cost or cost norm; paid by agency to farmer/supplier.", {"en": ["subsidy", "PMKSY subsidy", "govt share", "PDMC"], "hi_latn": ["anudan", "sarkari hissa"], "mr_latn": ["anudan"], "gu_latn": ["sahay", "GGRC sahay"], "te_latn": ["subsidy", "rayiti"], "ta_latn": ["maniyam"], "kn_latn": ["sahayadhana"]}, ["subsidy", "govt share", "pmksy"], ["calc.percent_of_base", "calc.formula"], "min(invoice_value, cost_norm(area, spacing)) * subsidy_pct", "not_applicable", False, rng={"pct": [45, 90]}, conf="verify", tnotes="GST charged on full system value; the subsidy is a payment towards consideration by Govt. Sec 15(2)(e) excludes govt subsidies from value — authorities differ on whether taxable value is full price or farmer share. Verify; most suppliers charge GST on full price.", edge=["Subsidy rejected after installation — supplier recovers from farmer", "Cost norm lower than invoice — farmer pays difference"]),
  c("farmer_contribution", "Farmer / beneficiary contribution", "payment", "Farmer's share of MI or machinery cost paid upfront.", {"en": ["farmer share", "beneficiary share", "own contribution"], "hi_latn": ["kisan hissa", "laabharthi ansh"], "mr_latn": ["shetkari hissa"], "gu_latn": ["kheDut fala"]}, ["farmer share", "beneficiary"], ["calc.formula"], "invoice_total - govt_subsidy", "not_applicable", False),
  c("mi_after_sales_obligation", "Free after-sales service obligation (MI)", "informational", "Scheme requires supplier to give free service/agronomy support for a period (e.g. 3–5 years — verify per state).", {"en": ["after sales service", "AMC free"], "hi_latn": ["muft seva"]}, ["after sales", "free service"], ["calc.flat"], "0 (included)", "follows_principal", False, conf="verify"),
  c("cattle_feed_value", "Cattle / poultry / aqua feed value", "base_value", "Compound feed, concentrate, de-oiled cake, wheat bran, husk sold per bag.", {"en": ["cattle feed", "pashu aahar", "poultry feed", "fish feed", "khal", "chokar"], "hi_latn": ["pashu aahar", "dana", "khal", "chokar", "chuni"], "pa_latn": ["feed", "khal", "choker"], "mr_latn": ["pashukhadya", "pend", "bhusa"], "gu_latn": ["pashu aahar", "khol", "dan"], "te_latn": ["pashu daana", "chekka"], "ta_latn": ["kalnadai theevanam", "punnakku", "thavidu"], "kn_latn": ["pashu ahara", "hindi"], "bn_latn": ["gobadi pashu khadyo", "khol", "bhushi"]}, ["cattle feed", "pashu aahar", "khal", "feed bag"], ["calc.per_unit", "calc.per_weight"], "bags * rate", "exempt", conf="verify", hsn="2309/2306/2302", tnotes="Cattle, poultry and aquatic feed incl. supplements, concentrates & additives, wheat bran and de-oiled cake (other than rice bran) exempt. Rice bran / de-oiled rice bran 5%; pet food and some feed premixes taxable — verify."),
  c("feed_supplement_value", "Mineral mixture / feed premix / supplements", "base_value", "Mineral mixture, bypass fat, calcium supplements for cattle.", {"en": ["mineral mixture", "premix", "bypass fat", "calcium"], "hi_latn": ["khanij mishran", "calcium"], "mr_latn": ["khanij mishran"]}, ["mineral mixture", "premix", "supplement"], ["calc.per_unit"], "packs * rate", "exempt", conf="verify", hsn="2309 90", tnotes="Exempt if 'supplement for cattle feed'; premix/additives (non-feed) held 18% in some advance rulings — verify per product."),
  c("vet_medicine_value", "Veterinary medicine value", "base_value", "Veterinary drugs, dewormers, vaccines sold by agro dealers/vet stores.", {"en": ["vet medicine", "dewormer", "tonic", "vaccine"], "hi_latn": ["pashu dawa", "keede ki dawa"], "mr_latn": ["janavar aushadh"], "te_latn": ["pashu mandulu"]}, ["veterinary", "vet", "dewormer", "bolus"], ["calc.per_unit", "calc.back_calculated_from_mrp"], "packs * rate", "own_rate", rate=5, hsn="3004", conf="common_practice"),
  c("forced_tagging_flag", "Tagged / tied product with subsidised fertiliser", "informational", "Dealer forces purchase of nano urea, zinc, bio-stimulant or pesticide along with urea/DAP ('tagging', 'linking'). Illegal under FCO directions; a strong anomaly signal.", {"en": ["tagging", "linking", "compulsory with urea", "combo"], "hi_latn": ["saath me lena padega", "tagging", "jodkar"], "mr_latn": ["linking"], "pa_latn": ["naal lena"]}, ["tagging", "linking", "combo with urea"], ["calc.manual"], "flag when urea/DAP invoice always carries unrelated product", "follows_principal", conf="verify", tnotes="Each tagged product taxed at its own rate."),
  c("bio_input_value", "Bio-fertiliser / bio-pesticide / organic manure value", "base_value", "Rhizobium, PSB, Azotobacter, Trichoderma, neem oil formulations, vermicompost, FOM/PROM.", {"en": ["bio fertiliser", "biofertilizer", "bio pesticide", "neem oil", "trichoderma", "vermicompost", "FOM", "PROM"], "hi_latn": ["jaivik khad", "kenchua khad", "gobar khad", "neem tel"], "mr_latn": ["sendriya khat", "gandul khat"], "te_latn": ["sendriya eruvu"], "ta_latn": ["iyarkai uram"], "kn_latn": ["saavayava gobbara"]}, ["bio", "organic", "neem", "trichoderma", "vermicompost"], ["calc.per_unit"], "packs * rate", "own_rate", rate=5, hsn="3101/3808", conf="verify", tnotes="Bio-pesticides (specified list) and bio-fertilisers 5%. Unbranded organic manure not in unit container exempt; branded/packed 5% — verify."),
  c("micronutrient_value", "Micronutrient fertiliser value (Zn, B, Fe, mixtures)", "base_value", "Zinc sulphate, boron, chelated micronutrients covered by FCO.", {"en": ["zinc", "zinc sulphate", "boron", "micronutrient", "chelated"], "hi_latn": ["zinc", "jinc", "sukshm poshak"], "mr_latn": ["sukshma anna dravye"], "te_latn": ["sukshma poshakalu"]}, ["zinc", "boron", "micronutrient", "chelated"], ["calc.per_unit"], "bags * rate", "own_rate", rate=5, hsn="2833/3105/3824", conf="verify", tnotes="Micronutrients covered under FCO 5% after GST 2.0 (were 12%) — verify classification; non-FCO 'plant growth promoters'/bio-stimulants may be 18%."),
  c("pesticide_value", "Chemical pesticide value", "base_value", "Insecticides, fungicides, herbicides, PGRs per pack.", {"en": ["insecticide", "pesticide", "fungicide", "weedicide", "herbicide"], "hi_latn": ["dawai", "dawa", "keetnashak", "kharpatwar nashak", "spray"], "pa_latn": ["dawai", "spray"], "mr_latn": ["aushadh", "kitaknashak", "tannashak", "favarni aushadh"], "gu_latn": ["dava", "jantunashak"], "te_latn": ["mandu", "purugu mandu", "kalupu mandu"], "ta_latn": ["poochi marundhu", "kalai kolli"], "kn_latn": ["keeta nashaka", "ausadhi"], "bn_latn": ["kitnashok", "oshudh"]}, ["insecticide", "pesticide", "fungicide", "herbicide", "ml", "ltr"], ["calc.per_volume", "calc.per_unit", "calc.back_calculated_from_mrp"], "packs * rate | litres * rate_per_L", "own_rate", rate=18, hsn="3808", conf="verify", tnotes="Chemical pesticides 18% (not cut in GST 2.0 — verify); bio-pesticides 5%."),
  c("seed_value", "Seed value", "base_value", "Seeds for sowing per packet/bag (hybrid, certified, TL).", {"en": ["seed", "hybrid seed", "packet"], "hi_latn": ["beej", "bij", "beej packet"], "pa_latn": ["beej"], "mr_latn": ["biyane", "bij"], "gu_latn": ["biyaran"], "te_latn": ["vittanalu", "vittanam"], "ta_latn": ["vidhai"], "kn_latn": ["beeja"], "bn_latn": ["beej", "bij"]}, ["seed", "beej", "packet", "hybrid"], ["calc.per_unit", "calc.per_weight"], "packets * MRP", "exempt", hsn="1209/1001/1006/1201", conf="statutory", tnotes="Seeds for sowing are nil-rated whether branded or not (verify vegetable/flower seed packets). Bt cotton seed MRP capped under Cotton Seeds Price (Control) Order 2015 (notified yearly).", edge=["Seed of oilseeds sold for crushing (not sowing) is 5% — HSN same, purpose differs"]),
  c("bag_return_credit", "Empty bag buy-back", "adjustment", "Some dealers buy back empty HDPE fertiliser bags from farmers (₹2–5).", {"en": ["empty bag"], "hi_latn": ["khaali bori", "bori wapsi"], "mr_latn": ["rikami goni"]}, ["empty bag", "khali bori"], ["calc.per_unit"], "bags * rate", "not_applicable", False, scales=["scale.nano", "scale.micro"], conf="regional_practice"),
  c("patronage_rebate", "FPO / cooperative patronage rebate", "discount", "Year-end rebate by FPO/PACS to members on input purchases.", {"en": ["patronage rebate", "member rebate", "bonus"], "hi_latn": ["sadasya chhoot", "labhansh"], "mr_latn": ["sabhasad sut"]}, ["rebate", "member discount", "patronage"], ["calc.percent_of_base"], "annual purchases * rebate_pct", "follows_principal", conf="verify", tnotes="If not on original invoice, issue credit note (sec 34) to reduce tax; otherwise post-supply rebate does not reduce value.", roles=["role.cooperative_society", "role.farmer_producer"]),
]

hsn_sac = [
  {"code": "3102", "description": "Mineral/chemical fertilisers, nitrogenous (urea, ammonium sulphate, nano urea)", "gst_rate_pct": 5, "notes": "Urea MRP statutory; neem-coated mandatory", "confidence": "statutory"},
  {"code": "3103", "description": "Phosphatic fertilisers (SSP)", "gst_rate_pct": 5, "notes": "", "confidence": "statutory"},
  {"code": "3104", "description": "Potassic fertilisers (MOP, SOP)", "gst_rate_pct": 5, "notes": "", "confidence": "statutory"},
  {"code": "3105", "description": "Complex/mixed fertilisers (DAP, NPK, NP, water soluble)", "gst_rate_pct": 5, "notes": "Fertiliser grade water-soluble fertilisers 5% — verify specialty", "confidence": "statutory"},
  {"code": "3101", "description": "Animal/vegetable fertilisers, organic manure, bio-fertilisers", "gst_rate_pct": 5, "notes": "Unbranded organic manure not in unit container: exempt — verify", "confidence": "verify"},
  {"code": "1209", "description": "Seeds, fruit and spores for sowing", "gst_rate_pct": 0, "notes": "Also cereal/oilseed seed of chapters 10/12 for sowing", "confidence": "statutory"},
  {"code": "3808", "description": "Insecticides, fungicides, herbicides, PGRs (chemical)", "gst_rate_pct": 18, "notes": "Specified bio-pesticides 5% — verify list", "confidence": "verify"},
  {"code": "2833", "description": "Zinc sulphate and other micronutrient salts (FCO grade)", "gst_rate_pct": 5, "notes": "Only when covered under FCO; otherwise 18%", "confidence": "verify"},
  {"code": "8701", "description": "Agricultural tractors (excl. road tractors for semi-trailers > 1800 cc)", "gst_rate_pct": 5, "notes": "", "confidence": "statutory"},
  {"code": "8432", "description": "Soil preparation/cultivation machinery (rotavator, plough, seed drill)", "gst_rate_pct": 5, "notes": "", "confidence": "statutory"},
  {"code": "8433", "description": "Harvesting/threshing machinery, combine harvesters", "gst_rate_pct": 5, "notes": "", "confidence": "statutory"},
  {"code": "8424", "description": "Sprinklers, drip irrigation systems incl. laterals; agricultural sprayers", "gst_rate_pct": 5, "notes": "", "confidence": "statutory"},
  {"code": "8413", "description": "Agricultural water pumps (centrifugal, submersible, hand pumps)", "gst_rate_pct": 5, "notes": "Power-driven water pumps cut to 5% in GST 2.0 — verify scope", "confidence": "verify"},
  {"code": "8201", "description": "Manually operated / animal-driven agricultural hand tools (spade, sickle)", "gst_rate_pct": 0, "notes": "", "confidence": "statutory"},
  {"code": "8716 20", "description": "Self-loading/unloading trailers for agricultural purposes", "gst_rate_pct": 5, "notes": "Other trailers 18%", "confidence": "verify"},
  {"code": "3917", "description": "PVC/HDPE pipes and fittings", "gst_rate_pct": 18, "notes": "When outside MI system", "confidence": "verify"},
  {"code": "2309", "description": "Cattle, poultry, aquatic feed; supplements", "gst_rate_pct": 0, "notes": "Pet food & non-feed premix taxable — verify", "confidence": "verify"},
  {"code": "2306", "description": "De-oiled cakes (other than rice bran) for feed", "gst_rate_pct": 0, "notes": "Rice bran DOC 5% — verify", "confidence": "verify"},
  {"code": "3004", "description": "Veterinary medicaments", "gst_rate_pct": 5, "notes": "", "confidence": "common_practice"},
  {"code": "9986", "description": "Support services to agriculture (machinery hire, soil testing, spraying)", "gst_rate_pct": 0, "notes": "Exempt for agricultural operations", "confidence": "statutory"},
  {"code": "9971", "description": "Finance processing fees", "gst_rate_pct": 18, "notes": "", "confidence": "statutory"},
]

computation = [
  {"step": 1, "name": "Line value", "formula": "line_value = no_of_bags * rate  (rate ≤ MRP)", "output": "line_value"},
  {"step": 2, "name": "Back-calculate taxable value for MRP-inclusive lines", "formula": "taxable = line_value / (1 + gst_rate/100)", "output": "taxable_value"},
  {"step": 3, "name": "Line discounts (scheme/early lifting) known at supply", "formula": "taxable_net = taxable - discount_taxable_part", "output": "taxable_net"},
  {"step": 4, "name": "Add charges forming part of value (freight, loading, delivery) at principal rate", "formula": "taxable_net += charges_in_value", "output": "taxable_net"},
  {"step": 5, "name": "GST by rate bucket", "formula": "gst_r = Σ taxable_net(rate r) * r/100; split CGST/SGST equally intra-state, IGST inter-state", "output": "gst"},
  {"step": 6, "name": "Exempt lines", "formula": "exempt_total = Σ seed + feed + hand tools (no tax)", "output": "exempt_total"},
  {"step": 7, "name": "Pure-agent reimbursements (RTO, insurance)", "formula": "add at actuals, outside taxable value", "output": "reimbursements"},
  {"step": 8, "name": "Invoice total", "formula": "total = Σ taxable_net + gst + exempt_total + reimbursements; round to rupee", "output": "invoice_total"},
  {"step": 9, "name": "Less payments", "formula": "payable = invoice_total - advance - govt_subsidy - exchange_value - loan_disbursed", "output": "balance_payable"},
  {"step": 10, "name": "Udhaar settlement at harvest (khata)", "formula": "due = principal * (1 + rate_pm/100 * months) - produce_credit - cash_received", "output": "balance_after_harvest"},
]

documents = [
  {"doc": "doc.pos_receipt", "when": "every subsidised fertiliser retail sale (Aadhaar-authenticated iFMS PoS)", "mandatory": True},
  {"doc": "doc.tax_invoice", "when": "registered dealer selling taxable inputs (fertiliser, pesticide, machinery)", "mandatory": True},
  {"doc": "doc.bill_of_supply", "when": "only exempt goods (seeds, cattle feed) or composition dealer", "mandatory": True},
  {"doc": "doc.invoice_cum_bill_of_supply", "when": "mixed bill: seeds (0%) + fertiliser (5%) + pesticide (18%) to unregistered farmer", "mandatory": False},
  {"doc": "doc.cash_memo", "when": "FCO cash/credit memorandum to farmer (prescribed format — verify form)", "mandatory": True},
  {"doc": "doc.estimate_kacha_bill", "when": "nano village shops on udhaar", "mandatory": False},
  {"doc": "doc.ledger_khata", "when": "season-long udhaar account settled at harvest", "mandatory": False},
  {"doc": "doc.delivery_challan", "when": "stock transfer, sample/demo kits, MI material to site", "mandatory": False},
  {"doc": "doc.e_way_bill", "when": "taxable consignment > ₹50,000 (state limits vary); not needed for nil-rated seeds/feed (verify rule 138(14))", "mandatory": True},
  {"doc": "doc.e_invoice_irn", "when": "manufacturer/distributor AATO > ₹5 cr on B2B", "mandatory": True},
  {"doc": "doc.form_21_vehicle", "when": "tractor sale certificate for RTO", "mandatory": True},
  {"doc": "doc.insurance_policy", "when": "tractor/MI insurance", "mandatory": False},
  {"doc": "doc.warranty_card", "when": "tractors, pumps, MI components", "mandatory": False},
  {"doc": "doc.quotation", "when": "MI system BoQ quotation submitted for subsidy pre-sanction", "mandatory": False},
  {"doc": "doc.credit_note", "when": "company scheme/rate difference credit to dealer; patronage rebate", "mandatory": False},
  {"doc": "doc.receipt_voucher", "when": "advance booking money", "mandatory": False},
  {"doc": "doc.lorry_receipt", "when": "rake-to-dealer movement by GTA", "mandatory": False},
  {"doc": "doc.statement_of_account", "when": "season-end udhaar statement", "mandatory": False},
]

taxes = [
  {"tax": "tax.gst.cgst", "when": "intra-state taxable inputs", "notes": "5% goods split 2.5+2.5; 18% pesticides 9+9"},
  {"tax": "tax.gst.sgst", "when": "intra-state", "notes": ""},
  {"tax": "tax.gst.igst", "when": "company → dealer inter-state", "notes": ""},
  {"tax": "tax.gst.tds_sec51", "when": "supply to govt departments/agencies (e.g. MI for govt farms, seed corporation) over ₹2.5 L", "notes": ""},
  {"tax": "tax.it.tds", "when": "194Q buyer TDS 0.1% above ₹50 L (buyer turnover > ₹10 cr); 194H on commissions to agents", "notes": "it_1961: 194Q/194H; it_2025: 393(1) Table (verify sl. nos.)"},
  {"tax": "tax.it.tcs", "when": "tractor > ₹10 L sale value (motor vehicle TCS 1%)", "notes": "it_1961: 206C(1F); it_2025: 394 (verify)"},
  {"tax": "tax.state.road_tax", "when": "tractor registration (many states exempt or concessional for agriculture)", "notes": "state-specific"},
  {"tax": "tax.state.mandi_fee", "when": "only when dealer buys farmer produce in barter inside notified market area", "notes": ""},
]

compliance = [
  {"id": "comp.agri_inputs.fco_registration", "name": "Fertiliser dealer registration under FCO 1985", "applies_when": "any wholesale/retail fertiliser sale", "detail": "Registration certificate from state agriculture dept; display stock & price board; maintain stock register; issue cash/credit memo; sale not above MRP; source (principal) certificate for each manufacturer.", "confidence": "statutory"},
  {"id": "comp.agri_inputs.ifms_pos", "name": "Aadhaar-authenticated PoS sale (DBT in fertilisers)", "applies_when": "retail sale of subsidised fertilisers", "detail": "Retailer sells only through PoS linked to iFMS; physical stock must match PoS stock; subsidy released to company on PoS sale.", "confidence": "statutory"},
  {"id": "comp.agri_inputs.insecticide_licence", "name": "Insecticide selling licence", "applies_when": "pesticide sale", "detail": "Licence under Insecticides Act 1968/Rules 1971; qualification requirement for new licensees (agri graduate/diploma — verify); sale only of CIB&RC-registered products; banned molecules list.", "confidence": "statutory"},
  {"id": "comp.agri_inputs.seed_licence", "name": "Seed dealer licence", "applies_when": "seed sale", "detail": "Seed (Control) Order 1983 licence; sale of labelled seed with lot, germination, purity, validity; Bt cotton MRP cap; illegal HTBt detection.", "confidence": "statutory"},
  {"id": "comp.agri_inputs.urea_mrp", "name": "Statutory urea MRP", "applies_when": "urea retail", "detail": "Urea MRP fixed by GoI (₹242 per 45 kg bag excl. neem coating & taxes; ~₹266.50 incl. — verify current). Sale above MRP is an offence under Essential Commodities Act.", "confidence": "verify"},
  {"id": "comp.agri_inputs.pesticide_label", "name": "Pesticide label & leaflet", "applies_when": "pesticide sale", "detail": "Toxicity triangle, antidote, CIR no., batch, mfg & expiry dates; invoice should carry batch & expiry.", "confidence": "statutory"},
  {"id": "comp.agri_inputs.mi_bis", "name": "BIS-marked MI components for subsidy", "applies_when": "subsidised drip/sprinkler", "detail": "Supplier empanelled with state MI agency; geo-tagged installation photos; joint verification before subsidy release.", "confidence": "verify"},
  {"id": "comp.agri_inputs.tractor_registration", "name": "Tractor RTO registration & Form 21/22", "applies_when": "tractor sale", "detail": "Sale certificate (Form 21), roadworthiness (Form 22), HSRP; agricultural vs transport registration; TREM emission norms.", "confidence": "statutory"},
  {"id": "comp.agri_inputs.legal_metrology", "name": "Legal Metrology packaged-commodity declarations", "applies_when": "pre-packed seeds/pesticides/feed", "detail": "MRP, net quantity, mfg date, customer care on packs.", "confidence": "statutory"},
]

scale_variations = {
  "scale.nano": "Village krishi seva kendra / kirana-cum-khad shop: unregistered or composition; sells seeds, pesticides in loose small packs, a few urea bags through a borrowed or own PoS; writes a kacha parchi and keeps udhaar in a bahi with 1.5–3% monthly byaj; settles at harvest in cash or by taking the farmer's cotton/soybean. Rarely issues GST invoice; MRP is the rate.",
  "scale.micro": "Taluka agro dealer with fertiliser, seed and insecticide licences: billing software (Tally/Marg/agri-specific apps), invoice-cum-bill of supply for mixed rates, PoS slip stapled to bill, credit to 300–1000 farmers, company schemes via credit notes.",
  "scale.small": "Wholesaler/distributor serving 50–200 retailers: B2B tax invoices, rake handling & secondary freight, e-way bills, company credit notes for schemes/rate difference; MI/tractor sub-dealers.",
  "scale.medium": "Tractor/MI dealerships and regional seed companies: DMS software, Form 21, finance tie-ups, subsidy portal invoices, e-invoicing above ₹5 cr.",
  "scale.large": "State cooperative federations (Markfed, IFFCO/KRIBHCO marketing) and large distributors: ERP, multi-state GSTINs, iFMS integration, govt TDS on supplies to agencies.",
  "scale.enterprise_listed": "Listed fertiliser, agrochemical, seed, tractor and MI companies: SAP ERP, e-invoice + e-way bill APIs, subsidy claims under NBS/urea policy with Department of Fertilizers, dealer scheme accruals, export of agrochemicals.",
}

role_variations = {
  "role.manufacturer": "Invoices distributors/dealers at company price; GST on value excluding GoI subsidy; claims subsidy on PoS sale data.",
  "role.distributor": "Buys from company, sells to retailers; earns margin + schemes; bears rake handling.",
  "role.dealer": "Retail agro dealer; MRP selling, PoS sale, licences displayed; credit to farmers.",
  "role.retailer": "Same as dealer at village level; may be sub-dealer of a taluka wholesaler.",
  "role.cooperative_society": "PACS/LAMPS sell fertiliser & seed on KCC in-kind loans; deduct share capital; patronage rebate; often exempt from income tax under 80P.",
  "role.farmer_producer": "FPO buys inputs in bulk (input licence held by FPO) and sells to members at low margin; GST registered company/cooperative.",
  "role.rental_provider": "Custom hiring centre renting tractors, harvesters, sprayers per hour/acre — exempt service.",
  "role.contractor": "MI installer executing drip on contract under subsidy scheme.",
  "role.importer": "Imports DAP/MOP/urea (canalised for urea via designated agencies) and agrochemical technicals; customs BCD + IGST.",
}

state_variations = [
  {"state": "state.PB", "detail": "Urea-heavy wheat–paddy belt; PACS & Markfed handle large share of DAP; tagging complaints common; Punjab bans certain pesticides on basmati (verify list).", "terms": ["khad", "dawai", "Markfed"], "confidence": "regional_practice"},
  {"state": "state.HR", "detail": "HAFED & PACS fertiliser supply; DAP queues in rabi; Meri Fasal Mera Byora registration linked to subsidies.", "terms": ["khad", "HAFED"], "confidence": "regional_practice"},
  {"state": "state.UP", "detail": "PCF/cooperative societies (sahkari samiti) sell large share of fertiliser on KCC; private dealers in bazars; nano urea promotion.", "terms": ["samiti", "khad godam"], "confidence": "regional_practice"},
  {"state": "state.MP", "detail": "MARKFED double-lock centres and PACS; token system in DAP shortage; private dealers in mandis.", "terms": ["double lock kendra", "token"], "confidence": "regional_practice"},
  {"state": "state.MH", "detail": "Krishi seva kendras (KSK) in every village; Vidarbha cotton–soybean udhaar; Bt cotton seed MRP enforced; MI subsidy through MahaDBT portal; Maharashtra dealers' associations (MAFDA) influence practice.", "terms": ["krushi seva kendra", "khat", "biyane", "favarni"], "confidence": "regional_practice"},
  {"state": "state.GJ", "detail": "GSFC/GNFC (state PSU) fertilisers through Gujarat cooperative network; MI subsidy routed through Gujarat Green Revolution Company (GGRC) with supplier empanelment.", "terms": ["khatar", "GGRC", "tapak piyat"], "confidence": "regional_practice"},
  {"state": "state.RJ", "detail": "RAJFED & GSS (gram seva sahkari samiti) sale; high sprinkler adoption; state top-up subsidy on MI and farm ponds.", "terms": ["GSS", "fuvara"], "confidence": "regional_practice"},
  {"state": "state.KA", "detail": "Raitha Samparka Kendras sell subsidised seeds; private agro dealers; arecanut/coffee planters buy specialty inputs.", "terms": ["RSK", "gobbara", "beeja"], "confidence": "regional_practice"},
  {"state": "state.AP", "detail": "Village Rythu Bharosa / Rythu Seva Kendras book seeds & fertilisers for farmers; chilli & cotton pesticide-heavy; agro-dealer credit high.", "terms": ["RBK", "eruvulu", "purugu mandu"], "confidence": "verify"},
  {"state": "state.TS", "detail": "PACS & DCMS distribute fertiliser; illegal HTBt cotton seed seizures; dealers give credit to tenant farmers.", "terms": ["eruvulu", "vittanalu"], "confidence": "regional_practice"},
  {"state": "state.TN", "detail": "TANFED & primary agricultural cooperative credit societies; Uzhavar-oriented private agro centres; TN restricts some pesticides.", "terms": ["uram", "poochi marundhu"], "confidence": "regional_practice"},
  {"state": "state.KL", "detail": "Krishi Bhavans & Kerafed; agro service centres; Kerala bans certain red-label pesticides (verify); rubber & spice plantation inputs.", "terms": ["valam", "keedanashini"], "confidence": "verify"},
  {"state": "state.WB", "detail": "Private dealers dominate; potato/rice inputs; credit from mahajans/dealers.", "terms": ["sar", "kitnashok", "beej"], "confidence": "regional_practice"},
  {"state": "state.BR", "detail": "No APMC; dealers sell to small holders; Bihar Rajya Beej Nigam (BRBN) subsidised seed via DBT; fertiliser black-marketing complaints in shortage.", "terms": ["khad", "beej"], "confidence": "regional_practice"},
  {"state": "state.OD", "detail": "PACS/LAMPS supply fertiliser; Odisha State Seeds Corporation; Markfed.", "terms": ["sara", "bihana"], "confidence": "regional_practice"},
  {"state": "state.SK", "detail": "Sikkim declared fully organic: chemical fertilisers and pesticides prohibited; only certified organic inputs sold (verify current enforcement).", "terms": ["organic"], "confidence": "verify"},
  {"state": "state.HP", "detail": "Horticulture (apple) inputs via HPMC/cooperative depots; anti-hail nets & sprayers subsidised.", "terms": ["dawai", "spray schedule"], "confidence": "regional_practice"},
  {"state": "state.JK", "detail": "Apple orchard pesticide schedules; govt depots and private dealers; high-density plantation subsidy.", "terms": ["spray"], "confidence": "regional_practice"},
  {"state": "state.AS", "detail": "Tea garden inputs bought in bulk; small growers via dealers; rice inputs through cooperative.", "terms": ["sar"], "confidence": "regional_practice"},
  {"state": "state.CG", "detail": "Cooperative societies (samitis) give khad-beej on short-term loan recovered at paddy procurement.", "terms": ["samiti", "khad-beej"], "confidence": "regional_practice"},
  {"state": "state.JH", "detail": "LAMPS/PACS supply; seed distribution on subsidy.", "terms": ["LAMPS"], "confidence": "regional_practice"},
  {"state": "state.UK", "detail": "Hill districts get freight-subsidised inputs through cooperative depots.", "terms": ["sahkari"], "confidence": "regional_practice"},
]

regional_terms = [
  {"term": "khad", "lang": "hi_latn", "means": C("product_value")},
  {"term": "khat", "lang": "mr_latn", "means": C("product_value")},
  {"term": "khatar", "lang": "gu_latn", "means": C("product_value")},
  {"term": "eruvu", "lang": "te_latn", "means": C("product_value")},
  {"term": "uram", "lang": "ta_latn", "means": C("product_value")},
  {"term": "gobbara", "lang": "kn_latn", "means": C("product_value")},
  {"term": "sar", "lang": "bn_latn", "means": C("product_value")},
  {"term": "dawai", "lang": "hi_latn", "means": C("pesticide_value")},
  {"term": "favarni aushadh", "lang": "mr_latn", "means": C("pesticide_value")},
  {"term": "purugu mandu", "lang": "te_latn", "means": C("pesticide_value")},
  {"term": "poochi marundhu", "lang": "ta_latn", "means": C("pesticide_value")},
  {"term": "beej", "lang": "hi_latn", "means": C("seed_value")},
  {"term": "biyane", "lang": "mr_latn", "means": C("seed_value")},
  {"term": "vittanalu", "lang": "te_latn", "means": C("seed_value")},
  {"term": "byaj", "lang": "hi_latn", "means": C("udhaar_interest")},
  {"term": "rupaya saikda", "lang": "hi_latn", "means": C("udhaar_interest")},
  {"term": "vaddi", "lang": "te_latn", "means": C("udhaar_interest")},
  {"term": "fasal jama", "lang": "hi_latn", "means": C("produce_barter_credit")},
  {"term": "pashu aahar", "lang": "hi_latn", "means": C("cattle_feed_value")},
  {"term": "pend", "lang": "mr_latn", "means": C("cattle_feed_value")},
  {"term": "punnakku", "lang": "ta_latn", "means": C("cattle_feed_value")},
  {"term": "anudan", "lang": "hi_latn", "means": C("govt_subsidy_info")},
  {"term": "palledari", "lang": "hi_latn", "means": C("rake_handling")},
  {"term": "thibak", "lang": "mr_latn", "means": C("mi_system_value")},
  {"term": "fuvara", "lang": "hi_latn", "means": C("mi_system_value")},
  {"term": "kalti", "lang": "hi_latn", "means": C("implement_value")},
  {"term": "bori", "lang": "hi_latn", "means": F("bag_size")},
  {"term": "basta", "lang": "te_latn", "means": F("bag_size")},
  {"term": "goni", "lang": "mr_latn", "means": F("bag_size")},
]

detection = {
  "strong": ["fertiliser licence no", "PoS txn / iFMS", "DAP", "urea 45 kg", "NPK 10:26:26", "CIR no", "insecticide licence", "seed lot no + germination %", "neem coated urea", "subsidy borne by GoI", "Bt cotton BG-II", "Form 21 + chassis no + HP", "PMKSY / drip subsidy"],
  "medium": ["kharif/rabi", "bags × MRP", "EC/WP/SC formulation", "zinc sulphate", "hybrid seed packet 450 g/475 g", "rotavator", "cattle feed 50 kg"],
  "weak": ["kisan", "village", "acre", "udhaar till harvest"],
  "hsn_prefixes": ["3101", "3102", "3103", "3104", "3105", "1209", "3808", "8701", "8432", "8433", "8424", "8413", "8201", "2309", "2306", "2833"],
  "units": ["unit.bag", "unit.kilogram", "unit.litre", "unit.millilitre", "unit.pack", "unit.bottle", "unit.acre", "unit.hectare", "unit.piece"],
  "negative": ["moisture cut", "arhat", "per candy", "kapas purchase", "KOT", "room tariff", "making charges"],
}

validation_rules = [
  {"id": "rule.agri_inputs.rate_le_mrp", "check": "rate ≤ mrp_per_unit for every fertiliser/pesticide/seed line (tolerance ₹0.50)", "severity": "error"},
  {"id": "rule.agri_inputs.urea_mrp", "check": "urea 45 kg rate ≈ statutory MRP (currently ~₹266.50 incl. taxes — verify); higher → overcharging", "severity": "warn"},
  {"id": "rule.agri_inputs.qty", "check": "quantity_total = no_of_bags × bag_size (±0.01)", "severity": "error"},
  {"id": "rule.agri_inputs.back_calc", "check": "taxable + gst = MRP-inclusive line value (±₹1 per invoice)", "severity": "error"},
  {"id": "rule.agri_inputs.rate_bucket", "check": "seed lines 0%; fertiliser 5%; chemical pesticide 18%; tractor/implements 5%; cattle feed 0% — flag mismatches", "severity": "warn"},
  {"id": "rule.agri_inputs.subsidy_not_billed", "check": "subsidy_per_unit never added to payable or taxable value", "severity": "error"},
  {"id": "rule.agri_inputs.expiry", "check": "expiry_date ≥ invoice_date for pesticide/seed lines", "severity": "error"},
  {"id": "rule.agri_inputs.licence_present", "check": "fertiliser line ⇒ fertiliser_licence_no; pesticide ⇒ insecticide_licence_no; seed ⇒ seed_licence_no", "severity": "warn"},
  {"id": "rule.agri_inputs.urea_per_acre", "check": "urea bags / land_area_acre ≤ 6 (high usage → diversion risk)", "severity": "info"},
  {"id": "rule.agri_inputs.interest_calc", "check": "udhaar interest = principal × rate_pm/100 × months (±₹1); rate_pm ≤ 3", "severity": "warn"},
  {"id": "rule.agri_inputs.mi_subsidy", "check": "govt_subsidy ≤ subsidy_pct × min(invoice_total, cost_norm × area)", "severity": "warn"},
  {"id": "rule.agri_inputs.composition_no_tax", "check": "composition dealer bill shows no GST and carries the composition legend", "severity": "error"},
  {"id": "rule.agri_inputs.mixed_doc", "check": "invoice with both 0% and taxable lines to unregistered buyer may be invoice-cum-bill of supply", "severity": "info"},
]

# ---------- examples ----------
ex = []
# 1 nano MH composition KSK udhaar with interest and barter
lines = [("DAP 18-46-0 50kg", 2, 1350.00, "3105"), ("Urea neem coated 45kg", 2, 266.50, "3102"),
         ("Bt cotton BG-II 475 g", 2, 901.00, "1209"), ("Emamectin benzoate 5% SG 250 g", 1, 650.00, "3808")]
L = [{"product": p, "qty": q, "rate": r, "amount": r2(q * r), "hsn": h} for p, q, r, h in lines]
principal = r2(sum(x["amount"] for x in L))
months = 5; rpm = 2
interest = r2(principal * rpm / 100 * months)
due = r2(principal + interest)
soy_qtl, soy_rate = 1.0, 4600.00
soy = r2(soy_qtl * soy_rate)
cash = r2(due - soy)
ex.append({"title": "Village krushi seva kendra udhaar parchi settled at harvest (Yavatmal, Vidarbha)", "scale": "scale.nano", "state": "state.MH",
  "document": "doc.estimate_kacha_bill",
  "header": {"shop": "Shri Ganesh Krushi Seva Kendra", "gst_status": "composition (bill of supply in book; parchi given to farmer)", "farmer_name": "Ramesh Wankhede", "village": "Ner", "crop_season": "kharif", "date": "2026-06-20", "credit_due_date": "Diwali (2026-11-20)", "interest_rate_pm": rpm},
  "lines": L,
  "totals": {"principal": principal, "interest_5_months_at_2pct": interest, "due_at_harvest": due, "produce_credit_soybean_1_qtl_at_4600": soy, "cash_received": cash, "balance": 0.0},
  "notes": "Composition dealer: no GST shown; legend required on bill of supply. Interest is a 'byaj' entry in the bahi, not on the parchi. Soybean taken in settlement is a separate purchase (check APMC trader licence). Rates are MRP-level (DAP/Bt MRP — verify current)."})
# 2 small PB regular tax invoice mixed rates
items = [("Urea neem coated 45 kg", "3102", 10, 266.50, 5, True), ("DAP 18-46-0 50 kg", "3105", 5, 1350.00, 5, True),
         ("Zinc sulphate 21% 10 kg", "2833", 3, 620.00, 5, True), ("Chlorantraniliprole 18.5% SC 150 ml", "3808", 4, 1410.00, 18, True),
         ("Wheat seed HD-3086 certified 40 kg", "1209", 2, 1800.00, 0, False)]
L = []; tv = {}; tot_incl = 0
for p, h, q, mrp, g, incl in items:
    val = r2(q * mrp)
    taxable = r2(val / (1 + g / 100)) if incl else val
    gst = r2(val - taxable)
    L.append({"product": p, "hsn": h, "qty": q, "mrp_rate": mrp, "line_value_incl_gst": val, "gst_rate": g, "taxable_value": taxable, "cgst": r2(gst / 2), "sgst": r2(gst - r2(gst / 2))})
    tot_incl += val
taxable_total = r2(sum(x["taxable_value"] for x in L)); cg = r2(sum(x["cgst"] for x in L)); sg = r2(sum(x["sgst"] for x in L))
gross = r2(taxable_total + cg + sg)
ro = r2(round(gross) - gross)
ex.append({"title": "Agro dealer invoice-cum-bill of supply with PoS sale (Ludhiana)", "scale": "scale.small", "state": "state.PB", "document": "doc.invoice_cum_bill_of_supply",
  "header": {"dealer": "Gill Khad Bhandar", "gstin": "03ABCPG1234K1Z5", "fertiliser_licence_no": "DAO/FERT/LDH/0412", "insecticide_licence_no": "INS/LDH/0098", "seed_licence_no": "SD/LDH/0311", "pos_receipt_no": "2611050012345", "farmer_name": "Gurpreet Singh", "farmer_aadhaar_masked": "XXXX-XXXX-4417", "crop_season": "rabi", "invoice_no": "GKB/26-27/1184", "date": "2026-11-05"},
  "lines": L,
  "totals": {"taxable_value": taxable_total, "cgst": cg, "sgst": sg, "gross": gross, "round_off": ro, "invoice_total": r2(gross + ro), "subsidy_info_on_pos_slip": "per-bag GoI subsidy shown, not charged"},
  "notes": "All MRP-inclusive lines back-calculated. Seed line nil-rated (bill-of-supply part). Pesticide at 18% (verify CTPR status)."})
# 3 medium MP tractor dealer
ex_sh = 740000.00; rot = 110000.00; acc = 18000.00
gst5 = r2((ex_sh + rot) * 0.05); gst18 = r2(acc * 0.18)
rto = 14650.00; ins = 9800.00
subtotal = r2(ex_sh + rot + acc + gst5 + gst18)
total = r2(subtotal + rto + ins)
exchange = 150000.00; booking = 21000.00; loan = 520000.00
ex.append({"title": "Tractor + rotavator sale with exchange and bank loan (Vidisha)", "scale": "scale.medium", "state": "state.MP", "document": "doc.tax_invoice",
  "header": {"dealer": "Narmada Tractors", "gstin": "23AAEFN5678L1Z2", "buyer": "Shivraj Patel (unregistered farmer)", "vehicle_chassis_no": "MBNAAAXXXXXX12345", "vehicle_engine_no": "ZJT4XXXX", "financier": "State Bank of India", "invoice_no": "NT/26-27/0419", "date": "2026-10-02"},
  "lines": [{"item": "47 HP 2WD tractor", "hsn": "8701", "taxable_value": ex_sh, "gst_rate": 5}, {"item": "Rotavator 6 ft", "hsn": "8432", "taxable_value": rot, "gst_rate": 5}, {"item": "Canopy + drawbar + bumper", "hsn": "8708", "taxable_value": acc, "gst_rate": 18}],
  "charges": [{"charge": "chg.agri_inputs.tractor_rto_charges", "amount": rto, "in_taxable_value": False}, {"charge": "chg.agri_inputs.tractor_insurance", "amount": ins, "in_taxable_value": False}],
  "totals": {"taxable_5pct": r2(ex_sh + rot), "cgst_2_5": r2(gst5 / 2), "sgst_2_5": r2(gst5 / 2), "taxable_18pct": acc, "cgst_9": r2(gst18 / 2), "sgst_9": r2(gst18 / 2), "invoice_value_goods": subtotal, "reimbursements": r2(rto + ins), "on_road_total": total,
    "less_booking_advance": booking, "less_old_tractor_exchange": exchange, "less_bank_loan_disbursed": loan, "balance_cash": r2(total - booking - exchange - loan)},
  "notes": "Accessories at 18% (verify if tractor-specific parts at 5%). Exchange of old tractor is a separate purchase from farmer (unregistered — no GST). TCS not applicable (< ₹10 L). Road tax on agricultural tractor per MP rules (verify)."})
# 4 large MH drip under subsidy
area = 1.0; boq = 128000.00; pipes = 9500.00; inst = 6000.00
g5 = r2((boq + inst) * 0.05); g18 = r2(pipes * 0.18)
inv = r2(boq + inst + pipes + g5 + g18)
cost_norm = 112000.00
subsidy = r2(min(inv, cost_norm * area) * 0.55)
ex.append({"title": "Drip irrigation system under PMKSY, small farmer, 1 ha cotton (Jalgaon)", "scale": "scale.large", "state": "state.MH", "document": "doc.tax_invoice",
  "header": {"supplier": "Regional MI company dealer", "scheme_application_id": "MAHADBT/MI/2026/0081234", "farmer_category": "small_marginal", "area_covered_ha": area, "spacing": "1.2 m x 0.6 m inline 16 mm", "date": "2026-07-14"},
  "lines": [{"item": "Drip system BoQ (laterals, drippers, screen+sand filter, venturi, valves)", "hsn": "8424", "taxable_value": boq, "gst_rate": 5}, {"item": "Installation & commissioning", "hsn": "8424", "taxable_value": inst, "gst_rate": 5}, {"item": "PVC main/sub-main pipes 63/75 mm", "hsn": "3917", "taxable_value": pipes, "gst_rate": 18}],
  "totals": {"gst_5": g5, "gst_18": g18, "invoice_total": inv, "cost_norm_per_ha_assumed": cost_norm, "govt_subsidy_55pct_of_lower": subsidy, "farmer_share": r2(inv - subsidy)},
  "notes": "Cost norm per ha is notified per spacing by state (assumed figure — verify). GST charged on full value; subsidy reduces farmer's payment only (verify valuation)."})
# 5 enterprise company -> dealer inter-state
bags = 600; rate_t = 1160.00
taxable = r2(bags * rate_t); igst = r2(taxable * 0.05)
tot = r2(taxable + igst)
mrp_taxable = r2(1350 / 1.05)
ex.append({"title": "Fertiliser company e-invoice to dealer, DAP 30 MT (Gujarat plant → Rajasthan)", "scale": "scale.enterprise_listed", "state": "state.GJ", "document": "doc.tax_invoice",
  "header": {"supplier_gstin": "24AAACXXXXXX1Z9", "buyer_gstin": "08AAGFXXXXXX1Z1", "place_of_supply": "Rajasthan (08)", "irn": "64-char hash", "e_way_bill": "yes", "rake/truck": "RJ14GB XXXX", "date": "2026-09-28"},
  "lines": [{"item": "DAP 18-46-0, 50 kg", "hsn": "310530", "no_of_bags": bags, "quantity_kg": bags * 50, "rate_per_bag": rate_t, "taxable_value": taxable, "igst_rate": 5}],
  "totals": {"taxable_value": taxable, "igst": igst, "invoice_total": tot, "dealer_resale_mrp_taxable_per_bag": mrp_taxable, "dealer_margin_per_bag_taxable": r2(mrp_taxable - rate_t)},
  "notes": "Freight to dealer point borne by company (freight subsidy). Dealer's buyer TDS u/s 194Q (393 in 2025 Act) 0.1% if its turnover > ₹10 cr and purchases from supplier > ₹50 L. Price/margin figures illustrative."})

edge_cases = [
  "Urea sold above MRP with 'loading/bhada' added to disguise overcharge — check rate + per-bag extras against MRP.",
  "Tagging: every urea invoice carries nano urea/zinc/bio-stimulant — FCO violation and audit signal.",
  "PoS stock vs physical stock mismatch; PoS sale in farmer's name but bags diverted to industry (urea to plywood/dairy adulteration).",
  "Seeds (0%) sold with pesticides (18%) and fertiliser (5%) on one bill to an unregistered farmer — invoice-cum-bill of supply; composition dealers include exempt seed turnover in aggregate turnover.",
  "Udhaar interest charged only in khata at harvest; strictly part of value of supply (sec 15(2)(d)) — almost never declared by nano dealers.",
  "Barter: dealer receives cotton/soybean against dues — creates a separate produce purchase (APMC licence/market fee, 194Q not applicable to farmer).",
  "Drip subsidy rejected after installation (land record mismatch) — supplier raises debit on farmer; GST already paid on full value.",
  "Seed for sowing (exempt) vs same oilseed for crushing (5%) — classification depends on use and labelling.",
  "Expired pesticide re-labelled — batch/expiry must be on invoice.",
  "Tractor sold for haulage (commercial) but registered as agricultural to save road tax — RTO compliance issue.",
  "Fertiliser company credit notes for rate difference/scheme without ITC reversal by dealer (sec 15(3)/34).",
  "Sikkim/organic zones: chemical input invoice itself is a red flag.",
  "Bio-stimulants moved under FCO schedule — some products may lose 5% eligibility; rate depends on FCO coverage (verify).",
]

sources = [
  "Fertiliser (Control) Order 1985 and amendments (cash memo format, dealer registration)",
  "Department of Fertilizers: NBS subsidy rates per season; urea MRP & dealer margin; iFMS/DBT guidelines",
  "Insecticides Act 1968 & Insecticides Rules 1971; CIB&RC banned/restricted list",
  "Seeds Act 1966; Seed (Control) Order 1983; Cotton Seeds Price (Control) Order 2015 annual MRP notification",
  "CBIC GST 2.0 rate notifications (Sep 2025) for chapters 31, 38, 84, 87 and exemption notification for seeds/feed",
  "PMKSY-Per Drop More Crop operational guidelines & state cost norms (MahaDBT, GGRC, Horticulture depts)",
  "Rule 138(14) CGST Rules (e-way bill exemption for exempt goods)",
  "Income-tax Act 2025 section 393/394 tables (sl. nos. for 194Q/194H/206C(1F) equivalents)",
]

obj = {
  "id": "vert.agri_inputs", "name": "Agri inputs: fertilisers, seeds, pesticides, farm machinery, irrigation, feed", "sector": "trading",
  "summary": "Billing of farm inputs from village krishi seva kendras to listed fertiliser, agrochemical, seed and tractor companies: MRP-capped subsidised fertilisers sold via Aadhaar PoS, nil-rated seeds, 18% chemical pesticides, 5% tractors/implements/drip, exempt cattle feed, licences on every bill, seasonal udhaar with interest settled at harvest (often by barter of produce), and govt-subsidised machinery/MI invoices.",
  "subsegments": [
    {"id": "vert.agri_inputs.fertiliser_retail", "name": "Fertiliser retail (urea, DAP, MOP, NPK, SSP)", "notes": "Subsidised, MRP-controlled, PoS-based.", "billing_specifics": ["MRP-inclusive pricing; back-calc 5% GST", "PoS/iFMS txn no. + masked Aadhaar", "45 kg urea / 50 kg P&K bags", "Per-bag subsidy shown on PoS slip, not charged", "FCO cash/credit memo with licence no."]},
    {"id": "vert.agri_inputs.fertiliser_wholesale", "name": "Fertiliser wholesale / company → dealer", "notes": "Rake-based supply.", "billing_specifics": ["Company price below MRP; dealer margin", "Freight subsidy; rake handling per bag", "Scheme credit notes", "E-invoice, e-way bill"]},
    {"id": "vert.agri_inputs.seeds", "name": "Seeds (hybrid, certified, TL, vegetable)", "notes": "Nil-rated.", "billing_specifics": ["Per packet MRP (Bt cotton 475 g capped)", "Lot no., germination %, purity %, validity", "Bill of supply when only seeds", "Advance booking for hybrids"]},
    {"id": "vert.agri_inputs.agrochemicals", "name": "Pesticides / agrochemicals", "notes": "18% chemical; bio 5%.", "billing_specifics": ["Per ml/L/g packs, MRP", "CIR no., batch, expiry", "Insecticide licence no.", "Spray-schedule combo packs"]},
    {"id": "vert.agri_inputs.bio_micronutrients", "name": "Bio-fertilisers, bio-pesticides, micronutrients, organic manure", "notes": "Mostly 5%.", "billing_specifics": ["FCO coverage determines rate", "Loose vermicompost by tonne/trolley"]},
    {"id": "vert.agri_inputs.tractors_machinery", "name": "Tractors, implements, harvesters, pumps", "notes": "5% (accessories may be 18%).", "billing_specifics": ["Form 21, chassis/engine nos.", "RTO + insurance as reimbursements", "Exchange + finance", "Subsidy on implements (SMAM) via DBT"]},
    {"id": "vert.agri_inputs.micro_irrigation", "name": "Drip & sprinkler irrigation", "notes": "PMKSY subsidy.", "billing_specifics": ["BoQ per ha by spacing", "Subsidy on lower of cost norm/actual", "Farmer share + govt share", "BIS marks, scheme application id"]},
    {"id": "vert.agri_inputs.animal_feed_vet", "name": "Cattle/poultry/aqua feed & veterinary medicines", "notes": "Feed exempt; vet medicine 5%.", "billing_specifics": ["Per bag (50/70 kg)", "Dairy coop feed deducted from milk bill", "Mineral mixture classification"]},
    {"id": "vert.agri_inputs.krishi_seva_kendra", "name": "Village krishi seva kendra (one-stop agro shop)", "notes": "Udhaar till harvest.", "billing_specifics": ["Kacha parchi + bahi", "Byaj 1.5–3% p.m.", "Produce barter settlement", "Composition or unregistered"]},
    {"id": "vert.agri_inputs.custom_hiring_services", "name": "Custom hiring, soil testing, drone spraying", "notes": "Mostly exempt (SAC 9986).", "billing_specifics": ["Per hour / per acre", "Bill of supply"]},
    {"id": "vert.agri_inputs.fpo_pacs", "name": "FPO / PACS input supply", "notes": "Member-based.", "billing_specifics": ["KCC in-kind debit", "Share deduction", "Patronage rebate"]},
  ],
  "typical_roles": ["role.manufacturer", "role.importer", "role.distributor", "role.wholesaler", "role.dealer", "role.sub_dealer", "role.retailer", "role.cooperative_society", "role.farmer_producer", "role.rental_provider", "role.contractor", "role.govt_supplier"],
  "typical_channels": ["chan.walk_in_counter", "chan.dealer_network", "chan.b2b_credit", "chan.general_trade", "chan.b2g_tender", "chan.van_sales", "chan.marketplace", "chan.institutional"],
  "hsn_sac": hsn_sac,
  "billing_models": ["bm.mrp_based", "bm.per_piece", "bm.weight_based", "bm.volume_based", "bm.running_account", "bm.barter_exchange", "bm.emi_instalment", "bm.area_based", "bm.time_based", "bm.package"],
  "header_fields": header_fields, "line_item_fields": line_fields, "charge_elements": charges,
  "uses_universal_charges": ["chg.mrp", "chg.trade_discount", "chg.cash_discount", "chg.scheme_discount", "chg.quantity_discount", "chg.turnover_discount", "chg.rate_difference", "chg.free_goods", "chg.sample_free", "chg.freight_outward", "chg.freight_inward", "chg.loading", "chg.unloading", "chg.hamali_labour", "chg.delivery_charge", "chg.installation", "chg.commissioning", "chg.extended_warranty", "chg.exchange_buyback", "chg.reimbursement_pure_agent", "chg.emi_processing_fee", "chg.late_payment_interest", "chg.previous_balance", "chg.advance_adjusted", "chg.credit_note_adjusted", "chg.round_off", "chg.tax_inclusive_adjustment", "chg.cgst", "chg.sgst", "chg.igst", "chg.tds_income_tax", "chg.tcs_income_tax", "chg.gst_tds"],
  "computation_order": computation, "documents": documents, "taxes": taxes, "compliance": compliance,
  "scale_variations": scale_variations, "role_variations": role_variations, "state_variations": state_variations,
  "regional_terms": regional_terms, "detection_signals": detection, "validation_rules": validation_rules,
  "example_invoices": ex, "edge_cases": edge_cases,
  "related_verticals": ["vert.agri_mandi_apmc", "vert.agro_processing", "vert.dairy_poultry_fisheries_meat", "vert.kirana_general_retail", "vert.automobile_dealership_service", "vert.equipment_rental_hire", "vert.chemicals_plastics_packaging", "vert.solar_renewable_energy", "vert.financial_services_nbfc", "vert.government_supply_b2g"],
  "sources_to_verify": sources,
}
write(obj)
